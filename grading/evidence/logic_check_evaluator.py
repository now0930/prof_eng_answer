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
from grading.evidence.logic_check_llm_semantic import (
    _evaluate_topic_fatal_checks_with_llm,
    _evaluate_topic_fatal_checks_with_llm_legacy_contract,
    _evaluate_topic_fatal_checks_with_llm_stage19_contract,
    _normalize_topic_fatal_semantic_response,
    _repair_topic_fatal_semantic_schema_once,
    _semantic_evidence_is_corrective_context,
    _single_topic_fatal_finding_schema,
    _single_topic_fatal_prompt,
    _stage25g3c_compact_batch_config,
    _stage25g3c_compact_batch_secondary_once,
    _stage25g3c_compact_diagnostic,
    _stage25g3c_compact_rule_record,
    _stage25g3c_extract_compact_evidence,
    _stage25g3d_extract_structured_relation,
    _topic_fatal_batch_finding_schema,
    _topic_fatal_batch_prompt,
    _topic_fatal_semantic_json_schema,
)


NEGATION_HINTS = [
    "아니다",
    "아니며",
    "아니라",
    "아니고",
    "않",
    "틀림",
    "틀렸",
    "틀리다",
    "오류이다",
    "오류다",
    "오류에 해당",
    "오류이며",
    "오류임",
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

SAFE_CORRECTION_HINT_TOPIC_IDS = frozenset({
    "second_order_lag_response_by_damping_ratio",
})


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def normalize_generic_claim_relations(*args: Any, **kwargs: Any) -> Any:
    return _normalize_generic_claim_relations(*args, **kwargs)



def _context(text: str, start: int, end: int, window: int = 40) -> str:
    return text[max(0, start - window): min(len(text), end + window)]


def _outer_context(text: str, start: int, end: int, window: int = 40) -> str:
    left = text[max(0, start - window):start]
    right = text[end:min(len(text), end + window)]
    return f"{left} {right}"


def _is_negated_context(ctx: str) -> bool:
    return any(hint in ctx for hint in NEGATION_HINTS)


def _is_safe_correction_context(ctx: str) -> bool:
    normalized = _normalize_text(ctx)
    lowered = normalized.lower()
    return any(hint.lower() in lowered for hint in SAFE_CORRECTION_HINTS)






def _find_wrong_pattern(
    text: str,
    pattern: str,
    *,
    use_safe_correction_hints: bool = False,
) -> tuple[bool, str]:
    try:
        rx = re.compile(pattern, re.IGNORECASE)
    except re.error:
        rx = re.compile(re.escape(pattern), re.IGNORECASE)

    for m in rx.finditer(text):
        ctx = _context(text, m.start(), m.end())
        outer_ctx = _outer_context(text, m.start(), m.end())
        if _is_negated_context(outer_ctx):
            continue
        if use_safe_correction_hints and _is_safe_correction_context(ctx):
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

        _use_safe_correction_hints = (
            str(topic_check.get("topic_id") or "").strip()
            in SAFE_CORRECTION_HINT_TOPIC_IDS
        )
        for check in topic_check.get("fatal_checks", []):
            for pattern in (check.get("wrong_patterns") or check.get("patterns") or []):
                # Multiline/table rules depend on row boundaries.  Try the
                # immutable answer first; use normalized text only as a
                # compatibility fallback for symbol normalization.
                matched, ctx = _find_wrong_pattern(
                    answer_text,
                    pattern,
                    use_safe_correction_hints=_use_safe_correction_hints,
                )
                if not matched:
                    matched, ctx = _find_wrong_pattern(
                        text,
                        pattern,
                        use_safe_correction_hints=_use_safe_correction_hints,
                    )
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
