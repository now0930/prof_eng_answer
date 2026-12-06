from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any

from grading.rubrics.rubric_bank_paths import resolve_rubric_bank_path

from grading.scoring.generic_grading_contract import (
    AlignmentStatus,
    ClaimRelationAssessment,
    ClaimRelationType,
    EvidenceTrustTier,
    evidence_credit_weight,
    normalize_alignment_status,
    normalize_evidence_trust_tier,
    normalize_relation_type,
)


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_BANK = resolve_rubric_bank_path("logic_checks")

from grading.evidence.logic_check_text import (
    _normalize_text,
    _normalized_lines,
)
from grading.evidence.logic_check_second_order import (
    _apply_second_order_claim_evaluator,
    _evaluate_second_order_deterministic_checks,
    _filter_second_order_legacy_fatal_findings,
    _has_good_underdamped_divergence_separation,
)
from grading.evidence.logic_check_score_policy import (
    _logic_apply_fatal_bc_score_policy,
    _logic_entry_score_field,
    _logic_find_layer_targets,
    _logic_finite_score,
    _logic_layer_score_snapshot,
    _logic_normalize_layer_id,
    _logic_preserve_score_range_width,
)
from grading.evidence.logic_check_canonical_axis import (
    _GENERIC_ALIGNMENT_ALIASES,
    _STAGE22_AXIS_STATUSES,
    _STAGE22_FATAL_CONFIDENCE,
    _append_unique,
    _build_canonical_axis_context,
    _canonical_axis_alignment_to_findings,
    _generic_alignment_status,
    _generic_evidence_trust_tier,
    _generic_relation_type,
    _mode_from_findings,
    _normalize_canonical_axis_alignment_response,
    _rebind_exclusive_relation_rows_to_source_owner,
    _stage22_axis_id,
    _stage22_clean_refs,
    _stage22_confidence,
    _stage22_extend_batch_prompt,
    _stage22_extend_batch_schema,
    _stage22_tokens,
    normalize_generic_claim_relations as _normalize_generic_claim_relations,
)
# STAGE25G3E2_INTERNAL_TRANSPORT_KEYS_FAIL_SAFE_V1
from grading.evidence.logic_check_secondary_profiles import (
    _OPTIONAL_FATAL_RULE_METADATA_FIELDS,
    _SECONDARY_PROFILE_ACTIVATION_SCOPE,
    _STAGE25G3E_INTERNAL_COMPACT_SECONDARY_KEY,
    _copy_optional_fatal_rule_metadata,
    _logic_answer_segment,
    _merge_secondary_logic_evaluations,
    _secondary_profile_group_matches,
    _secondary_profile_rule_match,
    _select_claim_triggered_secondary_profiles,
    _stage25g3e2_read_internal_transport_value,
    _stage25g3e_candidate_topic_id,
    _stage25g3e_compact_profile_v2,
    _stage25g3e_multi_topic_batch_ids,
    _stage25g3e_pass_profile_evaluation,
    _stage25g3e_preselect_compact_secondary,
    _stage25g3f_merge_secondary_fatal_ceiling,
)


NEGATION_HINTS = [
    "아니다",
    "아니며",
    "않",
    "틀림",
    "틀렸",
    "오류",
    "잘못",
    "금지",
    "표현하지 않",
    "정의하지 않",
]


SAFE_CORRECTION_HINTS = [
    "분리",
    "구분",
    "별도",
    "안정",
    "stable",
    "수렴",
    "좌반면",
    "음수",
    "우반면",
    "RHP",
    "불안정 영역",
    "ζ < 0",
    "ζ<0",
    "시간지연",
    "위상 여유",
]


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def normalize_generic_claim_relations(*args: Any, **kwargs: Any) -> Any:
    return _normalize_generic_claim_relations(*args, **kwargs)



def _context(text: str, start: int, end: int, window: int = 40) -> str:
    return text[max(0, start - window): min(len(text), end + window)]


def _is_negated_context(ctx: str) -> bool:
    return any(hint in ctx for hint in NEGATION_HINTS)


def _is_safe_correction_context(ctx: str) -> bool:
    normalized = _normalize_text(ctx)
    lowered = normalized.lower()
    return any(hint.lower() in lowered for hint in SAFE_CORRECTION_HINTS)


def _semantic_evidence_is_corrective_context(
    text: str,
    evidence: str,
) -> bool:
    """Return True only for explicitly corrective evidence contexts."""

    normalized_text = _normalize_text(text)
    normalized_evidence = _normalize_text(evidence)

    if not normalized_text or not normalized_evidence:
        return False

    evidence_pattern = re.compile(
        re.escape(normalized_evidence),
        flags=re.IGNORECASE,
    )

    correction_prefix = re.compile(
        r"(?:"
        r"주의(?:할)?\s*오류"
        r"|오류\s*(?:항목|사례|표현)?"
        r"|잘못된?\s*(?:주장|설명|표현|오개념)"
        r"|틀린\s*(?:주장|설명|표현)"
        r"|금지\s*(?:표현|사항)"
        r"|오개념"
        r"|반대로\s*(?:쓰|설명|표현)"
        r")\s*[:：\-]?\s*$",
        flags=re.IGNORECASE,
    )

    explicit_negation = re.compile(
        r"(?:"
        r"아니(?:다|며|고|므로|라는)"
        r"|않(?:다|으며|고|아야|도록)"
        r"|안\s*된(?:다|다고|다는|다며)"
        r"|해서는\s*안\s*된"
        r"|하면\s*안\s*된"
        r"|단정(?:하면|해서는)\s*안"
        r"|잘못(?:이다|이며|된|되었)"
        r"|틀리(?:다|며|고|므로)"
        r"|오류(?:이다|이며|로)"
        r"|금지(?:한다|해야|된다)"
        r")",
        flags=re.IGNORECASE,
    )

    for match in evidence_pattern.finditer(
        normalized_text
    ):
        start = match.start()
        end = match.end()

        prefix = normalized_text[
            max(0, start - 50):start
        ]

        suffix = normalized_text[
            end:min(
                len(normalized_text),
                end + 70,
            )
        ]

        if correction_prefix.search(prefix):
            return True

        if explicit_negation.search(
            normalized_evidence
        ):
            return True

        if explicit_negation.search(suffix):
            return True

    return False




def _find_wrong_pattern(text: str, pattern: str) -> tuple[bool, str]:
    try:
        rx = re.compile(pattern, re.IGNORECASE)
    except re.error:
        rx = re.compile(re.escape(pattern), re.IGNORECASE)

    for m in rx.finditer(text):
        ctx = _context(text, m.start(), m.end())
        if _is_negated_context(ctx) or _is_safe_correction_context(ctx):
            continue
        return True, ctx

    return False, ""


def _count_required_patterns(text: str, patterns: list[str]) -> tuple[int, list[str]]:
    hits = []
    for pattern in patterns:
        try:
            matched = re.search(pattern, text, flags=re.IGNORECASE) is not None
        except re.error:
            matched = pattern.lower() in text.lower()

        if matched:
            hits.append(pattern)

    return len(hits), hits


def _evaluate_answer_flow(answer: str, flow: Any) -> dict[str, Any] | None:
    """Check semantic stage evidence; headings and numbering are never evidence."""
    if not isinstance(flow, dict) or not isinstance(flow.get("stages"), list):
        return None
    stages = []
    required_missing = []
    positions = []
    for stage in flow["stages"]:
        if not isinstance(stage, dict):
            continue
        groups = stage.get("evidence_groups", [])
        hits = []
        offsets = []
        for group in groups if isinstance(groups, list) else []:
            if not isinstance(group, list):
                continue
            group_hits = []
            for pattern in group:
                try:
                    match = re.search(str(pattern), answer, flags=re.IGNORECASE)
                except re.error:
                    match = None
                if match:
                    group_hits.append(str(pattern))
                    offsets.append(match.start())
            if group_hits:
                hits.extend(group_hits)
        present = bool(hits)
        required = bool(stage.get("required", True))
        if required and not present:
            required_missing.append(str(stage.get("id") or ""))
        if present:
            positions.append((str(stage.get("id") or ""), min(offsets)))
        stages.append({
            "id": stage.get("id"), "intent": stage.get("intent"),
            "present": present, "required": required,
            "matched_evidence": hits,
        })
    sequence = [str(stage.get("id") or "") for stage in flow["stages"] if isinstance(stage, dict)]
    present_positions = [stage_id for stage_id, _ in sorted(positions, key=lambda row: row[1])]
    expected_positions = [stage_id for stage_id in sequence if stage_id in present_positions]
    reversed_pairs = []
    for idx, stage_id in enumerate(present_positions):
        if stage_id in expected_positions and expected_positions.index(stage_id) > idx:
            reversed_pairs.append(stage_id)
    return {
        "version": "answer_flow_evaluation_v1",
        "status": "incomplete" if required_missing else "complete",
        "missing_required_stages": required_missing,
        "stages": stages,
        "observed_stage_order": present_positions,
        "order_reversal_detected": bool(reversed_pairs),
        "order_reversal_stage_ids": reversed_pairs,
        "order_effect": "diagnostic_only",
        "score_effect": flow.get("score_effect", "diagnostic_only"),
    }


def _topic_applies(text: str, grade: dict[str, Any], topic_check: dict[str, Any]) -> bool:
    # STAGE22E20I_ROUTER_OWNED_LOGIC_TOPIC_APPLICABILITY_V1
    # Explicit router selection is authoritative. Text aliases
    # remain a fallback only when no logic-check route exists.
    routed_logic_topic_id = str(
        grade.get("logic_check_topic_id") or ""
    ).strip()
    if routed_logic_topic_id:
        current_logic_topic_id = str(
            topic_check.get("topic_id") or ""
        ).strip()
        return bool(
            current_logic_topic_id
            and current_logic_topic_id
            == routed_logic_topic_id
        )

    topic_id = topic_check.get("topic_id")

    strategy = grade.get("difficulty_strategy") or {}
    if strategy.get("topic_id") == topic_id or strategy.get("topic") == topic_id:
        return True

    topic_aliases = topic_check.get("topic_aliases") or []
    lowered = text.lower()

    for alias in topic_aliases:
        if str(alias).lower() in lowered:
            return True

    return False



def evaluate_logic_checks(
    answer_text: str,
    grade: dict[str, Any] | None = None,
    bank_path: str | Path | None = None,
) -> dict[str, Any]:
    grade = grade or {}
    path = Path(bank_path) if bank_path else DEFAULT_BANK

    if not path.exists():
        return {
            "version": "logic_check_evaluator_v1",
            "applicable": False,
            "mode": "skip",
            "reason": f"logic check bank not found: {path}",
            "findings": [],
        }

    bank = _load_json(path)
    text = _normalize_text(answer_text)

    findings: list[dict[str, Any]] = []
    deduction_elements: list[str] = []
    next_practice_points: list[str] = []
    answer_flow_evaluation: dict[str, Any] | None = None
    topic_id = None
    topic_name = None
    recommended_ceiling: float | None = None
    profile: dict[str, Any] = {}
    canonical_axis_alignment_evaluation = {
        "version": "canonical_axis_alignment_v1",
        "score_effect": "none",
        "direct_score_application": False,
        "alignments": [],
        "summary": {
            "alignment_count": 0,
            "status_counts": {},
            "fatal_count": 0,
        },
    }
    sil_relation_integrity_evaluation = {
        "version": "sil_relation_integrity_v1",
        "marker": "SIL_RELATION_INTEGRITY_V1",
        "applicable": False,
        "status": "not_applicable",
        "fatal_error_detected": False,
        "findings": [],
    }


    # LOGIC_CHECK_PREFERRED_TOPIC_PATCH
    # Prefer a precise topic selected by upstream model-answer routing.
    # Without this, broad keyword overlap can make phase3b apply a neighboring
    # topic's deterministic checks, e.g. damping-ratio checks on a resonance
    # frequency-response answer.
    _topic_logic_checks_for_evaluation = bank.get("topic_logic_checks", [])
    _topic_routing_error = ""

    try:
        _preferred_logic_topic_id = None

        for _key in ("logic_check_topic_id", "topic_id", "inferred_topic_id", "primary_topic_id"):
            _value = grade.get(_key) if isinstance(grade, dict) else None
            if isinstance(_value, str) and _value.strip():
                _preferred_logic_topic_id = _value.strip()
                break

        if not _preferred_logic_topic_id and isinstance(grade, dict):
            _ref = grade.get("model_answer_reference") or {}
            if isinstance(_ref, dict):
                _primary = _ref.get("primary_reference") or {}
                if isinstance(_primary, dict):
                    _value = _primary.get("topic_id")
                    if isinstance(_value, str) and _value.strip():
                        _preferred_logic_topic_id = _value.strip()

                if not _preferred_logic_topic_id:
                    _candidates = _ref.get("candidates") or []
                    if isinstance(_candidates, list) and _candidates:
                        _candidate = _candidates[0]

                        if isinstance(_candidate, dict):
                            _answer = _candidate.get("answer") or {}

                            if isinstance(_answer, dict):
                                _value = _answer.get("topic_id")

                                if isinstance(_value, str) and _value.strip():
                                    _preferred_logic_topic_id = _value.strip()

        if _preferred_logic_topic_id and isinstance(_topic_logic_checks_for_evaluation, list):
            _matched_topic_checks = [
                _topic_check
                for _topic_check in _topic_logic_checks_for_evaluation
                if isinstance(_topic_check, dict)
                and _topic_check.get("topic_id") == _preferred_logic_topic_id
            ]

            if _matched_topic_checks:
                _topic_logic_checks_for_evaluation = _matched_topic_checks
    except Exception as routing_error:
        _topic_logic_checks_for_evaluation = []
        _topic_routing_error = repr(routing_error)

    llm_profile_enabled = False

    _stage25g3e_internal_compact_secondary_topic_id = (
        _stage25g3e2_read_internal_transport_value(
            grade,
            _STAGE25G3E_INTERNAL_COMPACT_SECONDARY_KEY,
            "",
            normalize_string=True,
        )
    )

    _stage25g3e_preselected_secondary_candidates: list[Any] = []
    _stage25g3e_compact_secondary_topic_id = (
        _stage25g3e_internal_compact_secondary_topic_id
    )
    _stage25g3e_multi_topic_ids = _stage25g3e_multi_topic_batch_ids(
        grade,
        answer_text,
        str(_preferred_logic_topic_id or "").strip(),
        bank.get("topic_logic_checks", []),
    )

    if _stage25g3e_multi_topic_ids:
        _stage25g3e_compact_secondary_topic_id = ""
    elif not _stage25g3e_internal_compact_secondary_topic_id:
        (
            _stage25g3e_preselected_secondary_candidates,
            _stage25g3e_compact_secondary_topic_id,
        ) = _stage25g3e_preselect_compact_secondary(
            answer_text,
            str(_preferred_logic_topic_id or "").strip(),
            bank.get("topic_logic_checks", []),
        )

    for topic_check in _topic_logic_checks_for_evaluation:
        topic_check_enabled = bool(
            topic_check.get("enabled", True)
        )

        if not _topic_applies(
            text,
            grade,
            topic_check,
        ):
            continue

        topic_id = topic_check.get("topic_id")
        topic_name = topic_check.get("topic_name")
        answer_flow_evaluation = _evaluate_answer_flow(
            text,
            topic_check.get("answer_flow"),
        )
        if answer_flow_evaluation is not None:
            flow_missing = answer_flow_evaluation.get("missing_required_stages", [])
            if flow_missing:
                findings.append({
                    "id": "answer_flow_required_stage_missing",
                    "severity": "major",
                    "message": "문제의 핵심 전개 단계 중 실질 근거가 확인되지 않는 단계가 있습니다.",
                    "affected_layers": ["C"],
                    "missing_stage_ids": flow_missing,
                    "score_effect": answer_flow_evaluation.get("score_effect"),
                    "engine": "answer_flow_evaluator_v1",
                })
                _append_unique(deduction_elements, "문제 요구 단계의 실질 설명 누락")
            if answer_flow_evaluation.get("order_reversal_detected"):
                findings.append({
                    "id": "answer_flow_order_reversal_diagnostic",
                    "severity": "minor",
                    "message": "핵심 단계가 권장 순서와 다르게 나타납니다. 논리 연결을 검토하세요.",
                    "affected_layers": ["C"],
                    "stage_ids": answer_flow_evaluation.get("order_reversal_stage_ids", []),
                    "score_effect": "diagnostic_only",
                    "engine": "answer_flow_evaluator_v1",
                })

        # A generated Topic Pack may intentionally disable deterministic
        # checks while keeping an active JSON-profile LLM verifier.
        #
        # In that case, enabled=false means "profile-only", not
        # "disable the entire topic". Do not execute wrong_patterns,
        # deterministic major checks, or question-type pattern checks.
        llm_profile_enabled = False
        try:
            from grading.evidence.logic_llm_verifier import (
                load_logic_check_profile,
                verify_logic_with_llm,
            )

            profile = load_logic_check_profile(
                str(topic_id)
            )

            # STAGE22E3_PROFILE_ONLY_CANONICAL_AXIS_RUNTIME_V1
            llm_profile_enabled = (
                isinstance(profile, dict)
                and bool(profile.get("enabled", True))
            )
            if llm_profile_enabled:
                profile_topic_context = dict(topic_check)
                profile_topic_context[
                    "_stage22_canonical_context"
                ] = {
                    "topic_check": topic_check,
                    "model_answer_reference": grade.get(
                        "model_answer_reference"
                    ),
                    "question_demand_evidence": (
                        grade.get(
                            "question_demand_evidence_for_score"
                        )
                        or grade.get(
                            "question_demand_evidence"
                        )
                    ),
                    "question_analysis": grade.get(
                        "question_analysis"
                    ),
                }
                canonical_axes = (
                    _build_canonical_axis_context(
                        profile_topic_context
                    )
                )
                demand_bound_axes = [
                    axis
                    for axis in canonical_axes
                    if isinstance(axis, dict)
                    and axis.get("demand_refs")
                ]
                canonical_axes = (
                    demand_bound_axes[:24]
                    if demand_bound_axes
                    else canonical_axes[:24]
                )

                if _stage25g3e_multi_topic_ids:
                    from grading.evidence.logic_llm_verifier import (
                        verify_logic_topics_with_llm,
                    )

                    profile_evaluation = verify_logic_topics_with_llm(
                        answer_text,
                        _stage25g3e_multi_topic_ids,
                    )
                    llm_profile_enabled = True
                elif (
                    _stage25g3e_internal_compact_secondary_topic_id
                    and str(topic_id or '').strip()
                    == _stage25g3e_internal_compact_secondary_topic_id
                ):
                    semantic_topic_check = dict(topic_check)
                    semantic_topic_check['llm_profile'] = profile
                    semantic_topic_check[
                        '_stage22_canonical_context'
                    ] = {
                        'topic_check': topic_check,
                        'model_answer_reference': grade.get(
                            'model_answer_reference'
                        ),
                        'question_demand_evidence': (
                            grade.get(
                                'question_demand_evidence_for_score'
                            )
                            or grade.get(
                                'question_demand_evidence'
                            )
                        ),
                        'question_analysis': grade.get(
                            'question_analysis'
                        ),
                    }
                    semantic_result = (
                        _evaluate_topic_fatal_checks_with_llm(
                            text,
                            semantic_topic_check,
                        )
                    )
                    returned_alignment = (
                        semantic_topic_check.get(
                            '_stage22_axis_alignment_evaluation'
                        )
                    )
                    if isinstance(semantic_result, dict):
                        profile_evaluation = dict(
                            semantic_result
                        )
                    elif isinstance(semantic_result, list):
                        profile_evaluation = {
                            'findings': list(semantic_result),
                        }
                    else:
                        profile_evaluation = {
                            'findings': [],
                        }
                    if isinstance(returned_alignment, dict):
                        profile_evaluation.setdefault(
                            'canonical_axis_alignment_evaluation',
                            returned_alignment,
                        )
                    llm_profile_enabled = True
                elif _stage25g3e_compact_secondary_topic_id:
                    profile_evaluation = (
                        _stage25g3e_pass_profile_evaluation()
                    )
                else:
                    profile_evaluation = (
                        verify_logic_with_llm(
                        answer_text,
                        str(topic_id),
                        canonical_axes=canonical_axes,
                    )
                    )
        except Exception as error:
            findings.append(
                {
                    "id": (
                        "llm_profile_verifier_"
                        "unavailable"
                    ),
                    "severity": "minor",
                    "message": (
                        "JSON-profile LLM Logic "
                        "Check를 실행하지 못해 "
                        "fatal 판정을 건너뛰었습니다: "
                        f"{error}"
                    ),
                    "correct_rule": (
                        "LLM verifier 실패 시 "
                        "fatal cap을 적용하지 않습니다."
                    ),
                    "affected_layers": ["C"],
                    "engine": (
                        "llm_verifier_profile_v1"
                    ),
                    "diagnostic": {
                        "ok": False,
                        "error": repr(error),
                    },
                }
            )

            profile = {}
            profile_evaluation = {}
        else:
            if llm_profile_enabled:
                if not isinstance(
                    profile_evaluation,
                    dict,
                ):
                    profile_evaluation = {}

                # STAGE22E10_PROFILE_ALIGNMENT_ENVELOPE_MERGE_V1
                profile_alignment_payload = (
                    profile_evaluation.get(
                        "canonical_axis_alignment_evaluation"
                    )
                    if isinstance(
                        profile_evaluation.get(
                            "canonical_axis_alignment_evaluation"
                        ),
                        dict,
                    )
                    else profile_evaluation
                )
                canonical_axis_alignment_evaluation = (
                    _normalize_canonical_axis_alignment_response(
                        profile_alignment_payload,
                        canonical_axes=canonical_axes,
                        answer_text=text,
                    )
                )
                existing_claim_signatures = {
                    str(
                        existing.get("claim_signature")
                        or ""
                    ).strip()
                    for existing in findings
                    if isinstance(existing, dict)
                }
                for axis_finding in (
                    _canonical_axis_alignment_to_findings(
                        canonical_axis_alignment_evaluation
                    )
                ):
                    claim_signature = str(
                        axis_finding.get("claim_signature")
                        or ""
                    ).strip()
                    if (
                        claim_signature
                        and claim_signature
                        in existing_claim_signatures
                    ):
                        continue
                    findings.append(axis_finding)
                    if claim_signature:
                        existing_claim_signatures.add(
                            claim_signature
                        )

                topic_name = (
                    profile.get("display_name")
                    or topic_name
                )

                for profile_finding in (
                    profile_evaluation.get(
                        "findings"
                    )
                    or []
                ):
                    if not isinstance(
                        profile_finding,
                        dict,
                    ):
                        continue

                    profile_finding = dict(
                        profile_finding
                    )

                    profile_finding.setdefault(
                        "engine",
                        "llm_verifier_profile_v1",
                    )

                    if any(
                        isinstance(existing, dict)
                        and (
                            existing.get("id")
                            == profile_finding.get("id")
                            or (
                                existing.get(
                                    "source_rule_id"
                                )
                                and existing.get(
                                    "source_rule_id"
                                )
                                == profile_finding.get(
                                    "source_rule_id"
                                )
                            )
                        )
                        for existing in findings
                    ):
                        continue

                    findings.append(
                        profile_finding
                    )

            # Profile-owned deterministic rules must not disappear merely
            # because compact multi-topic routing already consumed the single
            # LLM call.  Merge them independently of the LLM branch.
            if isinstance(profile, dict):
                try:
                    from grading.evidence.logic_llm_verifier import (
                        _authoritative_structured_findings,
                    )
                    cap_policy = profile.get("cap_policy")
                    default_ceiling = (
                        cap_policy.get("fatal_recommended_ceiling")
                        if isinstance(cap_policy, dict)
                        else None
                    )
                    if not isinstance(default_ceiling, (int, float)):
                        default_ceiling = 10.0
                    deterministic_findings = (
                        _authoritative_structured_findings(
                            answer_text,
                            profile,
                            float(default_ceiling),
                        )
                    )
                except Exception:
                    deterministic_findings = []
                for deterministic_finding in deterministic_findings:
                    identity = str(
                        deterministic_finding.get("source_rule_id")
                        or deterministic_finding.get("rule_id")
                        or deterministic_finding.get("id")
                        or ""
                    )
                    if any(
                        isinstance(existing, dict)
                        and identity
                        and identity == str(
                            existing.get("source_rule_id")
                            or existing.get("rule_id")
                            or existing.get("id")
                            or ""
                        )
                        for existing in findings
                    ):
                        continue
                    findings.append(deterministic_finding)

        if llm_profile_enabled:
            practice_source = (
                profile.get(
                    "next_practice_points"
                )
                if isinstance(profile, dict)
                else None
            )

            if not practice_source:
                practice_source = (
                    topic_check.get(
                        "next_practice_points"
                    )
                    or []
                )

            for point in practice_source:
                _append_unique(
                    next_practice_points,
                    point,
                )

        if (
            str(topic_id or "").strip()
            == "sil_target_determination_risk_reduction_and_lifecycle"
        ):
            from grading.evidence.sil_relation_integrity import (
                evaluate_sil_relation_integrity,
            )

            sil_relation_integrity_evaluation = (
                evaluate_sil_relation_integrity(
                    answer_text
                )
            )
            for relation_finding in (
                sil_relation_integrity_evaluation.get(
                    "findings"
                )
                or []
            ):
                if not isinstance(
                    relation_finding,
                    dict,
                ):
                    continue
                relation_finding = dict(
                    relation_finding
                )
                rule_id = str(
                    relation_finding.get("rule_id")
                    or relation_finding.get(
                        "source_rule_id"
                    )
                    or ""
                ).strip()
                if any(
                    isinstance(existing, dict)
                    and rule_id
                    and rule_id
                    in {
                        str(
                            existing.get("rule_id")
                            or ""
                        ).strip(),
                        str(
                            existing.get(
                                "source_rule_id"
                            )
                            or ""
                        ).strip(),
                    }
                    for existing in findings
                ):
                    continue
                findings.append(relation_finding)

        if not topic_check_enabled:
            break

        for check in topic_check.get("fatal_checks", []):
            for pattern in (check.get("wrong_patterns") or check.get("patterns") or []):
                # Multiline/table rules depend on row boundaries.  Try the
                # immutable answer first; use normalized text only as a
                # compatibility fallback for symbol normalization.
                matched, ctx = _find_wrong_pattern(answer_text, pattern)
                if not matched:
                    matched, ctx = _find_wrong_pattern(text, pattern)
                if not matched:
                    continue

                if (
                    check.get("id") == "underdamped_as_divergence"
                    and _has_good_underdamped_divergence_separation(text)
                ):
                    continue

                finding = {
                    "id": check.get("id"),
                    "severity": check.get("severity", "fatal"),
                    "message": check.get("message"),
                    "correct_rule": check.get("correct_rule"),
                    "affected_layers": check.get("affected_layers", []),
                    "evidence": ctx,
                    "matched_pattern": pattern,
                }
                _copy_optional_fatal_rule_metadata(
                    finding,
                    check,
                )
                findings.append(finding)
                _append_unique(deduction_elements, check.get("message", "핵심 이론 오류"))
                ceiling = check.get("recommended_ceiling")
                if isinstance(ceiling, (int, float)):
                    recommended_ceiling = ceiling if recommended_ceiling is None else min(recommended_ceiling, float(ceiling))
                break

        # Semantic fatal fallback:
        # wrong_patterns are only a fast deterministic aid. If they do not catch
        # a fatal misconception, ask the LLM verifier to interpret the answer
        # against this topic's fatal rules in context.
        if not llm_profile_enabled and (not any(f.get("severity") == "fatal" for f in findings)):
            semantic_topic_check = dict(topic_check)
            semantic_topic_check["_stage22_canonical_context"] = {
                "topic_check": topic_check,
                "model_answer_reference": grade.get("model_answer_reference"),
                "question_demand_evidence": (
                    grade.get("question_demand_evidence_for_score")
                    or grade.get("question_demand_evidence")
                ),
                "question_analysis": grade.get("question_analysis"),
            }
            semantic_findings = _evaluate_topic_fatal_checks_with_llm(
                text,
                semantic_topic_check,
            )
            returned_alignment = semantic_topic_check.get(
                "_stage22_axis_alignment_evaluation"
            )
            if isinstance(returned_alignment, dict):
                canonical_axis_alignment_evaluation = returned_alignment

            for semantic_finding in semantic_findings:
                if any(
                    f.get("id") == semantic_finding.get("id")
                    or f.get("source_rule_id") == semantic_finding.get("source_rule_id")
                    for f in findings
                    if isinstance(f, dict)
                ):
                    continue

                findings.append(semantic_finding)
                _append_unique(
                    deduction_elements,
                    semantic_finding.get("message", "핵심 이론 오류")
                )

                ceiling = semantic_finding.get("recommended_ceiling")
                if semantic_finding.get("severity") == "fatal" and isinstance(ceiling, (int, float)):
                    recommended_ceiling = (
                        float(ceiling)
                        if recommended_ceiling is None
                        else min(recommended_ceiling, float(ceiling))
                    )

        if topic_check.get("topic_id") == "second_order_lag_response_by_damping_ratio":
            for deterministic_finding in _evaluate_second_order_deterministic_checks(text):
                if any(f.get("id") == deterministic_finding.get("id") for f in findings):
                    continue

                findings.append(deterministic_finding)
                _append_unique(
                    deduction_elements,
                    deterministic_finding.get("message", "핵심 이론 오류")
                )

                ceiling = deterministic_finding.get("recommended_ceiling")
                if isinstance(ceiling, (int, float)):
                    recommended_ceiling = (
                        float(ceiling)
                        if recommended_ceiling is None
                        else min(recommended_ceiling, float(ceiling))
                    )

        for check in topic_check.get("major_checks", []):
            required = check.get("required_patterns", [])
            min_required = int(check.get("min_required", len(required)))
            count, hits = _count_required_patterns(text, required)

            if count < min_required:
                findings.append(
                    {
                        "id": check.get("id"),
                        "severity": check.get("severity", "major"),
                        "message": check.get("message"),
                        "correct_rule": check.get("correct_rule"),
                        "affected_layers": check.get("affected_layers", []),
                        "hit_count": count,
                        "min_required": min_required,
                        "matched_patterns": hits,
                    }
                )
                _append_unique(deduction_elements, check.get("message", "핵심 이론 설명 부족"))

        for check in topic_check.get("question_type_checks", []):
            axes = check.get("required_axes", [])
            min_required = int(check.get("min_required", 0))
            hit_axes = [axis for axis in axes if str(axis).lower() in text.lower()]

            if len(hit_axes) < min_required:
                findings.append(
                    {
                        "id": check.get("id"),
                        "severity": check.get("severity", "minor"),
                        "message": check.get("message"),
                        "affected_layers": check.get("affected_layers", []),
                        "hit_count": len(hit_axes),
                        "min_required": min_required,
                        "matched_axes": hit_axes,
                        "required_axes": axes,
                    }
                )
                _append_unique(deduction_elements, check.get("message", "비교축 부족"))

        for point in topic_check.get("next_practice_points", []):
            _append_unique(next_practice_points, point)

        break

    # The second-order damping claim evaluator is topic-specific.
    # Do not apply it to neighboring topics such as frequency-response/resonance,
    # otherwise damping-ratio profile findings leak into resonance evaluations.
    if topic_id == "second_order_lag_response_by_damping_ratio":
        if llm_profile_enabled:
            findings = (
                _filter_second_order_legacy_fatal_findings(
                    findings
                )
            )
        else:
            findings = (
                _apply_second_order_claim_evaluator(
                    text,
                    findings,
                )
            )
    # Logic Check는 D/E를 직접 평가하지 않는다.
    # D/E는 de_claim_trust metadata의 target일 뿐 finding affected layer가 아니다.
    for _finding in findings:
        if isinstance(_finding, dict):
            _layers = _finding.get("affected_layers")
            if isinstance(_layers, list):
                _clean_layers = [layer for layer in _layers if layer in ("A", "B", "C")]
                _finding["affected_layers"] = _clean_layers or ["C"]

    # Rebuild deduction/cap state after claim-based fatal arbitration.
    deduction_elements = []
    recommended_ceiling = None
    for finding in findings:
        if not isinstance(finding, dict):
            continue

        msg = str(finding.get("message") or "").strip()
        if msg:
            _append_unique(deduction_elements, msg)

        ceiling = finding.get("recommended_ceiling")
        if finding.get("severity") == "fatal" and isinstance(ceiling, (int, float)):
            recommended_ceiling = (
                float(ceiling)
                if recommended_ceiling is None
                else min(recommended_ceiling, float(ceiling))
            )

    mode = _mode_from_findings(findings)
    fatal_error_detected = any(
        isinstance(finding, dict)
        and finding.get("severity") == "fatal"
        for finding in findings
    )

    profile_score_policy = (
        profile.get("score_policy")
        if isinstance(profile, dict)
        else {}
    )

    if not isinstance(profile_score_policy, dict):
        profile_score_policy = {}

    explicit_score_effect = str(
        profile_score_policy.get("score_effect")
        or ""
    ).strip()

    diagnostic_only_policy = (
        explicit_score_effect
        == "diagnostic_only"
    )

    configured_caps = {}
    raw_caps = profile_score_policy.get(
        "fatal_layer_caps"
    )

    if isinstance(raw_caps, dict):
        for layer_id in ("B", "C"):
            value = raw_caps.get(layer_id)

            if (
                isinstance(value, (int, float))
                and not isinstance(value, bool)
                and float(value) >= 0.0
            ):
                configured_caps[layer_id] = float(value)

    configured_ceiling = profile_score_policy.get(
        "recommended_ceiling"
    )

    if (
        fatal_error_detected
        and isinstance(
            configured_ceiling,
            (int, float),
        )
        and not isinstance(
            configured_ceiling,
            bool,
        )
    ):
        configured_ceiling = float(
            configured_ceiling
        )

        recommended_ceiling = (
            configured_ceiling
            if recommended_ceiling is None
            else min(
                recommended_ceiling,
                configured_ceiling,
            )
        )

    elif (
        fatal_error_detected
        and recommended_ceiling is None
        and not configured_caps
        and not diagnostic_only_policy
    ):
        # Profiles without explicit diagnostic-only retain legacy fallback.
        recommended_ceiling = 10.0

    score_effect = "none"

    if diagnostic_only_policy:
        score_effect = "diagnostic_only"
        configured_caps = {}
        recommended_ceiling = None

    elif (
        fatal_error_detected
        and configured_caps
        and profile_score_policy.get(
            "scope"
        )
        == "theory_core_topic_profile"
    ):
        score_effect = "B_C_only"

    result = {
        "version": "logic_check_evaluator_v1",
        "applicable": topic_id is not None,
        "topic_id": topic_id,
        "topic_name": topic_name,
        "mode": mode,
        "fatal_error_detected": fatal_error_detected,
        "findings": findings,
        "answer_flow_evaluation": answer_flow_evaluation,
        "sil_relation_integrity_evaluation": (
            sil_relation_integrity_evaluation
        ),
        "canonical_axis_alignment_evaluation": (
            canonical_axis_alignment_evaluation
        ),
        "generic_claim_relation_evaluation": (
            normalize_generic_claim_relations(
                canonical_axis_alignment_evaluation
            )
        ),
        "deduction_elements": deduction_elements,
        "next_practice_points": next_practice_points,
        "score_policy": {
            "theory_core_fatal_error": fatal_error_detected,
            "recommended_ceiling": recommended_ceiling,
            "reason": (
                profile_score_policy.get("reason")
                or (
                    "Logic Check에서 THEORY_CORE 핵심 "
                    "이론 오류가 감지됨"
                    if fatal_error_detected
                    else ""
                )
            ),
            "scope": profile_score_policy.get(
                "scope",
                "legacy_logic_check",
            ),
            "status": profile_score_policy.get(
                "status",
                "active",
            ),
            "score_effect": score_effect,
            "direct_score_application": bool(
                profile_score_policy.get(
                    "direct_score_application",
                    score_effect == "B_C_only",
                )
            )
            and score_effect == "B_C_only",
            "diagnostic_only": diagnostic_only_policy,
            "layer_caps": (
                configured_caps
                if score_effect == "B_C_only"
                else {}
            ),
            "direct_d_e_effect": "none",
        },
    }

    if _topic_routing_error:
        result["topic_routing_diagnostic"] = {
            "ok": False,
            "error": _topic_routing_error,
            "fallback": "skip_topic_logic_checks",
            "reason": (
                "주제 라우팅 실패로 전체 로직 체크 bank 적용을 "
                "중단했습니다."
            ),
        }

    major_error_detected = any(f.get("severity") == "major" for f in findings)
    minor_or_warn_detected = any(
        f.get("severity") in {"minor", "warn", "warning"} for f in findings
    )

    if fatal_error_detected:
        de_claim_trust_status = "limited"
        de_claim_trust_message = (
            "Logic Check fatal이 감지되어 이 topic을 전제로 한 D/E 현장 적용·결론 주장은 제한적으로 신뢰합니다."
        )
    elif major_error_detected:
        de_claim_trust_status = "not_invalidated"
        de_claim_trust_message = (
            "Logic Check fatal은 없지만 major gap이 남아 있어, 이 topic 기반 D/E 주장은 반증되지는 않았으나 충분히 입증된 것으로 보지는 않습니다."
        )
    elif minor_or_warn_detected:
        de_claim_trust_status = "trusted_with_notes"
        de_claim_trust_message = (
            "Logic Check fatal/major는 없어 이 topic 기반 D/E 주장은 대체로 신뢰 가능하나, 일부 보완 지점이 있습니다."
        )
    else:
        de_claim_trust_status = "trusted"
        de_claim_trust_message = (
            "Logic Check finding이 없어 이 topic을 기반으로 한 D/E 현장 적용·결론 주장은 이론적으로 신뢰 가능합니다."
        )

    result["de_claim_trust_evaluation"] = {
        "enabled": topic_id is not None,
        "target_layers": ["D", "E"],
        "score_effect": "none",
        "status": de_claim_trust_status,
        "message": de_claim_trust_message,
        "rule": "D/E 점수는 A/B/C/D/E scoring model에서만 산정하며 Logic Check는 D/E claim trust만 제공합니다.",
    }

    # STAGE25G3_FAIL_CLOSED_SECONDARY_PROFILE_COMPOSITION_V1
    if (
        isinstance(grade, dict)
        and not bool(
            _stage25g3e2_read_internal_transport_value(
        grade,
        "_logic_check_secondary_replay",
        False,
    )
        )
    ):
        if _stage25g3e_internal_compact_secondary_topic_id:
            candidates = []
        else:
            candidates = list(
                _stage25g3e_preselected_secondary_candidates
            )
        secondary_rows: list[dict[str, Any]] = []

        for candidate in candidates:
            secondary_topic_id = str(
                candidate.get("topic_id") or ""
            ).strip()
            if not secondary_topic_id:
                continue

            secondary_grade = dict(grade)
            secondary_grade["_logic_check_secondary_replay"] = True
            for key in (
                "logic_check_topic_id",
                "topic_id",
                "inferred_topic_id",
                "primary_topic_id",
            ):
                secondary_grade[key] = secondary_topic_id

            _stage25g3e_secondary_topic_id = (
                _stage25g3e_candidate_topic_id(
                    secondary_grade
                )
            )
            if (
                _stage25g3e_compact_secondary_topic_id
                and _stage25g3e_secondary_topic_id
                == _stage25g3e_compact_secondary_topic_id
            ):
                secondary_grade[
                    _STAGE25G3E_INTERNAL_COMPACT_SECONDARY_KEY
                ] = _stage25g3e_compact_secondary_topic_id
            evaluation = evaluate_logic_checks(
                answer_text,
                secondary_grade,
                path,
            )
            result = (
                _stage25g3f_merge_secondary_fatal_ceiling(
                    result,
                    evaluation,
                    _stage25g3e_secondary_topic_id,
                )
            )
            if (
                isinstance(evaluation, dict)
                and evaluation.get("applicable") is True
            ):
                secondary_rows.append(
                    {
                        "topic_id": secondary_topic_id,
                        "activation": candidate.get("activation"),
                        "evaluation": evaluation,
                    }
                )

        if secondary_rows:
            result = _merge_secondary_logic_evaluations(
                result,
                secondary_rows,
            )

    result['single_llm_owner_evaluation'] = {
        'version': 'stage25g3e_single_call_owner_v7',
        'compact_secondary_topic_id': (
            _stage25g3e_compact_secondary_topic_id
        ),
        'internal_compact_secondary': bool(
            _stage25g3e_internal_compact_secondary_topic_id
        ),
        'primary_profile_verifier_skipped': bool(
            _stage25g3e_compact_secondary_topic_id
            and not _stage25g3e_internal_compact_secondary_topic_id
        ),
        'semantic_llm_owner': (
            'multi_topic_batch'
            if _stage25g3e_multi_topic_ids
            else (
                'secondary_compact_helper'
                if _stage25g3e_compact_secondary_topic_id
                else 'primary_profile_verifier'
            )
        ),
        'multi_topic_ids': _stage25g3e_multi_topic_ids,
        'max_llm_calls': 1,
    }
    return result




# STAGE19B2_EXISTING_SEMANTIC_RESPONSE_NORMALIZATION_V2
def _normalize_topic_fatal_semantic_response(
    value: Any,
) -> Any:
    # No new technical judgement is created here.
    # Only explicit asserted major/fatal checks become findings.
    if not isinstance(value, dict):
        return value

    normalized = dict(value)

    for container_key in (
        "result",
        "output",
        "analysis",
    ):
        nested = normalized.get(container_key)

        if not isinstance(nested, dict):
            continue

        if not any(
            key in nested
            for key in (
                "findings",
                "checks",
                "verdict",
                "confidence",
                "reason",
            )
        ):
            continue

        for key in (
            "findings",
            "checks",
            "verdict",
            "confidence",
            "reason",
        ):
            if key not in normalized and key in nested:
                normalized[key] = nested[key]

    if isinstance(normalized.get("findings"), list):
        return normalized

    checks = normalized.get("checks")

    if not isinstance(checks, list):
        return normalized

    findings = []

    for row in checks:
        if not isinstance(row, dict):
            continue

        if row.get("asserted") is not True:
            continue

        severity = str(
            row.get("severity")
            or row.get("status")
            or ""
        ).strip().lower()

        if severity not in {"major", "fatal"}:
            continue

        rule_id = str(
            row.get("rule_id")
            or row.get("id")
            or ""
        ).strip()

        if not rule_id:
            continue

        finding = {
            "rule_id": rule_id,
            "severity": severity,
            "candidate_id": str(
                row.get("candidate_id") or ""
            ).strip(),
            "evidence": str(
                row.get("evidence") or ""
            ).strip(),
            "message": str(
                row.get("message")
                or row.get("reason")
                or ""
            ).strip(),
            "correct_rule": str(
                row.get("correct_rule")
                or row.get("correction")
                or ""
            ).strip(),
        }

        confidence = row.get(
            "confidence",
            normalized.get("confidence"),
        )

        if confidence is not None:
            finding["confidence"] = confidence

        findings.append(finding)

    normalized["findings"] = findings
    normalized["semantic_response_normalization"] = {
        "marker": (
            "STAGE19B2_EXISTING_SEMANTIC_"
            "RESPONSE_NORMALIZATION_V2"
        ),
        "source": "existing_checks",
        "asserted_required": True,
        "allowed_statuses": ["major", "fatal"],
        "new_rule_owner_created": False,
        "score_effect": "none",
    }
    return normalized



# STAGE19D_EXISTING_SEMANTIC_SCHEMA_REPAIR_V1

# STAGE19F_EXISTING_FATAL_RULE_JSON_SCHEMA_V1
def _topic_fatal_semantic_json_schema(
    topic_check: dict[str, Any],
) -> dict[str, Any]:
    # The enum comes only from the existing Topic Profile rule IDs.
    fatal_checks = topic_check.get("fatal_checks")

    if not isinstance(fatal_checks, list):
        fatal_checks = []

    rule_ids = []

    for row in fatal_checks:
        if not isinstance(row, dict):
            continue

        rule_id = str(
            row.get("id")
            or row.get("rule_id")
            or ""
        ).strip()

        if rule_id and rule_id not in rule_ids:
            rule_ids.append(rule_id)

    rule_id_schema: dict[str, Any] = {
        "type": "string",
    }

    if rule_ids:
        rule_id_schema["enum"] = rule_ids

    check_schema = {
        "type": "object",
        "properties": {
            "rule_id": rule_id_schema,
            "status": {
                "type": "string",
                "enum": [
                    "pass",
                    "major",
                    "fatal",
                ],
            },
            "asserted": {
                "type": "boolean",
            },
            "candidate_id": {
                "type": "string",
            },
            "evidence": {
                "type": "string",
            },
            "reason": {
                "type": "string",
            },
            "correction": {
                "type": "string",
            },
            "confidence": {
                "type": "number",
                "minimum": 0.0,
                "maximum": 1.0,
            },
        },
        "required": [
            "rule_id",
            "status",
            "asserted",
            "candidate_id",
            "evidence",
            "reason",
            "correction",
            "confidence",
        ],
        "additionalProperties": False,
    }

    finding_schema = {
        "type": "object",
        "properties": {
            "candidate_id": {
                "type": "string",
            },
            "rule_id": rule_id_schema,
            "severity": {
                "type": "string",
                "enum": [
                    "major",
                    "fatal",
                ],
            },
            "message": {
                "type": "string",
            },
            "correct_rule": {
                "type": "string",
            },
            "confidence": {
                "type": "number",
                "minimum": 0.0,
                "maximum": 1.0,
            },
        },
        "required": [
            "candidate_id",
            "rule_id",
            "severity",
            "message",
            "correct_rule",
            "confidence",
        ],
        "additionalProperties": False,
    }

    return {
        "type": "object",
        "properties": {
            "verdict": {
                "type": "string",
                "enum": [
                    "pass",
                    "warn",
                    "fatal",
                ],
            },
            "confidence": {
                "type": "number",
                "minimum": 0.0,
                "maximum": 1.0,
            },
            "reason": {
                "type": "string",
            },
            "checks": {
                "type": "array",
                "items": check_schema,
            },
            "findings": {
                "type": "array",
                "items": finding_schema,
            },
        },
        "required": [
            "verdict",
            "confidence",
            "reason",
            "checks",
            "findings",
        ],
        "additionalProperties": False,
    }


def _repair_topic_fatal_semantic_schema_once(
    *,
    prompt: str,
    initial_response: Any,
    topic_check: dict[str, Any],
) -> Any:
    # Retry once only when the existing verifier omitted its schema.
    normalized = (
        _normalize_topic_fatal_semantic_response(
            initial_response
        )
    )

    if (
        isinstance(normalized, dict)
        and isinstance(
            normalized.get("findings"),
            list,
        )
    ):
        return normalized

    if not isinstance(normalized, dict):
        return normalized

    fatal_checks = topic_check.get(
        "fatal_checks"
    )

    if not isinstance(fatal_checks, list):
        return normalized

    existing_rules = []

    for row in fatal_checks:
        if not isinstance(row, dict):
            continue

        rule_id = str(
            row.get("id")
            or row.get("rule_id")
            or ""
        ).strip()

        if not rule_id:
            continue

        existing_rules.append(
            {
                "rule_id": rule_id,
                "condition": str(
                    row.get("message")
                    or row.get("condition")
                    or ""
                ).strip(),
                "correct_rule": str(
                    row.get("correct_rule")
                    or ""
                ).strip(),
            }
        )

    if not existing_rules:
        return normalized

    import json
    from grading.evidence.logic_llm_verifier import (
        _call_ollama_json,
    )

    repair_prompt = (
        "이전 기술 검증 응답은 필수 schema를 누락했다.\n"
        "새로운 기술 판단이나 새로운 rule id를 만들지 말고, "
        "아래 기존 rule id만 사용하여 이전 판정을 구조화하라.\n"
        "각 rule을 checks에 정확히 한 번 포함한다.\n"
        "답안이 해당 오개념을 직접 주장한 경우에만 "
        "asserted=true 및 status=major 또는 fatal로 기록한다.\n"
        "직접 주장하지 않았거나 근거가 불충분하면 "
        "asserted=false 및 status=pass로 기록한다.\n"
        "findings에는 asserted=true인 major/fatal만 포함한다.\n"
        "반드시 JSON 객체만 반환한다.\n\n"
        "기존 rule 목록:\n"
        + json.dumps(
            existing_rules,
            ensure_ascii=False,
            sort_keys=True,
        )
        + "\n\n이전 응답:\n"
        + json.dumps(
            normalized,
            ensure_ascii=False,
            sort_keys=True,
        )
        + "\n\n원래 검증 지시:\n"
        + str(prompt)
        + "\n\n필수 출력 필드: "
        "verdict, confidence, reason, checks, findings"
    )

    repaired = (
        _normalize_topic_fatal_semantic_response(
            _call_ollama_json(
                repair_prompt,
                format_schema=(
                    _topic_fatal_semantic_json_schema(
                        topic_check
                    )
                ),
            )
        )
    )

    if not (
        isinstance(repaired, dict)
        and isinstance(
            repaired.get("findings"),
            list,
        )
    ):
        return normalized

    repaired[
        "semantic_schema_repair"
    ] = {
        "marker": (
            "STAGE19D_EXISTING_SEMANTIC_"
            "SCHEMA_REPAIR_V1"
        ),
        "attempt_count": 1,
        "rule_source": (
            "existing_topic_fatal_checks"
        ),
        "new_rule_owner_created": False,
        "direct_reason_to_rule_inference": False,
        "score_effect": "none",
    }
    return repaired


# STAGE19J_EXISTING_FATAL_PER_RULE_EVALUATION_V1
def _single_topic_fatal_finding_schema(
    rule_id: str,
) -> dict[str, Any]:
    return {
        "type": "object",
        "properties": {
            "findings": {
                "type": "array",
                "maxItems": 1,
                "items": {
                    "type": "object",
                    "properties": {
                        "rule_id": {
                            "type": "string",
                            "const": rule_id,
                        },
                        "severity": {
                            "type": "string",
                            "enum": [
                                "major",
                                "fatal",
                            ],
                        },
                        "evidence": {
                            "type": "string",
                        },
                        "confidence": {
                            "type": "number",
                            "minimum": 0.0,
                            "maximum": 1.0,
                        },
                    },
                    "required": [
                        "rule_id",
                        "severity",
                        "evidence",
                        "confidence",
                    ],
                    "additionalProperties": False,
                },
            },
        },
        "required": [
            "findings",
        ],
        "additionalProperties": False,
    }


def _single_topic_fatal_prompt(
    text: str,
    check: dict[str, Any],
) -> str:
    rule_id = str(
        check.get("id")
        or check.get("rule_id")
        or ""
    ).strip()
    condition = str(
        check.get("message")
        or check.get("condition")
        or ""
    ).strip()
    correct_rule = str(
        check.get("correct_rule")
        or ""
    ).strip()

    return (
        "다음 답안이 아래 기존 fatal rule 하나를 "
        "직접 위반하는지만 판정하라.\n"
        "새로운 rule id 또는 새로운 기술 기준을 만들지 않는다.\n"
        "답안에 오개념이 직접 주장된 경우에만 findings에 "
        "항목 하나를 기록한다.\n"
        "누락, 애매함, 설명 부족 또는 추론만으로는 "
        "findings를 만들지 않는다.\n"
        "evidence는 답안에서 공백을 포함해 직접 복사한 "
        "짧은 원문이어야 한다.\n"
        "답안이 잘못된 표현을 부정하거나 정정하는 문맥이면 "
        "findings를 만들지 않는다.\n"
        "반드시 제공된 JSON schema만 반환한다.\n\n"
        f"rule_id: {rule_id}\n"
        f"오류 조건: {condition}\n"
        f"정정 기준: {correct_rule}\n\n"
        "답안:\n"
        + str(text)
    )


def _evaluate_topic_fatal_checks_with_llm_legacy_contract(text: str, topic_check: dict[str, Any]) -> list[dict[str, Any]]:
    """Use an LLM to semantically verify topic fatal rules.

    Regex wrong_patterns are kept as a fast deterministic path, but they are not
    expressive enough for professional-engineering answers. This verifier reads
    the answer in context and checks whether the answer actually asserts one of
    the topic's fatal misconceptions.

    Safety:
    - If the verifier is unavailable, return no fatal finding.
    - If confidence is below threshold, downgrade fatal to major.
    - Contrastive/corrective statements must not be treated as fatal.
    """
    fatal_checks = topic_check.get("fatal_checks") or []
    if not isinstance(fatal_checks, list) or not fatal_checks:
        return []

    topic_id = str(topic_check.get("topic_id") or "").strip()
    topic_name = str(topic_check.get("topic_name") or "").strip()

    rules: list[dict[str, Any]] = []
    rule_map: dict[str, dict[str, Any]] = {}

    for check in fatal_checks:
        if not isinstance(check, dict):
            continue

        rid = str(check.get("id") or "").strip()
        if not rid:
            continue

        rule = {
            "id": rid,
            "message": check.get("message"),
            "correct_rule": check.get("correct_rule"),
            "recommended_ceiling": check.get("recommended_ceiling", 10.0),
            "examples_or_patterns": check.get("wrong_patterns", []),
        }
        rules.append(rule)
        rule_map[rid] = check

    if not rules:
        return []

    def _diagnostic_finding(
        reason: str,
        error: Exception | None = None,
    ) -> list[dict[str, Any]]:
        diagnostic = {
            "ok": False,
            "reason": reason,
            "error": (
                repr(error)
                if error is not None
                else ""
            ),
        }

        return [
            {
                "id": (
                    "topic_fatal_semantic_"
                    "llm_error"
                ),
                "severity": "minor",
                "message": (
                    "Topic fatal LLM verifier를 "
                    "사용할 수 없어 semantic "
                    "fatal 판정을 건너뛰었습니다: "
                    f"{reason}"
                ),
                "correct_rule": (
                    "LLM verifier 실패 시 fatal "
                    "cap을 적용하지 않습니다."
                ),
                "affected_layers": ["C"],
                "engine": (
                    "topic_fatal_semantic_llm_v1"
                ),
                "diagnostic": diagnostic,
            }
        ]

    def _finite_confidence(
        value: Any,
        field_name: str,
    ) -> float:
        if isinstance(value, bool):
            raise ValueError(
                f"{field_name} must not be bool"
            )

        try:
            confidence = float(value)
        except (
            TypeError,
            ValueError,
            OverflowError,
        ) as error:
            raise ValueError(
                f"{field_name} must be numeric"
            ) from error

        if not math.isfinite(confidence):
            raise ValueError(
                f"{field_name} must be finite"
            )

        return confidence

    prompt = f"""
너는 산업계측제어기술사 답안 채점용 Logic Check verifier다.

중요 원칙:
- 정규표현식 매칭이 아니라 답안의 문맥과 주장을 해석한다.
- 아래 Fatal rules는 이미 fatal로 정의된 규칙이다.
- 답안이 Fatal rule의 wrong claim을 실제로 주장하면 severity는 반드시 "fatal"이다.
- "major"는 답안이 의심스럽지만 wrong claim을 직접 주장했다고 보기 어려운 경우에만 사용한다.
- 단순 누락, 짧은 답안, 설명 부족은 fatal이 아니다.
- 정답을 대비 설명하거나 오류를 부정하는 문장은 fatal이 아니다.
- 애매하면 fatal로 판정하지 말고 major 또는 none으로 둔다.
- 특히 topic_id가 second_order_system_resonance_frequency_response일 때:
  * "공진주파수는 ωr=ωn√(1-ζ²)이다"라고 설명하면 fatal이다.
  * "ωr와 ωd가 같다", "감쇠진동수와 공진주파수가 같다"라고 설명하면 fatal이다.
  * "ζ=1에서 공진 peak가 발생한다" 또는 "ζ=1이 공진 조건이다"라고 설명하면 fatal이다.
  * "ζ=1/√2 또는 0.707이 임계감쇠/중근 조건이다"라고 설명하면 fatal이다.
  * "0<ζ<1이면 공진 peak가 존재한다"처럼 overshoot 조건을 resonance 조건으로 동일시하면 fatal이다.
- 출력은 JSON object 하나만 반환한다.

Topic:
- topic_id: {topic_id}
- topic_name: {topic_name}

Fatal rules:
{json.dumps(rules, ensure_ascii=False, indent=2)}

False-positive caution:
- ζ=1을 시간응답의 임계감쇠로만 설명하면 정상이다.
- ζ=1을 공진 조건 또는 공진 peak 발생 조건으로 설명할 때만 fatal이다.
- ωd=ωn√(1-ζ²)를 시간응답 감쇠진동수로 설명하면 정상이다.
- ωd를 공진주파수 ωr와 같다고 하거나, ωr=ωn√(1-ζ²)로 설명하면 fatal이다.
- ωr≈ωn은 감쇠비가 매우 작은 경우의 근사 설명이면 정상이다.
- ζ=1/√2 또는 0.707을 공진 peak가 사라지는 경계로 설명하면 정상이다.
- ζ=1/√2 또는 0.707을 임계감쇠/중근 조건으로 설명하면 fatal이다.
- overshoot와 resonance가 관련 있다고 말하는 것은 정상이다.
- overshoot 조건 0<ζ<1을 resonance peak 조건으로 동일시하면 fatal이다.

Answer:
<<<ANSWER>>>
{text}
<<<END_ANSWER>>>

Return JSON only:
{{
  "verdict": "fatal | major | pass",
  "confidence": 0.0,
  "findings": [
    {{
      "rule_id": "fatal rule id",
      "severity": "fatal | major",
      "evidence": "답안에서 실제로 문제 되는 주장 요약 또는 짧은 인용",
      "message": "왜 이 rule에 해당하는지",
      "correct_rule": "정정 기준"
    }}
  ],
  "reason": "brief reason"
}}
""".strip()

    try:
        from grading.evidence.logic_llm_verifier import _call_ollama_json

        verdict = _call_ollama_json(prompt)
    except Exception as error:
        return _diagnostic_finding(
            "verifier_call_failed",
            error,
        )

    if not isinstance(verdict, dict):
        return _diagnostic_finding(
            "response_must_be_object",
            TypeError(
                "logic LLM response must be "
                f"dict, got "
                f"{type(verdict).__name__}"
            ),
        )

    if "findings" not in verdict:
        return _diagnostic_finding(
            "findings_field_missing",
            KeyError("findings"),
        )

    raw_findings = verdict.get("findings")

    if not isinstance(raw_findings, list):
        return _diagnostic_finding(
            "findings_must_be_list",
            TypeError(
                "findings must be list, got "
                f"{type(raw_findings).__name__}"
            ),
        )

    if not all(
        isinstance(item, dict)
        for item in raw_findings
    ):
        return _diagnostic_finding(
            "finding_item_must_be_object",
            TypeError(
                "every findings item must be dict"
            ),
        )

    try:
        global_confidence = _finite_confidence(
            verdict.get("confidence"),
            "confidence",
        )
    except ValueError as error:
        return _diagnostic_finding(
            "invalid_global_confidence",
            error,
        )

    fatal_threshold = 0.75
    findings: list[dict[str, Any]] = []

    for item in raw_findings:

        rid = str(item.get("rule_id") or item.get("id") or "").strip()
        if rid not in rule_map:
            continue

        severity = str(item.get("severity") or "").strip().lower()
        if severity not in {"fatal", "major"}:
            continue

        if "confidence" in item:
            try:
                item_confidence = (
                    _finite_confidence(
                        item.get("confidence"),
                        (
                            "findings."
                            f"{rid}.confidence"
                        ),
                    )
                )
            except ValueError as error:
                return _diagnostic_finding(
                    "invalid_item_confidence",
                    error,
                )
        else:
            item_confidence = (
                global_confidence
            )

        confidence = max(
            global_confidence,
            item_confidence,
        )

        # Never apply fatal cap on low-confidence semantic interpretation.
        if severity == "fatal" and confidence < fatal_threshold:
            severity = "major"

        # If the LLM selected one of this topic's fatal rules with high
        # confidence, keep the source rule's fatal policy. This is not regex
        # matching; the LLM has already semantically mapped the answer to a
        # fatal rule. Keep it as major only when the LLM explicitly says the
        # answer did not directly assert the misconception or is merely vague.
        elif severity == "major" and confidence >= fatal_threshold:
            combined = " ".join(
                str(x or "")
                for x in [
                    item.get("message"),
                    item.get("evidence"),
                    item.get("reason"),
                ]
            )
            ambiguity_markers = [
                "직접적으로 없",
                "직접 주장은 없",
                "직접 주장하지",
                "오해를 줄 수",
                "오해를 유발",
                "설명 부족",
                "추가 설명",
                "애매",
                "불명확",
                "부족하여",
                "가능성",
            ]
            if not any(marker in combined for marker in ambiguity_markers):
                severity = "fatal"

        source_rule = rule_map[rid]
        message = str(item.get("message") or source_rule.get("message") or "핵심 이론 오류").strip()
        correct_rule = str(item.get("correct_rule") or source_rule.get("correct_rule") or "").strip()
        evidence = str(item.get("evidence") or "").strip()

        if _semantic_evidence_is_corrective_context(
            text,
            evidence,
        ):
            continue

        finding = {
            "id": f"llm_semantic_{rid}",
            "source_rule_id": rid,
            "severity": severity,
            "message": message,
            "correct_rule": correct_rule,
            "affected_layers": source_rule.get("affected_layers", ["C"]),
            "evidence": evidence,
            "engine": "topic_fatal_semantic_llm_v1",
            "confidence": confidence,
        }

        ceiling = source_rule.get("recommended_ceiling")
        if severity == "fatal":
            finding["recommended_ceiling"] = float(ceiling) if isinstance(ceiling, (int, float)) else 10.0

        _copy_optional_fatal_rule_metadata(
            finding,
            source_rule,
        )
        findings.append(finding)

    # Keep this step focused; avoid flooding the user with many LLM findings.
    fatal_findings = [f for f in findings if f.get("severity") == "fatal"]
    major_findings = [f for f in findings if f.get("severity") == "major"]

    if fatal_findings:
        return fatal_findings[:3] + major_findings[:2]

    return major_findings[:3]


def _topic_fatal_batch_finding_schema(
    eligible_checks: list[dict[str, Any]],
) -> dict[str, Any]:
    rule_ids = [
        str(
            check.get("id")
            or check.get("rule_id")
            or ""
        ).strip()
        for check in eligible_checks
    ]
    rule_ids = [
        rule_id
        for rule_id in rule_ids
        if rule_id
    ]

    return {
        "type": "object",
        "properties": {
            "findings": {
                "type": "array",
                "maxItems": len(rule_ids),
                "items": {
                    "type": "object",
                    "properties": {
                        "rule_id": {
                            "type": "string",
                            "enum": rule_ids,
                        },
                        "severity": {
                            "type": "string",
                            "enum": [
                                "major",
                                "fatal",
                            ],
                        },
                        "evidence": {
                            "type": "string",
                        },
                        "confidence": {
                            "type": "number",
                            "minimum": 0.0,
                            "maximum": 1.0,
                        },
                    },
                    "required": [
                        "rule_id",
                        "severity",
                        "evidence",
                        "confidence",
                    ],
                    "additionalProperties": False,
                },
            },
        },
        "required": [
            "findings",
        ],
        "additionalProperties": False,
    }


def _topic_fatal_batch_prompt(
    text: str,
    eligible_checks: list[dict[str, Any]],
) -> str:
    rules = []

    for check in eligible_checks:
        rule_id = str(
            check.get("id")
            or check.get("rule_id")
            or ""
        ).strip()

        if not rule_id:
            continue

        rules.append(
            {
                "rule_id": rule_id,
                "error_condition": str(
                    check.get("message")
                    or check.get("condition")
                    or ""
                ).strip(),
                "correct_rule": str(
                    check.get("correct_rule")
                    or ""
                ).strip(),
            }
        )

    return (
        "다음 답안이 아래 기존 fatal rule들을 직접 "
        "위반하는지 한 번에 판정하라.\n"
        "새로운 rule id 또는 새로운 기술 기준을 만들지 않는다.\n"
        "각 rule은 서로 독립적으로 판정한다.\n"
        "답안에 오개념이 직접 주장된 rule만 findings에 기록한다.\n"
        "한 rule_id당 findings 항목은 최대 하나이다.\n"
        "누락, 애매함, 설명 부족 또는 추론만으로는 "
        "findings를 만들지 않는다.\n"
        "evidence는 답안에서 공백을 포함해 직접 복사한 "
        "짧은 원문이어야 한다.\n"
        "답안이 잘못된 표현을 부정하거나 정정하는 문맥이면 "
        "findings를 만들지 않는다.\n"
        "반드시 제공된 JSON schema만 반환한다.\n\n"
        "기존 fatal rules:\n"
        + json.dumps(
            rules,
            ensure_ascii=False,
            indent=2,
        )
        + "\n\n답안:\n"
        + str(text)
    )



# STAGE25G3C_COMPACT_ONE_CALL_SECONDARY_V1
def _stage25g3c_compact_batch_config(
    local_values: dict[str, Any],
) -> dict[str, Any] | None:
    for value in local_values.values():
        if not isinstance(value, dict):
            continue

        direct = value.get("compact_batch_verification")
        if isinstance(direct, dict):
            return direct

        nested = value.get("llm_profile")
        if isinstance(nested, dict):
            direct = nested.get("compact_batch_verification")
            if isinstance(direct, dict):
                return direct

    return None


def _stage25g3c_extract_compact_evidence(
    text: str,
    selectors: list[dict[str, Any]],
) -> str:
    normalized_text = str(text or "")
    chunks: list[str] = []

    for selector in selectors:
        if not isinstance(selector, dict):
            continue

        pattern = str(selector.get("pattern") or "").strip()
        if not pattern:
            continue

        window = max(
            0,
            min(int(selector.get("window") or 300), 1200),
        )
        max_matches = max(
            1,
            min(int(selector.get("max_matches") or 1), 4),
        )

        try:
            matches = list(
                re.finditer(
                    pattern,
                    normalized_text,
                    flags=re.IGNORECASE | re.DOTALL,
                )
            )
        except re.error:
            matches = list(
                re.finditer(
                    re.escape(pattern),
                    normalized_text,
                    flags=re.IGNORECASE,
                )
            )

        for match in matches[:max_matches]:
            start = max(0, match.start() - window)
            end = min(
                len(normalized_text),
                match.end() + window,
            )
            chunk = re.sub(
                r"\s+",
                " ",
                normalized_text[start:end],
            ).strip()
            if chunk and chunk not in chunks:
                chunks.append(chunk)

    return "\n\n".join(chunks)[:5000]


def _stage25g3c_compact_rule_record(
    raw: Any,
) -> dict[str, Any] | None:
    if isinstance(raw, dict):
        rule_id = str(
            raw.get("id")
            or raw.get("rule_id")
            or raw.get("check_id")
            or ""
        ).strip()
        if not rule_id:
            return None

        return {
            "id": rule_id,
            "wrong_claim": str(
                raw.get("wrong_claim")
                or raw.get("claim")
                or raw.get("description")
                or ""
            ).strip(),
            "correct_rule": str(
                raw.get("correct_rule")
                or raw.get("correction")
                or raw.get("message")
                or ""
            ).strip(),
            "severity": str(
                raw.get("severity") or "fatal"
            ).strip().lower(),
            "affected_layers": list(
                raw.get("affected_layers") or ["C"]
            ),
            "recommended_ceiling": raw.get(
                "recommended_ceiling"
            ),
        }

    if not isinstance(raw, str):
        return None

    text = re.sub(r"\s+", " ", raw).strip()
    match = re.match(
        r"^\[([^\]]+)\]\s*(.*)$",
        text,
    )
    if not match:
        return None

    rule_id = match.group(1).strip()
    body = match.group(2).strip()
    wrong_claim = body
    correct_rule = ""

    if "정답은" in body:
        left, right = body.split("정답은", 1)
        wrong_claim = left.strip()
        correct_rule = "정답은 " + right.strip()
    else:
        sentence_match = re.match(
            r"^(.+?[.!?])\s*(.+)$",
            body,
        )
        if sentence_match:
            wrong_claim = sentence_match.group(1).strip()
            correct_rule = sentence_match.group(2).strip()

    return {
        "id": rule_id,
        "wrong_claim": wrong_claim,
        "correct_rule": correct_rule,
        "severity": "fatal",
        "affected_layers": ["C", "D"],
        "recommended_ceiling": 14.5,
    }


def _stage25g3c_compact_diagnostic(
    reason: str,
    detail: str = "",
) -> dict[str, Any]:
    return {
        "mode": "warn",
        "fatal_error_detected": False,
        "findings": [],
        "diagnostics": [
            {
                "id": "stage25g3c_compact_batch_diagnostic",
                "severity": "warn",
                "reason": reason,
                "message": detail.strip() or reason,
                "affected_layers": [],
            }
        ],
        "compact_batch_verification": {
            "status": "invalid",
            "reason": reason,
            "llm_call_count": 1,
        },
    }


# STAGE25G3D_COMPACT_STRUCTURED_EVIDENCE_ARBITRATION_V1
def _stage25g3d_extract_structured_relation(
    text: str,
    spec: Any,
) -> str:
    if not isinstance(spec, dict):
        return ""

    pattern = str(
        spec.get("combined_pattern") or ""
    ).strip()
    rendered = str(
        spec.get("render") or ""
    ).strip()
    if not pattern or not rendered:
        return ""

    try:
        matched = re.search(
            pattern,
            str(text or ""),
            flags=re.IGNORECASE | re.DOTALL,
        )
    except re.error:
        matched = re.search(
            re.escape(pattern),
            str(text or ""),
            flags=re.IGNORECASE,
        )

    return rendered if matched else ""


def _stage25g3c_compact_batch_secondary_once(
    text: str,
    eligible_checks: list[Any],
    local_values: dict[str, Any],
) -> dict[str, Any] | None:
    from grading.evidence.logic_llm_verifier import (
        _call_ollama_json,
    )

    config = _stage25g3c_compact_batch_config(
        local_values
    )
    if not isinstance(config, dict):
        return None

    if not bool(config.get("enabled", True)):
        return None

    if int(config.get("max_llm_calls") or 1) != 1:
        return _stage25g3c_compact_diagnostic(
            "compact_batch_invalid_max_llm_calls",
            "max_llm_calls must be 1",
        )

    fields = config.get("fields")
    if not isinstance(fields, list) or not fields:
        return _stage25g3c_compact_diagnostic(
            "compact_batch_missing_fields"
        )

    rule_records: dict[str, dict[str, Any]] = {}
    for raw in eligible_checks:
        record = _stage25g3c_compact_rule_record(raw)
        if record is not None:
            rule_records[record["id"]] = record

    field_ids: list[str] = []
    field_evidence: dict[str, str] = {}
    structured_evidence: dict[str, str] = {}

    for field in fields:
        if not isinstance(field, dict):
            return _stage25g3c_compact_diagnostic(
                "compact_batch_invalid_field"
            )

        field_id = str(
            field.get("field_id") or ""
        ).strip()
        if (
            not field_id
            or field_id in field_ids
            or re.fullmatch(
                r"[a-z][a-z0-9_]*",
                field_id,
            )
            is None
        ):
            return _stage25g3c_compact_diagnostic(
                "compact_batch_invalid_field_id",
                field_id,
            )

        selectors = field.get("evidence_selectors")
        if not isinstance(selectors, list):
            selectors = []

        raw_evidence = (
            _stage25g3c_extract_compact_evidence(
                text,
                selectors,
            )
        )
        structured = (
            _stage25g3d_extract_structured_relation(
                text,
                field.get("structured_relation"),
            )
        )

        evidence_parts: list[str] = []
        if structured:
            evidence_parts.extend(
                [
                    "[STRUCTURED_TABLE_RELATION]",
                    structured,
                ]
            )
        if raw_evidence:
            evidence_parts.extend(
                [
                    "[RAW_EVIDENCE]",
                    raw_evidence,
                ]
            )

        field_ids.append(field_id)
        structured_evidence[field_id] = structured
        field_evidence[field_id] = "\n".join(
            evidence_parts
        ).strip()

        if "control_expected" in field:
            continue

        rule_id = str(
            field.get("rule_id") or ""
        ).strip()
        if not rule_id:
            return _stage25g3c_compact_diagnostic(
                "compact_batch_missing_rule_id",
                field_id,
            )
        if rule_id not in rule_records:
            return _stage25g3c_compact_diagnostic(
                "compact_batch_rule_not_found",
                rule_id,
            )

    schema = {
        "type": "object",
        "properties": {
            field_id: {"type": "boolean"}
            for field_id in field_ids
        },
        "required": list(field_ids),
        "additionalProperties": False,
    }

    prompt_lines = [
        str(
            config.get("prompt_intro")
            or (
                "각 field를 전용 evidence만 보고 "
                "독립적으로 판정한다."
            )
        ).strip(),
        "",
        "판정 기준:",
    ]

    for index, field in enumerate(fields, start=1):
        field_id = str(field["field_id"])
        prompt_lines.append(
            f"{index}. field_id={field_id}"
        )

        if "control_expected" not in field:
            rule_id = str(
                field.get("rule_id") or ""
            ).strip()
            record = rule_records[rule_id]
            prompt_lines.extend(
                [
                    f"   rule_id={rule_id}",
                    (
                        "   오류 조건="
                        + str(
                            record.get("wrong_claim")
                            or ""
                        ).strip()
                    ),
                    (
                        "   정답 기준="
                        + str(
                            record.get("correct_rule")
                            or ""
                        ).strip()
                    ),
                ]
            )

        prompt_lines.append(
            "   field criterion="
            + str(
                field.get("criterion") or ""
            ).strip()
        )

        relation_hint = str(
            field.get("relation_hint") or ""
        ).strip()
        if relation_hint:
            prompt_lines.append(
                f"   판정 보조={relation_hint}"
            )

        exclusion_hint = str(
            field.get("exclusion_hint") or ""
        ).strip()
        if exclusion_hint:
            prompt_lines.append(
                f"   제외 조건={exclusion_hint}"
            )

    notes = config.get("global_notes")
    if isinstance(notes, list) and notes:
        prompt_lines.extend(["", "중요:"])
        for note in notes:
            prompt_lines.append(
                "- " + str(note).strip()
            )

    prompt_lines.extend(
        ["", "Field-specific Evidence:"]
    )
    for field_id in field_ids:
        prompt_lines.extend(
            [
                f"[{field_id}]",
                field_evidence[field_id]
                or "(matching evidence 없음)",
                "",
            ]
        )

    prompt = "\n".join(prompt_lines).strip()

    try:
        response = _call_ollama_json(
            prompt,
            format_schema=schema,
        )
    except Exception as exc:
        return _stage25g3c_compact_diagnostic(
            "compact_batch_llm_call_failed",
            repr(exc),
        )

    if (
        not isinstance(response, dict)
        or set(response) != set(field_ids)
        or any(
            not isinstance(response.get(field_id), bool)
            for field_id in field_ids
        )
    ):
        return _stage25g3c_compact_diagnostic(
            "compact_batch_invalid_boolean_schema",
            json.dumps(
                response,
                ensure_ascii=False,
                default=str,
            )[:1200],
        )

    for field in fields:
        if "control_expected" not in field:
            continue

        field_id = str(field["field_id"])
        expected = field.get("control_expected")
        if not isinstance(expected, bool):
            return _stage25g3c_compact_diagnostic(
                "compact_batch_invalid_control_contract",
                field_id,
            )
        if response[field_id] is not expected:
            return _stage25g3c_compact_diagnostic(
                "compact_batch_control_mismatch",
                field_id,
            )

    effective_response = {
        field_id: response[field_id]
        for field_id in field_ids
    }
    arbitration: list[dict[str, Any]] = []

    for field in fields:
        if "control_expected" in field:
            continue

        field_id = str(field["field_id"])
        raw_value = response[field_id]
        evidence_present = bool(
            field_evidence.get(field_id)
        )
        structured_spec = field.get(
            "structured_relation"
        )
        authoritative_true = (
            isinstance(structured_spec, dict)
            and bool(
                structured_spec.get(
                    "authoritative_true"
                )
            )
            and bool(
                structured_evidence.get(field_id)
            )
        )

        if authoritative_true:
            effective_response[field_id] = True
            if raw_value is not True:
                arbitration.append(
                    {
                        "field_id": field_id,
                        "action": (
                            "structured_relation_"
                            "false_negative_override"
                        ),
                        "raw_value": raw_value,
                        "effective_value": True,
                    }
                )
            continue

        requires_evidence = bool(
            field.get(
                "require_nonempty_evidence_for_true",
                True,
            )
        )
        if (
            raw_value is True
            and requires_evidence
            and not evidence_present
        ):
            effective_response[field_id] = False
            arbitration.append(
                {
                    "field_id": field_id,
                    "action": (
                        "true_without_field_evidence_"
                        "suppressed"
                    ),
                    "raw_value": True,
                    "effective_value": False,
                }
            )

    findings: list[dict[str, Any]] = []

    for field in fields:
        field_id = str(field["field_id"])
        if "control_expected" in field:
            continue
        if effective_response[field_id] is not True:
            continue

        rule_id = str(
            field.get("rule_id") or ""
        ).strip()
        record = rule_records[rule_id]

        wrong_claim = str(
            record.get("wrong_claim") or ""
        ).strip()
        finding = {
            "id": rule_id,
            "severity": str(
                record.get("severity") or "fatal"
            ).strip().lower(),
            "message": (
                "오류 주장 탐지: " + wrong_claim
                if wrong_claim
                else rule_id
            ),
            "correct_rule": str(
                record.get("correct_rule") or ""
            ).strip(),
            "affected_layers": list(
                record.get("affected_layers") or ["C"]
            ),
            "evidence": field_evidence.get(
                field_id,
                "",
            ),
            "source": (
                "stage25g3d_compact_structured_"
                "evidence_arbitration"
            ),
        }

        ceiling = record.get("recommended_ceiling")
        if ceiling is not None:
            finding["recommended_ceiling"] = ceiling

        findings.append(finding)

    fatal_error_detected = any(
        str(finding.get("severity") or "").lower()
        == "fatal"
        for finding in findings
    )

    return {
        "mode": _mode_from_findings(findings),
        "fatal_error_detected": fatal_error_detected,
        "findings": findings,
        "diagnostics": [],
        "compact_batch_verification": {
            "status": "accepted",
            "llm_call_count": 1,
            "raw_field_values": {
                field_id: response[field_id]
                for field_id in field_ids
            },
            "field_values": {
                field_id: effective_response[field_id]
                for field_id in field_ids
            },
            "field_evidence_present": {
                field_id: bool(
                    field_evidence.get(field_id)
                )
                for field_id in field_ids
            },
            "structured_true_fields": [
                field_id
                for field_id in field_ids
                if bool(
                    structured_evidence.get(field_id)
                )
            ],
            "arbitration": arbitration,
            "diagnostic_only": bool(
                config.get("diagnostic_only", True)
            ),
        },
    }


def _evaluate_topic_fatal_checks_with_llm_stage19_contract(
    text: str,
    topic_check: dict[str, Any],
) -> list[dict[str, Any]]:
    from grading.evidence.logic_llm_verifier import (
        _call_ollama_json,
    )

    fatal_checks = topic_check.get(
        "fatal_checks"
    )

    # STAGE34C_V4_PROFILE_FATAL_RULE_RECORD_BRIDGE_V1
    # Internal compact secondary replay attaches the active profile under
    # llm_profile. Profile fatal_conditions are source-owned strings, while
    # the stage19 evaluator accepts only dict rule records. Convert them with
    # the existing compact rule parser before eligible_checks filtering.
    if not isinstance(fatal_checks, list) or not fatal_checks:
        attached_profile = topic_check.get(
            "llm_profile"
        )
        profile_fatal_checks = (
            attached_profile.get(
                "fatal_conditions"
            )
            if isinstance(
                attached_profile,
                dict,
            )
            else None
        )
        if isinstance(
            profile_fatal_checks,
            list,
        ):
            bridged_fatal_checks = []
            for raw_profile_rule in (
                profile_fatal_checks
            ):
                rule_record = (
                    _stage25g3c_compact_rule_record(
                        raw_profile_rule
                    )
                )
                if rule_record is not None:
                    bridged_fatal_checks.append(
                        rule_record
                    )
            fatal_checks = bridged_fatal_checks

    if not isinstance(fatal_checks, list) or not fatal_checks:
        return []

    eligible_checks = [
        row
        for row in fatal_checks
        if isinstance(row, dict)
        and str(
            row.get("id")
            or row.get("rule_id")
            or ""
        ).strip()
    ]

    if not eligible_checks:
        return []

    canonical_axes = _build_canonical_axis_context(topic_check)

    rule_map = {
        str(
            check.get("id")
            or check.get("rule_id")
            or ""
        ).strip(): check
        for check in eligible_checks
    }
    rule_ids = list(rule_map)
    batch_size = len(rule_ids)
    compact_result = (
        _stage25g3c_compact_batch_secondary_once(
            text,
            eligible_checks,
            locals(),
        )
    )
    if compact_result is not None:
        return compact_result

    schema = _stage22_extend_batch_schema(
        _topic_fatal_batch_finding_schema(
            eligible_checks
        ),
        canonical_axes,
    )
    prompt = _stage22_extend_batch_prompt(
        _topic_fatal_batch_prompt(
            text,
            eligible_checks,
        ),
        canonical_axes,
    )

    diagnostics: list[dict[str, str]] = []
    normalized_answer = _normalize_text(
        text
    ).casefold()

    normalized_response: Any = None

    try:
        normalized_response = (
            _normalize_topic_fatal_semantic_response(
                _call_ollama_json(
                    prompt,
                    format_schema=schema,
                )
            )
        )
    except Exception as error:
        diagnostics.extend(
            {
                "rule_id": rule_id,
                "reason": "verifier_call_failed",
                "error": repr(error),
            }
            for rule_id in rule_ids
        )

    if not (
        isinstance(
            normalized_response,
            dict,
        )
        and isinstance(
            normalized_response.get(
                "findings"
            ),
            list,
        )
    ) and not diagnostics:
        repair_prompt = (
            "이전 응답은 필수 findings schema를 "
            "누락했다.\n"
            "새로운 rule id를 만들지 말고 아래 기존 "
            "rule들만 다시 판정하라.\n"
            "각 rule은 서로 독립적으로 판정한다.\n"
            "직접 위반한 답안 원문이 있을 때만 해당 "
            "rule_id의 findings 항목을 반환하고, "
            "아니면 빈 배열을 반환한다.\n"
            "한 rule_id당 항목은 최대 하나이다.\n"
            "evidence는 답안에서 직접 복사한다.\n\n"
            "허용 rule ids:\n"
            + json.dumps(
                rule_ids,
                ensure_ascii=False,
            )
            + "\n\n"
            + prompt
        )

        try:
            normalized_response = (
                _normalize_topic_fatal_semantic_response(
                    _call_ollama_json(
                        repair_prompt,
                        format_schema=schema,
                    )
                )
            )
        except Exception as error:
            diagnostics.extend(
                {
                    "rule_id": rule_id,
                    "reason": (
                        "schema_repair_call_failed"
                    ),
                    "error": repr(error),
                }
                for rule_id in rule_ids
            )

    if not (
        isinstance(
            normalized_response,
            dict,
        )
        and isinstance(
            normalized_response.get(
                "findings"
            ),
            list,
        )
    ) and not diagnostics:
        diagnostics.extend(
            {
                "rule_id": rule_id,
                "reason": "findings_field_missing",
                "error": (
                    "batch response did not "
                    "contain findings"
                ),
            }
            for rule_id in rule_ids
        )

    findings: list[dict[str, Any]] = []
    seen_rule_ids: set[str] = set()

    raw_findings = (
        normalized_response.get("findings")
        if isinstance(
            normalized_response,
            dict,
        )
        else []
    )

    if not isinstance(raw_findings, list):
        raw_findings = []

    for raw_finding in raw_findings:
        if not isinstance(
            raw_finding,
            dict,
        ):
            continue

        returned_rule_id = str(
            raw_finding.get("rule_id")
            or raw_finding.get(
                "source_rule_id"
            )
            or ""
        ).strip()

        if (
            returned_rule_id not in rule_map
            or returned_rule_id in seen_rule_ids
        ):
            diagnostics.append(
                {
                    "rule_id": returned_rule_id,
                    "reason": (
                        "unexpected_or_duplicate_rule_id"
                    ),
                    "error": returned_rule_id,
                }
            )
            continue

        seen_rule_ids.add(returned_rule_id)
        check = rule_map[returned_rule_id]

        severity = str(
            raw_finding.get("severity")
            or ""
        ).strip().lower()

        if severity not in {
            "major",
            "fatal",
        }:
            continue

        confidence_raw = raw_finding.get(
            "confidence"
        )

        try:
            confidence = float(
                confidence_raw
            )
        except (
            TypeError,
            ValueError,
        ):
            confidence = 0.0

        if confidence < 0.80:
            diagnostics.append(
                {
                    "rule_id": returned_rule_id,
                    "reason": (
                        "confidence_below_threshold"
                    ),
                    "error": str(
                        confidence_raw
                    ),
                }
            )
            continue

        evidence = str(
            raw_finding.get("evidence")
            or ""
        ).strip()
        normalized_evidence = _normalize_text(
            evidence
        ).casefold()

        if (
            not normalized_evidence
            or normalized_evidence
            not in normalized_answer
        ):
            diagnostics.append(
                {
                    "rule_id": returned_rule_id,
                    "reason": (
                        "evidence_not_in_answer"
                    ),
                    "error": evidence[:240],
                }
            )
            continue

        if _semantic_evidence_is_corrective_context(
            text,
            evidence,
        ):
            diagnostics.append(
                {
                    "rule_id": returned_rule_id,
                    "reason": (
                        "corrective_context_excluded"
                    ),
                    "error": evidence[:240],
                }
            )
            continue

        compatibility_single_rule = (
            batch_size == 1
        )
        finding = {
            "id": (
                "llm_semantic_"
                + returned_rule_id
            ),
            "source_rule_id": (
                returned_rule_id
            ),
            "severity": severity,
            "message": str(
                check.get("message")
                or check.get("condition")
                or "핵심 이론 오류"
            ).strip(),
            "correct_rule": str(
                check.get("correct_rule")
                or ""
            ).strip(),
            "affected_layers": (
                check.get(
                    "affected_layers"
                )
                or ["C"]
            ),
            "evidence": evidence,
            "engine": (
                "topic_fatal_semantic_"
                "llm_per_rule_v1"
                if compatibility_single_rule
                else
                "topic_fatal_semantic_"
                "llm_batch_v1"
            ),
            "confidence": confidence,
            "semantic_rule_evaluation": {
                "mode": (
                    "single_rule"
                    if compatibility_single_rule
                    else "batch"
                ),
                "batch_size": batch_size,
                "schema_kind": (
                    "findings_only"
                ),
                "rule_source": (
                    "existing_topic_fatal_checks"
                ),
                "new_rule_owner_created": False,
                "primary_call_count": 1,
                "max_repair_call_count": 1,
            },
        }

        ceiling = check.get(
            "recommended_ceiling"
        )

        if isinstance(
            ceiling,
            (int, float),
        ) and not isinstance(
            ceiling,
            bool,
        ):
            finding[
                "recommended_ceiling"
            ] = float(ceiling)

        _copy_optional_fatal_rule_metadata(
            finding,
            check,
        )
        findings.append(finding)

    axis_evaluation = _normalize_canonical_axis_alignment_response(
        normalized_response,
        canonical_axes=canonical_axes,
        answer_text=text,
    )
    topic_check["_stage22_axis_alignment_evaluation"] = axis_evaluation
    existing_signatures = {
        str(finding.get("claim_signature") or "").strip()
        for finding in findings
        if isinstance(finding, dict)
    }
    for axis_finding in _canonical_axis_alignment_to_findings(
        axis_evaluation
    ):
        signature = str(
            axis_finding.get("claim_signature") or ""
        ).strip()
        if signature and signature in existing_signatures:
            continue
        findings.append(axis_finding)
        if signature:
            existing_signatures.add(signature)

    diagnostics = [
        diagnostic
        for diagnostic in diagnostics
        if str(
            diagnostic.get("reason") or ""
        ) != "corrective_context_excluded"
    ]

    if diagnostics:
        diagnostic_reasons = {
            row.get("reason")
            for row in diagnostics
            if isinstance(row, dict)
        }
        diagnostic_reason = (
            "findings_field_missing"
            if diagnostic_reasons
            == {"findings_field_missing"}
            else (
                "per_rule_evaluation_partial"
                if batch_size == 1
                else "batch_evaluation_partial"
            )
        )

        findings.append(
            {
                "id": (
                    "topic_fatal_semantic_"
                    "llm_error"
                ),
                "severity": "minor",
                "message": (
                    "일부 기존 fatal rule의 "
                    "batch semantic 검증이 "
                    "fail-open 처리되었습니다."
                ),
                "correct_rule": (
                    "semantic verifier 실패 또는 "
                    "불충분한 evidence에는 fatal "
                    "판정을 적용하지 않습니다."
                ),
                "affected_layers": ["C"],
                "engine": (
                    "topic_fatal_semantic_"
                    "llm_batch_v1"
                    if batch_size > 1
                    else
                    "topic_fatal_semantic_"
                    "llm_per_rule_v1"
                ),
                "diagnostic": {
                    "ok": False,
                    "reason": diagnostic_reason,
                    "rule_failure_count": len(
                        diagnostics
                    ),
                    "details": diagnostics,
                    "batch_size": batch_size,
                    "primary_call_count": 1,
                    "max_repair_call_count": 1,
                },
            }
        )

    return findings


def _evaluate_topic_fatal_checks_with_llm(
    text: str,
    topic_check: dict[str, Any],
) -> list[dict[str, Any]]:
    try:
        import grading.evidence.logic_llm_verifier as verifier_module
    except Exception:
        return _evaluate_topic_fatal_checks_with_llm_legacy_contract(
            text,
            topic_check,
        )

    stage19_capable = (
        callable(
            getattr(
                verifier_module,
                "verify_logic_with_llm",
                None,
            )
        )
        and callable(
            getattr(
                verifier_module,
                "_call_ollama_json",
                None,
            )
        )
    )

    if stage19_capable:
        return _evaluate_topic_fatal_checks_with_llm_stage19_contract(
            text,
            topic_check,
        )

    return _evaluate_topic_fatal_checks_with_llm_legacy_contract(
        text,
        topic_check,
    )














def attach_logic_check_to_grade(
    grade: dict[str, Any],
    answer_text: str,
) -> dict[str, Any]:
    # phase3b can run before final difficulty_strategy is attached.
    # Bridge the best known upstream topic into difficulty_strategy.
    if isinstance(grade, dict):
        difficulty_strategy = grade.get(
            "difficulty_strategy"
        )

        if not isinstance(
            difficulty_strategy,
            dict,
        ):
            difficulty_strategy = {}
        else:
            difficulty_strategy = dict(
                difficulty_strategy
            )

        topic_id = (
            difficulty_strategy.get(
                "topic_id"
            )
            or grade.get("topic_id")
            or grade.get(
                "inferred_topic_id"
            )
            or grade.get(
                "logic_check_topic_id"
            )
            or grade.get(
                "rubric_topic_id"
            )
        )

        if not topic_id:
            question_analysis = grade.get(
                "question_analysis"
            )

            if isinstance(
                question_analysis,
                dict,
            ):
                topic_id = (
                    question_analysis.get(
                        "topic_id"
                    )
                    or question_analysis.get(
                        "inferred_topic_id"
                    )
                    or question_analysis.get(
                        "logic_check_topic_id"
                    )
                )

        if not topic_id:
            metadata = grade.get(
                "metadata"
            )

            if isinstance(metadata, dict):
                topic_id = (
                    metadata.get(
                        "topic_id"
                    )
                    or metadata.get(
                        "inferred_topic_id"
                    )
                    or metadata.get(
                        "logic_check_topic_id"
                    )
                )

        if (
            topic_id
            and not difficulty_strategy.get(
                "topic_id"
            )
        ):
            difficulty_strategy[
                "topic_id"
            ] = str(topic_id)
            grade[
                "difficulty_strategy"
            ] = difficulty_strategy

    logic_eval = evaluate_logic_checks(
        answer_text=answer_text,
        grade=grade,
    )

    if not logic_eval.get("applicable"):
        return grade

    grade["logic_check_evaluation"] = (
        logic_eval
    )

    weaknesses = grade.get("weaknesses")

    if isinstance(weaknesses, list):
        weakness_items = [
            str(item)
            for item in weaknesses
            if str(item).strip()
        ]
    elif (
        isinstance(weaknesses, str)
        and weaknesses.strip()
    ):
        weakness_items = [
            weaknesses.strip()
        ]
    else:
        weakness_items = []

    for finding in logic_eval.get(
        "findings",
        [],
    ):
        if not isinstance(finding, dict):
            continue

        severity = finding.get(
            "severity",
            "warn",
        )
        message = finding.get("message")

        if message:
            _append_unique(
                weakness_items,
                (
                    f"[Logic Check/{severity}] "
                    f"{message}"
                ),
            )

    grade["weaknesses"] = weakness_items

    advice = grade.get("rewrite_advice")

    if isinstance(advice, list):
        advice_items = [
            str(item)
            for item in advice
            if str(item).strip()
        ]
    elif (
        isinstance(advice, str)
        and advice.strip()
    ):
        advice_items = [
            advice.strip()
        ]
    else:
        advice_items = []

    for point in logic_eval.get(
        "next_practice_points",
        [],
    )[:3]:
        _append_unique(
            advice_items,
            f"[Logic Check] {point}",
        )

    grade["rewrite_advice"] = (
        advice_items
    )

    grade = (
        _logic_apply_fatal_bc_score_policy(
            grade,
            logic_eval,
        )
    )

    flow_eval = logic_eval.get("answer_flow_evaluation")
    score_policy = logic_eval.get("score_policy")
    profile_policy = logic_eval.get("score_policy")
    if (
        isinstance(flow_eval, dict)
        and flow_eval.get("status") == "incomplete"
        and flow_eval.get("score_effect") == "pass_gate"
        and not (
            isinstance(score_policy, dict)
            and (
                (isinstance(profile_policy, dict) and profile_policy.get("diagnostic_only") is True)
                or score_policy.get("diagnostic_only") is True
            )
        )
    ):
        grade["question_flow_blocked"] = True
        grade["question_flow_block_reason"] = "필수 답안 전개 단계의 실질 설명 누락"
        grade["passing_score_allowed"] = False
        grade["official_pass_met"] = False
        grade["practical_target_met"] = False
        grade["high_score_met"] = False

    return grade
