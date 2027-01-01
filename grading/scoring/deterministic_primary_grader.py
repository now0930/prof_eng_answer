"""Provider-free production grade builder for deterministic-primary mode."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any, Callable

from grading.scoring.deterministic_requirement_evaluator import (
    evaluate_deterministic_requirements, load_machine_contracts,
)
from grading.scoring.deterministic_score_engine import (
    calculate_deterministic_score, has_self_declared_gap,
)
from grading.scoring.emc_no_gain_guard import (
    cap_score_to_counterfactual, strip_detected_emc_error_units,
)
from grading.routing.deterministic_topic_router import route_question_topics
from grading.evidence.asr_term_normalizer import extract_asr_normalization_candidates
from grading.evidence.rbd_importance_redundancy_anchor_policy import (
    RBD_IMPORTANCE_REDUNDANCY_TOPIC_ID,
    detect_rbd_technical_precision_findings,
    evaluate_rir_08_question_alignment,
    evaluate_rir_09_analysis_to_action_linkage,
)
from grading.evidence.engineering_invariant_evaluator import evaluate_engineering_invariants
from grading.evidence.fact_anchor_evidence_adapter import (
    augment_requirement_evaluation,
    evaluate_fact_anchor_requirements,
    requirement_scope_by_topic,
)
from grading.evidence.canonical_claim_extractor import extract_canonical_claim_evidence
from grading.evidence.quantity_dimension_evaluator import evaluate_quantity_dimension_consistency
from grading.evidence.cross_topic_question_contract import evaluate_cross_topic_question


VERSION = "deterministic_primary_grader_v1"
MARKER = "DETERMINISTIC_GRADING_PRIMARY_V1"


class DeterministicPrimaryError(RuntimeError):
    def __init__(
        self,
        message: str,
        *,
        failure_stage: str | None = None,
        failure_context: dict[str, Any] | None = None,
    ):
        super().__init__(message)
        self.failure_stage = failure_stage
        self.failure_context = failure_context


_OUTLINE_HEADING = re.compile(
    r"^\s*(?:#{1,6}\s*|(?:\d+|[가-힣])\s*[.)]\s*)"
    r"[^\n=<>:;.!?]{1,100}(?:과정|개요|목차|정의|비교|방안|방법|원리|특성)\s*$"
)


def _pure_outline_heading(value: str) -> bool:
    """A bare section title is not an attempted engineering relation."""
    return bool(_OUTLINE_HEADING.fullmatch(value.strip()))


# These SIL demands share their subjects with unrelated, valid lifecycle statements.
# A single endpoint mention is not an attempted assertion of the required
# relationship; both endpoints must appear before a MISSING score is held.
# This guard affects provisional status only, never factual credit or scoring.
_RELATION_ENDPOINT_GUARDED_UNRESOLVED = frozenset({
    ("sil_target_determination_risk_reduction_and_lifecycle", "operations_moc_revalidation"),
    ("sil_target_determination_risk_reduction_and_lifecycle", "cyber_ai_safety_boundary"),
})


def _unresolved_requirement_ids(
    spans: list[dict[str, Any]], requirement_rows: list[dict[str, Any]],
    topic_ids: list[str],
) -> list[str]:
    """Only flag unresolved text tied to a still-missing machine-contract demand."""
    # A score group is a single engineering demand even when several Topic
    # contracts contribute rows. An independently detected WRONG row already
    # fixes that group's outcome; an unparsed mention of another row in the
    # same group cannot make the group provisional or reverse the error.
    wrong_groups = {
        str(row["score_group_id"])
        for row in requirement_rows
        if row.get("status") == "WRONG" and row.get("score_group_id")
    }
    missing = {
        (str(row.get("owner_topic_id")), str(row.get("requirement_id")))
        for row in requirement_rows
        if row.get("status") == "MISSING"
        and not (row.get("score_group_id") and str(row["score_group_id"]) in wrong_groups)
    }
    if not spans or not missing:
        return []
    # An explicit admission that a required explanation was omitted is
    # determinate MISSING evidence, not an unresolved attempt to assert the
    # relation. Exclude only those spans; genuinely ambiguous spans remain
    # subject to the fail-closed provisional review.
    # Match unresolved spans individually to missing contract demands.
    # An explicit omitted explanation can safely finalize MISSING only when
    # that entire span concerns ONE missing requirement; mixed explanations
    # must stay provisional rather than silently hiding ambiguous evidence.
    related_concepts: dict[tuple[str, str], set[str]] = {}
    relation_endpoints: dict[tuple[str, str], set[tuple[str, str]]] = {}
    for contract in load_machine_contracts(topic_ids):
        owner = str(contract["owner_topic_id"])
        facts = {row["fact_id"]: row for row in contract["facts"]}
        for rule in contract["requirement_rules"]:
            requirement_id = str(rule["requirement_id"])
            key = (owner, requirement_id)
            if key not in missing:
                continue
            endpoints = {
                (str(facts[fact_id]["subject"]), str(facts[fact_id]["object"]))
                for fact_id in rule["required_fact_ids"]
            }
            relation_endpoints[key] = endpoints
            related_concepts[key] = {concept for pair in endpoints for concept in pair}
    affected: set[str] = set()
    for span in spans:
        if _pure_outline_heading(str(span.get("source_text") or "")):
            continue
        concepts = {
            str(value) for value in span.get("concept_candidates", [])
            if str(value).strip()
        }
        linked = {
            key for key, allowed in related_concepts.items()
            if concepts & allowed
            and (
                key not in _RELATION_ENDPOINT_GUARDED_UNRESOLVED
                or any(subject in concepts and obj in concepts
                       for subject, obj in relation_endpoints[key])
            )
        }
        if not linked:
            continue
        if len(linked) == 1 and has_self_declared_gap(
            str(span.get("source_text") or "")
        ):
            # Do not treat "I omitted X, but Y ..." as a definitive
            # omission of Y just because X and Y share a sentence.
            only_key = next(iter(linked))
            if concepts <= related_concepts[only_key]:
                continue
        affected.update(key[1] for key in linked)
    return sorted(affected)


def _attach_invariant_only_evidence(
    requirement_evaluation: dict[str, Any],
    violations: list[dict[str, Any]],
) -> dict[str, Any]:
    """Attach exact violation spans/text to deterministic_invariant_only rows."""
    if not violations:
        return requirement_evaluation
    by_code: dict[str, list[dict[str, Any]]] = {}
    for row in violations:
        code = str(row.get("code") or "").strip()
        if code:
            by_code.setdefault(code, []).append(row)
    codes_by_req: dict[tuple[str, str], list[str]] = {}
    for finding in requirement_evaluation.get("findings", []):
        owner = str(finding.get("owner_topic_id") or "").strip()
        code = str(finding.get("invariant_code") or "").strip()
        if not owner or not code:
            continue
        for req_id in finding.get("requirement_refs", []):
            key = (owner, str(req_id).strip())
            bucket = codes_by_req.setdefault(key, [])
            if code not in bucket:
                bucket.append(code)
    rows = []
    changed = False
    for row in requirement_evaluation.get("requirements", []):
        if (
            row.get("evidence_mode") == "deterministic_invariant_only"
            and not row.get("source_span")
        ):
            key = (
                str(row.get("owner_topic_id") or "").strip(),
                str(row.get("requirement_id") or "").strip(),
            )
            matched_violations = [
                v
                for code in codes_by_req.get(key, [])
                for v in by_code.get(code, [])
                if isinstance(v.get("source_span"), dict)
            ]
            if matched_violations:
                spans = [dict(v["source_span"]) for v in matched_violations]
                first_text = str(matched_violations[0].get("source_text") or "").strip()
                row = {
                    **row,
                    "source_span": spans[0],
                    "source_spans": spans,
                    "evidence_text": first_text,
                }
                if "importance" not in row:
                    row["importance"] = "important"
                changed = True
        rows.append(row)
    if not changed:
        return requirement_evaluation
    return {**requirement_evaluation, "requirements": rows}


def _apply_symbolic_formula_candidates(
    requirement_evaluation: dict[str, Any],
    candidates: list[dict[str, Any]],
) -> dict[str, Any]:
    """Attach normalized formula evidence without inferring missing conditions.

    A recognized square-root relation is only PARTIAL until the separate
    conversion-condition evidence is present. A direct linear-DP assertion is
    WRONG for this requirement. The parser cannot award SATISFIED.
    """
    if not candidates:
        return requirement_evaluation
    output = dict(requirement_evaluation)
    rows = [dict(row) for row in requirement_evaluation.get("requirements", [])]
    for candidate in candidates:
        key = (candidate.get("owner_topic_id"), candidate.get("requirement_id"))
        matched_rows = [
            row for row in rows
            if (row.get("owner_topic_id"), row.get("requirement_id")) == key
        ]
        for row in matched_rows:
            original_status = str(row.get("status") or "")
            proposed_status = str(candidate.get("candidate_status") or "")
            if proposed_status == "WRONG":
                row["status"] = "WRONG"
            elif proposed_status == "PARTIAL" and original_status in {"MISSING", "UNKNOWN"}:
                row["status"] = "PARTIAL"
            row["symbolic_formula_candidate"] = {
                **candidate,
                "score_effect": "requirement_evidence_only",
            }
            row["formula_review_note"] = (
                "관계식 표현은 인식했으나 적용 조건을 추론하지 않아 부분 근거로만 반영"
                if proposed_status == "PARTIAL"
                else "차압에 선형 비례하는 명시 관계를 검출"
            )
            row["source_span"] = candidate.get("source_span")
            row["source_spans"] = [candidate.get("source_span")]
            row["evidence_text"] = str(candidate.get("source_text") or "")
            row["evidence_mode"] = "normalized_symbolic_formula_candidate"
    output["requirements"] = rows
    output["summary"] = {
        status: sum(row.get("status") == status for row in rows)
        for status in ("SATISFIED", "PARTIAL", "WRONG", "MISSING", "UNKNOWN")
    }
    return output


def _describe_binding_ceiling(score: dict[str, Any]) -> str | None:
    """Return a concise explanation of the ceiling that reduced raw_score, if any."""
    applied_ceiling = score.get("applied_ceiling")
    raw_score = score.get("raw_score")
    total = score.get("total_score")
    if (
        not isinstance(applied_ceiling, (int, float))
        or isinstance(applied_ceiling, bool)
        or not isinstance(raw_score, (int, float))
        or isinstance(raw_score, bool)
        or not isinstance(total, (int, float))
        or isinstance(total, bool)
    ):
        return None
    cap = float(applied_ceiling)
    if float(raw_score) <= float(total) + 0.01 or abs(float(total) - cap) > 0.01:
        return None

    from grading.scoring.deterministic_score_engine import (
        HIGH_SCORE_EVIDENCE_CEILING_RATIO,
        NO_SATISFIED_NONFATAL_CEILING_RATIO,
        PASS_EVIDENCE_CEILING_RATIO,
    )

    score_evidence = score.get("score_evidence") or {}
    eligibility = (
        score_evidence.get("high_score_eligibility") or {}
        if isinstance(score_evidence, dict)
        else {}
    )
    if isinstance(eligibility, dict) and eligibility.get("eligible") is False:
        vol_cap = eligibility.get("effective_ceiling", eligibility.get("ceiling_when_ineligible"))
        if isinstance(vol_cap, (int, float)) and abs(float(vol_cap) - cap) <= 0.01:
            volume = score_evidence.get("volume") or {}
            ascii_count = eligibility.get("ascii_equivalent_count", volume.get("ascii_equivalent_count"))
            min_ascii = eligibility.get("minimum_ascii_equivalent_count")
            depth_ev = eligibility.get("depth_evidence") or score_evidence.get("depth_evidence") or {}
            missing_items = list(depth_ev.get("missing_items") or []) if isinstance(depth_ev, dict) else []
            details = []
            if isinstance(ascii_count, (int, float)) and isinstance(min_ascii, (int, float)):
                details.append(f"ASCII 환산 {int(ascii_count)}자/{int(min_ascii)}자")
            if missing_items:
                details.append(f"미포함: {'·'.join(missing_items)}")
            suffix = f"({', '.join(details)})" if details else ""
            return f"분량·표현 상한 {cap:g}점{suffix}"

    max_score = float(score.get("max_score") or 25.0)
    if score.get("pass_evidence_eligible") is False and abs(max_score * PASS_EVIDENCE_CEILING_RATIO - cap) <= 0.01:
        return f"합격 증거 기준 상한 {cap:g}점"
    if (
        score.get("high_score_evidence_eligible") is False
        and abs(max_score * HIGH_SCORE_EVIDENCE_CEILING_RATIO - cap) <= 0.01
    ):
        return f"고득점 요구조건 상한 {cap:g}점"
    if (
        score.get("no_satisfied_nonfatal_ceiling_applied") is True
        and abs(max_score * NO_SATISFIED_NONFATAL_CEILING_RATIO - cap) <= 0.01
    ):
        return f"충족 요건 없는 비치명 답안 상한 {cap:g}점"
    auto_cap = score.get("maximum_automatic_score")
    if isinstance(auto_cap, (int, float)) and abs(float(auto_cap) - cap) <= 0.01:
        return f"일반 자동 점수 상한 {cap:g}점"
    return f"상한 {cap:g}점"


def _resolve_d_intent_llm_fn(
    d_intent_llm_fn: "Callable[[str], str] | None",
    *,
    de_mode: str | None = None,
    de_status: str | None = None,
    selected_de_provider: str | None = None,
) -> tuple["Callable[[str], str] | None", str | None, str | None, bool]:
    del de_mode  # D-intent LLM evaluation runs independently of QUALITATIVE_DE_MODE.
    mode_raw = (os.getenv("QUALITATIVE_D_INTENT_MODE") or "").strip().lower()
    auto_raw = (os.getenv("QUALITATIVE_D_INTENT_AUTO") or "").strip().lower()
    off_tokens = {"0", "false", "no", "off", "disabled"}
    on_tokens = {"1", "true", "yes", "on"}

    if mode_raw in off_tokens or auto_raw in off_tokens:
        return None, None, None, False

    if callable(d_intent_llm_fn):
        provider = (os.getenv("QUALITATIVE_D_INTENT_PROVIDER") or selected_de_provider or "").strip() or None
        return d_intent_llm_fn, provider, None, True

    if (os.getenv("VALIDATION_LIVE_API") or "").strip() == "0":
        return None, None, None, False

    # When full D/E qualitative evaluation already applied, avoid a redundant
    # second LLM call unless explicitly requested via QUALITATIVE_D_INTENT_AUTO=1.
    if str(de_status or "").upper() == "APPLIED" and auto_raw not in on_tokens:
        return None, None, None, False

    explicit_provider = (os.getenv("QUALITATIVE_D_INTENT_PROVIDER") or "").strip().lower()
    provider = explicit_provider or ""
    if not provider:
        if os.getenv("GEMINI_API_KEY", "").strip():
            provider = "argon"
        elif os.getenv("CLOVA_API_KEY", "").strip():
            provider = "clova"

    if not provider:
        return None, None, None, False

    try:
        from grading.qualitative.provider_transport import argon_call, clova_call

        if provider == "clova":
            api_key = os.getenv("CLOVA_API_KEY", "").strip()
            if not api_key:
                return None, "clova", None, False
            model_id = (os.getenv("CLOVA_MODEL", "HCX-003").strip() or "HCX-003")
            return clova_call(api_key), "clova", model_id, True

        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        if not api_key:
            return None, "argon", None, False
        model_id = (
            os.getenv("GEMINI_D_INTENT_MODEL")
            or os.getenv("GEMINI_MODEL")
            or "gemini-4-argon"
        ).strip()
        return argon_call(api_key), "argon", model_id, True
    except Exception:
        return None, provider or None, None, False

def grade_deterministically(
    *, question_text: str, answer_text: str,
    llm_evidence_fn: Callable[[str], str] | None = None,
    qualitative_de_mode: str | None = None,
    qualitative_de_llm_fn: Callable[[str], str] | None = None,
    qualitative_de_provider: str | None = None,
    d_intent_llm_fn: 'Callable[[str], str] | None' = None,
    require_d_intent_llm: bool = False,
    _emc_counterfactual_probe: bool = False,
) -> dict[str, Any]:
    de_mode = (qualitative_de_mode if qualitative_de_mode is not None
               else os.getenv("QUALITATIVE_DE_MODE", "off")).strip().casefold()
    if de_mode not in {"off", "argon"}:
        raise DeterministicPrimaryError("unsupported qualitative D/E mode")
    selected_de_provider = str(
        qualitative_de_provider
        or os.getenv("QUALITATIVE_DE_PROVIDER")
        or "gemini"
    ).strip().casefold()
    if selected_de_provider == "auto":
        # Preserve the historical D/E default. The chat's explicit `clova`
        # choice is passed as `clova` and selects the CLOVA transport below.
        selected_de_provider = "gemini"
    if selected_de_provider not in {"gemini", "clova"}:
        raise DeterministicPrimaryError("unsupported qualitative D/E provider")
    route = route_question_topics(question_text)
    if route["status"] != "ROUTED":
        diagnostic = route.get("diagnostic") or {}
        raise DeterministicPrimaryError(
            "deterministic topic routing abstained",
            failure_stage="deterministic_topic_routing",
            failure_context={
                "routing_source": route.get("source"),
                "hold_reason": diagnostic.get("reason") or route.get("source"),
                "primary_topic_id": route.get("primary_topic_id"),
                "candidate_topic_ids": [
                    str(row.get("topic_id") or "")
                    for row in route.get("candidates", [])
                    if isinstance(row, dict) and row.get("topic_id")
                ],
            },
        )
    extraction = extract_canonical_claim_evidence(
        answer_text,
        question_text=question_text,
        topic_ids=route["topic_ids"],
    )
    quantity = evaluate_quantity_dimension_consistency(
        extraction["canonical_evidence"]
    )
    engineering = evaluate_engineering_invariants(answer_text, topic_ids=route["topic_ids"])
    violations = quantity["violations"] + engineering["violations"]
    cross_topic = evaluate_cross_topic_question(
        question_text=question_text,
        answer_text=answer_text,
        topic_ids=route["topic_ids"],
        llm_evidence_fn=llm_evidence_fn,
    )
    fact_anchors = cross_topic or evaluate_fact_anchor_requirements(
        question_text=question_text,
        answer_text=answer_text,
        topic_ids=route["topic_ids"],
        claims=extraction["canonical_evidence"]["claims"],
    )
    requirements = evaluate_deterministic_requirements(
        claims=extraction["canonical_evidence"]["claims"],
        invariant_codes=[row["code"] for row in violations],
        topic_ids=route["topic_ids"],
        extraction_complete=True,
        requirement_scope_by_topic=requirement_scope_by_topic(fact_anchors),
    )
    requirements = augment_requirement_evaluation(
        requirements,
        fact_anchors,
    )
    requirements = _attach_invariant_only_evidence(requirements, violations)
    requirements = _apply_symbolic_formula_candidates(
        requirements, extraction.get("symbolic_formula_candidates", []),
    )
    unresolved_claim_requirement_ids = _unresolved_requirement_ids(
        extraction["unresolved_spans"], requirements["requirements"], route["topic_ids"],
    )
    from grading.evidence.thermocouple_cjc_anchor_policy import (
        detect_ocr_unresolved_requirements,
    )
    ocr_unresolved_map = detect_ocr_unresolved_requirements(
        route["primary_topic_id"],
        answer_text,
        [str(row.get("requirement_id") or "") for row in requirements["requirements"]],
    )
    if ocr_unresolved_map:
        unresolved_claim_requirement_ids = sorted({
            *unresolved_claim_requirement_ids,
            *ocr_unresolved_map.keys(),
        })
    missing_count = int(requirements.get("summary", {}).get("MISSING", 0))
    recall_floor_ids = [
        str(row.get("requirement_id") or "")
        for row in requirements.get("requirements", [])
        if row.get("lexical_recall_floor_applied")
    ]
    low_evidence_recall = bool(
        missing_count >= 4
        and (
            recall_floor_ids
            or extraction.get("unresolved_spans")
        )
    )
    scope_selections = fact_anchors.get("question_contract_selections", [])
    selected_scope_resolved = bool(scope_selections) and all(
        row.get("mode") in {"explicit_question_contract", "derived_question_contract", "cross_topic_question_contract"}
        for row in scope_selections
    )
    scope_exact = selected_scope_resolved and all(
        row.get("mode") in {"explicit_question_contract", "cross_topic_question_contract"}
        for row in scope_selections
    )
    # Question-scope diagnostics are advisory. They cannot change the
    # selected approved Anchors, score, verdict, or existing ceiling policy.
    scope_diagnostics = fact_anchors.get("question_scope_diagnostics", [])
    incomplete_composite_scope = any(
        isinstance(row, dict) and row.get("status") == "INCOMPLETE_COMPOSITE_SCOPE"
        for row in scope_diagnostics
    )
    scope_resolved = selected_scope_resolved and not incomplete_composite_scope
    review_requirement_ids = sorted({
        *unresolved_claim_requirement_ids,
        *(["__question_scope__"] if incomplete_composite_scope else []),
    })
    score = calculate_deterministic_score(requirements, answer_text=answer_text)
    if score["decision"] != "SCORED":
        raise DeterministicPrimaryError("deterministic score engine abstained")
    de_evaluation: dict[str, Any] = {
        "mode": de_mode, "status": "OFF" if de_mode == "off" else "FALLBACK",
        "score_effect": "none",
        "provider": (
            ("clova" if selected_de_provider == "clova" else "argon")
            if de_mode == "argon" else None
        ),
        "model_id": None,
        "provider_calls": 0,
    }
    if de_mode == "argon":
        from grading.qualitative.de_shadow import evaluate_qualitative_de
        from grading.qualitative.provider_transport import argon_call, clova_call

        provider = qualitative_de_llm_fn
        if provider is None and selected_de_provider == "clova":
            api_key = os.getenv("CLOVA_API_KEY", "")
            if api_key:
                provider = clova_call(api_key)
        elif provider is None:
            api_key = os.getenv("GEMINI_API_KEY", "")
            if api_key:
                provider = argon_call(api_key)
        model_id = (
            (os.getenv("CLOVA_MODEL", "HCX-003").strip() or "HCX-003")
            if selected_de_provider == "clova" else "gemini-4-argon"
        )
        owners = {row.get("owner_topic_id") for row in requirements["requirements"]}
        abc_result = {
            "score_breakdown": {key: score["score_breakdown"][key] for key in
                                ("A_structure", "B_requirement_completeness", "C_fact_correctness")},
            "requirements": requirements["requirements"],
        }
        shadow = evaluate_qualitative_de(
            question_text, answer_text, abc_result,
            {"topic_ids": [topic for topic in route["topic_ids"] if topic in owners],
             "verified_facts": []},
            llm_call=provider,
            model_metadata={"provider": de_evaluation["provider"], "model_id": model_id,
                            "prompt_version": "qualitative_de_shadow_v3_examples"},
        )
        de_evaluation.update({
            "provider_calls": shadow["provider_calls"],
            "model_id": model_id,
            "reason_code": shadow.get("reason_code"),
            "input_hash": shadow["input_hash"],
            "request_hash": shadow.get("request_hash"),
            "semantic_truth_verified": shadow["semantic_truth_verified"],
        })
        if shadow["status"] == "SHADOW_VALIDATED":
            proposed = {"D_engineering_judgment": shadow["proposed_d"],
                        "E_linkage": shadow["proposed_e"]}
            from grading.qualitative.evidence_options import build_evidence_options

            options = build_evidence_options(answer_text, requirements["requirements"])
            abc_total = sum(score["score_breakdown"][key] for key in
                            ("A_structure", "B_requirement_completeness", "C_fact_correctness"))
            baseline_de = sum(score["score_breakdown"][key] for key in proposed)
            unsupported_zero = bool(
                proposed["D_engineering_judgment"] == 0
                and proposed["E_linkage"] == 0
                and abc_total >= 12.0
                and baseline_de >= 2.0
                and len(options) >= 5
            )
            if unsupported_zero:
                # A model may emit five syntactically valid zeros when the
                # evidence picker misses a long answer. Preserve the existing
                # deterministic fallback until the qualitative claim is reviewed.
                de_evaluation.update({
                    "status": "FALLBACK", "reason_code": "zero_de_conflicts_with_supported_evidence",
                    "candidate_count": len(options), "proposed_scores": proposed,
                })
            else:
                score = calculate_deterministic_score(
                    requirements, answer_text=answer_text, de_override=proposed,
                )
                de_evaluation.update({
                    "status": "APPLIED", "score_effect": "replace_de",
                    "proposed_scores": proposed,
                    "effective_scores": {key: score["score_breakdown"][key] for key in proposed},
                    "d_depth_cap_applied": bool(score.get("d_depth_cap_applied")),
                    "d_depth_cap_reason": score.get("d_depth_cap_reason"),
                    "criteria": shadow["criteria"],
                    "interview_questions": shadow["interview_questions"],
                })
        else:
            de_evaluation["status"] = "FALLBACK"
    if incomplete_composite_scope:
        # Keep the score for supported selected requirements provisional;
        # some requested facets are not represented in the selected scope.
        score = {
            **score,
            "coverage_complete": False,
            "coverage_incomplete_reason": "question_scope_incomplete",
        }
    # EMC-specific non-increase invariant: an independently detected wrong
    # statement must never increase the deterministic score of the same answer.
    # Compare against a clean counterfactual; do not assign an arbitrary
    # fatal/major penalty or change the globally reviewed ceiling policy.
    emc_no_gain_guard: dict[str, Any] = {"status": "NO_EMC_VIOLATION", "score_effect": "none"}
    if _emc_counterfactual_probe:
        emc_no_gain_guard["status"] = "INTERNAL_BASELINE"
    elif de_mode != "off" or llm_evidence_fn is not None:
        # Do not repeat an LLM call or compare scores from different D/E modes.
        emc_no_gain_guard["status"] = "NOT_EVALUATED_PROVIDER_MODE"
    else:
        clean_answer = strip_detected_emc_error_units(
            answer_text, engineering["violations"],
            active_topic_ids=route["topic_ids"],
        )
        if clean_answer is not None:
            emc_no_gain_guard["status"] = "COUNTERFACTUAL_UNAVAILABLE"
            try:
                clean_grade = grade_deterministically(
                    question_text=question_text,
                    answer_text=clean_answer,
                    qualitative_de_mode="off",
                    _emc_counterfactual_probe=True,
                )
            except DeterministicPrimaryError:
                pass  # A held/ambiguous baseline never permits fabricated credit.
            else:
                clean_total = float(clean_grade["total_score"])
                score_before_guard = float(score["total_score"])
                score, capped = cap_score_to_counterfactual(
                    score, clean_score_total=clean_total,
                    fatal_or_core_error=bool(requirements["fatal_or_core_error"]),
                )
                emc_no_gain_guard = {
                    "status": "CAP_APPLIED" if capped else "CHECKED_NO_CAP",
                    "score_effect": "ceiling" if capped else "none",
                    "score_before_guard": score_before_guard,
                    "counterfactual_total": clean_total,
                    "effective_total": score["total_score"],
                }
    breakdown = [
        {
            "layer_id": key[0],
            "item": key,
            "score": value,
            "max_score": maximum,
            **(
                {"reason": score["d_depth_cap_reason"]}
                if key == "D_engineering_judgment" and score.get("d_depth_cap_applied") and score.get("d_depth_cap_reason")
                else {}
            ),
        }
        for key, value, maximum in (
            ("A_structure", score["score_breakdown"]["A_structure"], 3.0),
            ("B_requirement_completeness", score["score_breakdown"]["B_requirement_completeness"], 6.0),
            ("C_fact_correctness", score["score_breakdown"]["C_fact_correctness"], 8.0),
            ("D_engineering_judgment", score["score_breakdown"]["D_engineering_judgment"], 6.0),
            ("E_linkage", score["score_breakdown"]["E_linkage"], 2.0),
        )
    ]
    findings = [
        {
            **row,
            "severity": "fatal" if row["classification"] == "fatal" else row["classification"],
            "message": f"{row['invariant_code']} 결정론 규칙이 검출되었습니다.",
        }
        for row in requirements.get("findings", [])
    ]
    total = score["total_score"]
    upper_bound = 25.0
    raw_ceiling = score.get("applied_ceiling")
    if raw_ceiling is not None:
        try:
            upper_bound = min(upper_bound, float(raw_ceiling))
        except (TypeError, ValueError, OverflowError):
            pass
    score_range = (
        f"{max(0.0, total - 0.5):.1f}~{min(upper_bound, total + 0.5):.1f}"
    )
    raw_total = float(score.get("raw_score", total))
    ceiling_desc = _describe_binding_ceiling(score)
    if requirements["fatal_or_core_error"]:
        summary = (
            "검증된 핵심 기술 오류가 확인되었습니다. 현장 적용과 답안 구조의 "
            "장점과 별개로 해당 오류를 먼저 교정해야 합니다."
        )
    elif cross_topic and cross_topic["llm_evidence_audit"]["provider_calls"]:
        if cross_topic["llm_evidence_audit"]["accepted_count"]:
            summary = (
                "LLM의 근거 제안은 검토 후보로만 보관하고, 교차 Topic의 결정론적 "
                f"근거만으로 {total}/25.0점을 산정했습니다."
            )
        else:
            summary = (
                "LLM의 근거 제안이 채택되지 않아 교차 Topic의 결정론적 근거만으로 "
                f"{total}/25.0점을 산정했습니다."
            )
    elif de_evaluation["status"] == "APPLIED":
        provider_name = "CLOVA" if de_evaluation.get("provider") == "clova" else "Gemini Argon"
        if ceiling_desc is not None:
            summary = (
                f"결정론적 A/B/C와 {provider_name}의 근거 검증된 D/E를 합산한 "
                f"원점수는 {raw_total:g}/25.0점이나, {ceiling_desc} 적용으로 "
                f"최종 점수를 {total:g}/25.0점으로 산정했습니다."
            )
        else:
            summary = (
                f"결정론적 A/B/C와 {provider_name}의 근거 검증된 D/E를 합산해 "
                f"최종 점수 {total:g}/25.0점을 산정했습니다."
            )
    else:
        if ceiling_desc is not None:
            summary = (
                "외부 LLM 없이 Topic Pack과 공학 ontology의 결정론적 evidence로 산정한 "
                f"A~E 원점수는 {raw_total:g}/25.0점이나, {ceiling_desc} 적용으로 "
                f"최종 점수를 {total:g}/25.0점으로 산정했습니다."
            )
        else:
            summary = (
                "외부 LLM 없이 Topic Pack과 공학 ontology의 결정론적 evidence로 "
                f"최종 점수 {total:g}/25.0점을 산정했습니다."
            )
    if de_evaluation["status"] == "FALLBACK":
        provider_name = "CLOVA" if de_evaluation.get("provider") == "clova" else "Gemini Argon"
        summary += f" {provider_name} D/E 평가가 유효하지 않아 기존 결정론적 D/E를 사용했습니다."
    if unresolved_claim_requirement_ids:
        summary += " 관련 문장의 의미 해석이 미해결되어 점수는 잠정값이며 합격 판정은 보류합니다."
    if incomplete_composite_scope:
        summary += (
            " 문제의 복합 요구 영역 일부를 승인된 Fact Anchor 범위에 연결하지 못했습니다."
            " 표시 점수는 잠정이며, 누락 요구로 확정하지 않고 문항 범위 검토를 보류합니다."
        )
    asr_normalization_audit = extract_asr_normalization_candidates(
        answer_text,
        topic_id=route["primary_topic_id"],
    )
    reported_requirements = []
    for row in requirements["requirements"]:
        requirement_id = str(row.get("requirement_id") or "")
        if requirement_id in ocr_unresolved_map:
            reported_requirements.append({
                **row,
                "status": "UNRESOLVED",
                "deterministic_status_before_review": row.get("status"),
                "review_status": "pending_ocr_verification",
                "ocr_uncertainty_spans": ocr_unresolved_map[requirement_id],
            })
        elif requirement_id in unresolved_claim_requirement_ids:
            reported_requirements.append({
                **row,
                "status": "UNRESOLVED",
                "deterministic_status_before_review": row.get("status"),
                "review_status": "pending_meaning_resolution",
            })
        else:
            reported_requirements.append(row)
    if incomplete_composite_scope:
        reported_requirements.append({
            "owner_topic_id": route["primary_topic_id"],
            "requirement_id": "__question_scope__",
            "status": "UNRESOLVED",
            "evidence_mode": "question_demand_scope_diagnostic",
            "importance": "core",
            "source_span": None,
            "evidence_text": "",
            "review_status": "pending_question_scope_mapping",
        })
    reported_requirement_summary = {
        status: sum(row.get("status") == status for row in reported_requirements)
        for status in ("SATISFIED", "PARTIAL", "WRONG", "MISSING", "UNRESOLVED")
    }
    level_rows = [row for row in reported_requirements if row.get("evidence_level")]
    evidence_level_summary = (
        {
            "score_effect": "none",
            "counts": {
                level: sum(row.get("evidence_level") == level for row in level_rows)
                for level in ("NONE", "MENTION", "EXPLAIN", "APPLY", "JUSTIFY")
            },
        }
        if level_rows
        else None
    )
    rbd_diagnostics: dict[str, Any] = {}
    if route["primary_topic_id"] == RBD_IMPORTANCE_REDUNDANCY_TOPIC_ID:
        rir08_diag = evaluate_rir_08_question_alignment(
            question_text,
            answer_text,
            asr_audit=asr_normalization_audit,
        )
        rir09_diag = evaluate_rir_09_analysis_to_action_linkage(
            answer_text,
            asr_audit=asr_normalization_audit,
        )
        excluded_anchors: list[str] = []
        for sel in scope_selections:
            for item in sel.get("excluded_unrequested_anchors") or []:
                if str(item) not in excluded_anchors:
                    excluded_anchors.append(str(item))
        precision_findings = detect_rbd_technical_precision_findings(
            answer_text,
            asr_audit=asr_normalization_audit,
        )
        rbd_diagnostics = {
            "question_alignment_evaluation": {
                "status": rir08_diag["status"],
                "evidence_level": rir08_diag["evidence_level"],
                "alignment_metrics": rir08_diag["alignment_metrics"],
                "notes": rir08_diag["evidence_recall_notes"],
            },
            "analysis_to_action_linkage_evaluation": {
                "status": rir09_diag["status"],
                "evidence_level": rir09_diag["evidence_level"],
                "linkage_stages": rir09_diag["linkage_stages"],
                "notes": rir09_diag["evidence_recall_notes"],
            },
            "technical_precision_findings": precision_findings,
            **({"excluded_unrequested_anchors": excluded_anchors} if excluded_anchors else {}),
        }
    result = {
        "version": VERSION,
        "marker": MARKER,
        "grading_engine": (
            (
                "deterministic_abc_clova_de"
                if de_evaluation.get("provider") == "clova"
                else "deterministic_abc_argon_de"
            ) if de_evaluation["status"] == "APPLIED"
            else "deterministic_primary"
        ),
        "provider_calls": (
            cross_topic["llm_evidence_audit"]["provider_calls"] if cross_topic else 0
        ) + de_evaluation["provider_calls"],
        "llm_verdict_authority": 0,
        "llm_score_authority": (
            "D_E_ONLY" if de_evaluation["status"] == "APPLIED" else "none"
        ),
        "external_llm_required_for_verdict": False,
        "qualitative_de_evaluation": de_evaluation,
        "topic_id": route["primary_topic_id"],
        "topic_ids": route["topic_ids"],
        "routing_evaluation": route,
        "question_scope_evaluation": {
            "resolved": scope_resolved,
            "exact": scope_exact,
            "selections": scope_selections,
            "diagnostics": scope_diagnostics,
            "incomplete_composite_scope": incomplete_composite_scope,
        },
        "cross_topic_evidence": (
            {"contract_id": cross_topic["contract_id"],
             "llm_evidence_audit": cross_topic["llm_evidence_audit"],
             "llm_evidence_suggestions": cross_topic["llm_evidence_suggestions"]}
            if cross_topic else None
        ),
        "canonical_claim_extraction": {
            "marker": extraction["marker"],
            "claim_count": extraction["canonical_evidence"]["summary"]["claim_count"],
            "unresolved_span_count": len(extraction["unresolved_spans"]),
            "provider_calls": 0,
        },
        "symbolic_formula_evidence": extraction.get("symbolic_formula_candidates", []),
        "requirements": reported_requirements,
        "requirement_summary": reported_requirement_summary,
        "asr_normalization_candidates": asr_normalization_audit,
        **({"evidence_level_summary": evidence_level_summary} if evidence_level_summary is not None else {}),
        **rbd_diagnostics,
        "canonical_promotion": requirements.get("canonical_promotion", {}),
        "keyword_explanation_evaluation": requirements.get(
            "keyword_explanation_evaluation",
            {
                "score_effect": "none",
                "authority": "diagnostic_only",
                "items": [],
                "summary": {
                    "total_anchors": 0,
                    "mention_counts": {"MENTIONED": 0, "IMPLICIT_CONCEPT": 0, "NOT_MENTIONED": 0},
                    "explanation_counts": {"PRINCIPLE": 0, "DEFINITION": 0, "MENTION_ONLY": 0, "REJECTED": 0, "NONE": 0},
                },
            },
        ),
        "evidence_recall_diagnostic": {
            "code": "LOW_EVIDENCE_RECALL" if low_evidence_recall else "OK",
            "warning": low_evidence_recall,
            "missing_requirement_count": missing_count,
            "lexical_recall_floor_requirement_ids": recall_floor_ids,
            "unresolved_span_count": len(extraction["unresolved_spans"]),
            "score_effect": "none",
        },
        "resolution_review": {
            "required": bool(review_requirement_ids),
            "requirement_ids": review_requirement_ids,
            "reason": (
                "question_scope_incomplete" if incomplete_composite_scope
                else "ocr_unreadable_span" if ocr_unresolved_map
                else "evidence_recognition_unresolved" if unresolved_claim_requirement_ids
                else None
            ),
            "score_status": "provisional" if review_requirement_ids else "final",
        },
        # A verified Fatal/core error prevents a passing answer regardless
        # of whether all requirement spans were fully resolved. This flag is
        # consumed by the expert accuracy false-pass check.
        "passing_score_allowed": not bool(
            review_requirement_ids or requirements["fatal_or_core_error"]
        ),
        "logic_check_evaluation": {
            "fatal_error_detected": requirements["fatal_or_core_error"],
            "mode": "fatal" if requirements["fatal_or_core_error"] else "normal",
            "findings": findings,
        },
        "emc_no_gain_guard": emc_no_gain_guard,
        "deterministic_score": score,
        "total_score": total,
        "max_score": 25.0,
        "score_range": score_range,
        "breakdown": breakdown,
        "verdict": (
            score["verdict"] if requirements["fatal_or_core_error"]
            else "REVIEW_REQUIRED" if review_requirement_ids else score["verdict"]
        ),
        "official_pass_met": bool(score["official_pass_met"] and not review_requirement_ids),
        "high_score_met": bool(score["high_score_met"] and not review_requirement_ids),
        "confidence": (
            "low" if review_requirement_ids else
            "medium" if de_evaluation["status"] == "APPLIED"
            else "low" if de_evaluation["status"] == "FALLBACK"
            else
            "low"
            if cross_topic and cross_topic["llm_evidence_audit"]["error_type"]
            else "high"
            if requirements["fatal_or_core_error"] or (
                scope_exact and score["pass_evidence_eligible"]
            )
            else "medium"
        ),
        "summary": summary,
        "overall_comment": summary,
    }
    _d_intent_opt_out = (
        (os.getenv("QUALITATIVE_D_INTENT_MODE") or "").strip().lower()
        in {"0", "false", "no", "off", "disabled"}
        or (os.getenv("QUALITATIVE_D_INTENT_AUTO") or "").strip().lower()
        in {"0", "false", "no", "off", "disabled"}
        or (os.getenv("VALIDATION_LIVE_API") or "").strip() == "0"
    )
    _de_already_applied = (
        isinstance(de_evaluation, dict)
        and str(de_evaluation.get("status") or "").upper() == "APPLIED"
    )
    _enforce_d_intent_key = bool(require_d_intent_llm) and not _d_intent_opt_out and not _de_already_applied
    try:
        from grading.qualitative.d_intent_evaluator import apply_d_intent_to_grade

        _resolved_d_fn, _resolved_d_provider, _resolved_d_model, _d_switch_active = _resolve_d_intent_llm_fn(
            d_intent_llm_fn,
            de_mode=de_mode if "de_mode" in locals() else None,
            de_status=(de_evaluation.get("status") if isinstance(de_evaluation, dict) else None),
            selected_de_provider=(
                selected_de_provider if "selected_de_provider" in locals() else None
            ),
        )
        if _enforce_d_intent_key and (not _d_switch_active or not callable(_resolved_d_fn)):
            raise DeterministicPrimaryError(
                "LLM API 키가 설정되지 않아 의도 기반 채점을 중단했습니다.",
                failure_stage="llm_api_key_error",
                failure_context={
                    "reason": "missing_api_key",
                    "provider": _resolved_d_provider or "argon",
                },
            )
        result = apply_d_intent_to_grade(
            result,
            question_text=question_text,
            answer_text=answer_text,
            llm_call=_resolved_d_fn if _d_switch_active else None,
            provider=(
                _resolved_d_provider
                or (de_evaluation.get("provider") if isinstance(de_evaluation, dict) else None)
            ),
            model_id=(
                _resolved_d_model
                or (de_evaluation.get("model_id") if isinstance(de_evaluation, dict) else None)
            ),
            use_auto_switch=_d_switch_active,
        )
        if _enforce_d_intent_key and (
            (result.get("qualitative_d_intent_evaluation") or {}).get("reason_code")
            == "LLM_API_KEY_ERROR"
        ):
            raise DeterministicPrimaryError(
                "LLM API 키 인증 오류로 의도 기반 채점을 중단했습니다.",
                failure_stage="llm_api_key_error",
                failure_context={
                    "reason": "llm_key_auth_failed",
                    "provider": _resolved_d_provider or "argon",
                },
            )
    except DeterministicPrimaryError:
        raise
    except Exception:
        pass
    return result


def persist_deterministic_grade(session_dir: str | Path, grade: dict[str, Any]) -> str:
    if session_dir is None:
        raise DeterministicPrimaryError("deterministic grade persistence requires session_dir")
    path = Path(session_dir)
    path.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(grade, ensure_ascii=False, indent=2)
    (path / "deterministic_grade.json").write_text(raw, encoding="utf-8")
    (path / "grade_raw.txt").write_text(raw, encoding="utf-8")
    try:
        from grading.quality.operational_checksheet import (
            build_quality_checksheet, save_quality_checksheet,
        )
        save_quality_checksheet(path, build_quality_checksheet(grade))
    except Exception as error:
        # Quality tracking must never change or prevent the authoritative grade.
        # The class name is safe to log; the exception text could contain private data.
        print(f"[quality] checksheet_persistence_failed exception_type={type(error).__name__}")
    return raw
