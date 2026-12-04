"""
Generic score reconciliation for professional engineer answer grading.

Design principle
----------------
- The LLM judges semantic issues:
  fatal logic error, demand alignment, cap validity, and question type lens.
- Python only performs numeric operations:
  score extraction, sum/average, penalty conversion, final score adjustment,
  and pass/high-score flag recalculation.

This module intentionally avoids topic-specific keyword rules.
It must not contain logic such as "if answer contains FOC" or
"if question contains comparison". Those semantic decisions belong to the LLM.
"""

from __future__ import annotations

import json
from typing import Any, Callable

from grading.scoring.generic_grading_contract import (
    DERequirementClass,
    classify_de_requirement,
    de_penalty_allowed,
    normalize_de_requirement_class,
)

JsonDict = dict[str, Any]


_GENERIC_DE_DEFAULT_DIMENSIONS = (
    "cost",
    "schedule",
    "maintenance",
    "interface",
)

_GENERIC_DE_INPUT_KEYS = (
    "generic_de_policy_input",
    "generic_de_requirements",
    "de_requirements",
    "field_judgement_requirements",
)


def _generic_de_source_present(
    parsed: JsonDict,
) -> bool:
    if any(key in parsed for key in _GENERIC_DE_INPUT_KEYS):
        return True

    for container_key in (
        "question_analysis",
        "question_demand_evidence",
        "question_demand_evidence_for_score",
    ):
        container = parsed.get(container_key)
        if not isinstance(container, dict):
            continue
        if any(
            key in container
            for key in _GENERIC_DE_INPUT_KEYS
        ):
            return True
    return False


def _generic_de_requirement_rows(
    parsed: JsonDict,
) -> list[JsonDict]:
    rows: list[JsonDict] = []

    def collect(value: Any) -> None:
        if isinstance(value, list):
            for item in value:
                if isinstance(item, dict):
                    rows.append(dict(item))
            return

        if not isinstance(value, dict):
            return

        nested = (
            value.get("requirements")
            or value.get("rows")
            or value.get("items")
        )
        if isinstance(nested, list):
            collect(nested)
            return

        if any(
            key in value
            for key in (
                "dimension_id",
                "requirement_id",
                "criterion",
                "explicitly_requested",
                "requirement_class",
            )
        ):
            rows.append(dict(value))

    for key in _GENERIC_DE_INPUT_KEYS:
        if key in parsed:
            collect(parsed.get(key))

    for container_key in (
        "question_analysis",
        "question_demand_evidence",
        "question_demand_evidence_for_score",
    ):
        container = parsed.get(container_key)
        if not isinstance(container, dict):
            continue
        for key in _GENERIC_DE_INPUT_KEYS:
            if key in container:
                collect(container.get(key))

    return rows


def _generic_de_bool(
    row: JsonDict,
    *keys: str,
    default: bool = False,
) -> bool:
    for key in keys:
        if key not in row:
            continue
        value = row.get(key)
        if isinstance(value, bool):
            return value
        normalized = str(value or "").strip().lower()
        if normalized in {
            "true",
            "yes",
            "1",
            "required",
        }:
            return True
        if normalized in {
            "false",
            "no",
            "0",
            "optional",
        }:
            return False
    return default


def _generic_de_penalty_value(
    row: JsonDict,
) -> float:
    for key in (
        "applied_penalty",
        "penalty_points",
        "deduction_points",
        "penalty",
        "deduction",
    ):
        value = row.get(key)
        if isinstance(value, bool):
            continue
        try:
            number = float(value)
        except (
            TypeError,
            ValueError,
            OverflowError,
        ):
            continue
        if number > 0.0:
            return round(number, 2)
    return 0.0


def apply_generic_de_policy(
    parsed: JsonDict,
) -> JsonDict:
    if not isinstance(parsed, dict):
        return parsed

    if parsed.get("marker") == "DETERMINISTIC_GRADING_PRIMARY_V1":
        return parsed

    if not _generic_de_source_present(parsed):
        return parsed

    rows = _generic_de_requirement_rows(parsed)
    if not rows:
        rows = [
            {
                "dimension_id": dimension_id,
                "explicitly_requested": False,
            }
            for dimension_id
            in _GENERIC_DE_DEFAULT_DIMENSIONS
        ]

    normalized_rows: list[JsonDict] = []
    suppressed_penalty_total = 0.0

    for index, raw in enumerate(rows, start=1):
        row = dict(raw)

        dimension_id = str(
            row.get("dimension_id")
            or row.get("requirement_id")
            or row.get("criterion")
            or row.get("id")
            or row.get("name")
            or f"de_requirement_{index:03d}"
        ).strip()

        explicit_class = row.get(
            "requirement_class"
        )
        if explicit_class is not None:
            requirement_class = (
                normalize_de_requirement_class(
                    explicit_class
                )
            )
            explicitly_requested = (
                requirement_class
                is not DERequirementClass.NO_PENALTY
            )
        else:
            explicitly_requested = _generic_de_bool(
                row,
                "explicitly_requested",
                "requested",
                "required_by_question",
                "question_required",
                default=False,
            )
            requirement_class = classify_de_requirement(
                explicitly_requested=explicitly_requested,
                mandatory_when_requested=_generic_de_bool(
                    row,
                    "mandatory_when_requested",
                    "mandatory",
                    default=True,
                ),
                bonus_only=_generic_de_bool(
                    row,
                    "bonus_only",
                    "optional_bonus",
                    default=False,
                ),
            )

        penalty_allowed = de_penalty_allowed(
            requirement_class
        )
        penalty_value = _generic_de_penalty_value(
            row
        )
        penalty_applied = _generic_de_bool(
            row,
            "penalty_applied",
            "deduction_applied",
            "applied",
            default=penalty_value > 0.0,
        )

        penalty_blocked = bool(
            penalty_applied
            and penalty_value > 0.0
            and not penalty_allowed
        )
        if penalty_blocked:
            suppressed_penalty_total += (
                penalty_value
            )

        normalized_rows.append({
            "dimension_id": dimension_id,
            "requirement_class": (
                requirement_class.value
            ),
            "explicitly_requested": (
                explicitly_requested
            ),
            "penalty_allowed": penalty_allowed,
            "bonus_allowed": (
                requirement_class
                is DERequirementClass.OPTIONAL_BONUS
            ),
            "penalty_applied": (
                penalty_applied
                and penalty_allowed
            ),
            "applied_penalty": (
                penalty_value
                if penalty_applied
                and penalty_allowed
                else 0.0
            ),
            "original_penalty": penalty_value,
            "penalty_blocked": penalty_blocked,
            "source": str(
                row.get("source")
                or row.get("evidence_source")
                or "structured_requirement"
            ).strip(),
        })

    counts = {
        item.value: sum(
            row["requirement_class"]
            == item.value
            for row in normalized_rows
        )
        for item in DERequirementClass
    }

    output = dict(parsed)
    output["generic_de_policy_evaluation"] = {
        "version": "generic_de_policy_v1",
        "score_effect": "policy_guard",
        "direct_score_application": False,
        "requirements": normalized_rows,
        "requirement_class_counts": counts,
        "penalty_rule": (
            "Only explicitly requested mandatory "
            "requirements may reduce D/E score."
        ),
        "unrequested_dimension_penalty_allowed": (
            False
        ),
        "optional_bonus_penalty_allowed": False,
        "suppressed_penalty_total": round(
            suppressed_penalty_total,
            2,
        ),
        "suppressed_penalty_count": sum(
            bool(row["penalty_blocked"])
            for row in normalized_rows
        ),
        "default_unrequested_dimensions": list(
            _GENERIC_DE_DEFAULT_DIMENSIONS
        ),
    }
    return output


def _to_float(value: Any, default: float | None = None) -> float | None:
    try:
        if value is None:
            return default
        return float(value)
    except Exception:
        return default


def _sum_score_items(items: Any) -> float | None:
    """Sum numeric score-like fields from a list of scoring items."""
    if not isinstance(items, list):
        return None

    total = 0.0
    count = 0

    for item in items:
        if not isinstance(item, dict):
            continue

        score = _to_float(item.get("score"), None)
        if score is None:
            score = _to_float(item.get("points"), None)

        if score is None:
            continue

        total += score
        count += 1

    if count == 0:
        return None

    return round(total, 2)


def _average_rater_total(parsed: JsonDict) -> float | None:
    """Average total_score from rater_results or raters if present."""
    raters = parsed.get("rater_results") or parsed.get("raters") or []
    if not isinstance(raters, list):
        return None

    values: list[float] = []

    for rater in raters:
        if not isinstance(rater, dict):
            continue

        score = _to_float(rater.get("total_score"), None)
        if score is not None:
            values.append(score)

    if not values:
        return None

    return round(sum(values) / len(values), 2)



# STAGE18B2_CANONICAL_QTYPE_AND_SCORE_SOURCE_V2
def authoritative_abcde_breakdown_score(
    parsed: JsonDict,
) -> float | None:
    if not isinstance(parsed, dict):
        return None

    rows = parsed.get("breakdown")

    if not isinstance(rows, list):
        return None

    layer_maximums = {
        "A": 3.0,
        "B": 6.0,
        "C": 8.0,
        "D": 6.0,
        "E": 2.0,
    }
    scores: dict[str, float] = {}

    for row in rows:
        if not isinstance(row, dict):
            continue

        raw_layer = (
            row.get("layer_id")
            or row.get("layer")
            or row.get("id")
            or row.get("name")
            or row.get("item")
            or ""
        )
        layer_text = str(
            raw_layer
        ).strip().upper()
        layer = (
            layer_text
            if layer_text in layer_maximums
            else layer_text[:1]
        )

        if layer not in layer_maximums:
            continue

        if layer in scores:
            return None

        value = _to_float(
            row.get("score"),
            None,
        )

        if value is None:
            return None

        if (
            value < 0.0
            or value
            > layer_maximums[layer] + 1e-9
        ):
            return None

        scores[layer] = float(value)

    if set(scores) != set(layer_maximums):
        return None

    return round(
        sum(
            scores[layer]
            for layer in (
                "A",
                "B",
                "C",
                "D",
                "E",
            )
        ),
        2,
    )


def best_uncapped_numeric_score(parsed: JsonDict) -> float | None:
    """
    Find the best numeric score candidate before cap/ceiling.

    This function does not judge answer quality.
    It only reads numeric fields already produced by the grading pipeline.
    """
    if not isinstance(parsed, dict):
        return None

    authoritative_score = (
        authoritative_abcde_breakdown_score(
            parsed
        )
    )

    if authoritative_score is not None:
        return authoritative_score

    max_score = _to_float(parsed.get("max_score"), 25.0) or 25.0
    candidates: list[float] = []

    direct_keys = [
        "uncapped_total_score",
        "pre_ceiling_total_score",
        "base_total_score",
        "raw_total_score",
        "weighted_total_score",
        "committee_total_score",
    ]

    for key in direct_keys:
        score = _to_float(parsed.get(key), None)
        if score is not None:
            candidates.append(score)

    cap_eval = parsed.get("difficulty_ceiling_evaluation") or {}
    if isinstance(cap_eval, dict):
        cap_keys = direct_keys + [
            "original_score",
            "score_before_cap",
            "pre_cap_score",
            "uncapped_score",
        ]

        for key in cap_keys:
            score = _to_float(cap_eval.get(key), None)
            if score is not None:
                candidates.append(score)

    breakdown_keys = [
        "breakdown",
        "average_breakdown",
        "layer_breakdown",
        "scoring_breakdown",
        "final_breakdown",
    ]

    for key in breakdown_keys:
        score = _sum_score_items(parsed.get(key))
        if score is not None:
            candidates.append(score)

    rater_avg = _average_rater_total(parsed)
    if rater_avg is not None:
        candidates.append(rater_avg)

    clean = []
    for score in candidates:
        score = _to_float(score, None)
        if score is None:
            continue
        if 0 <= score <= max_score + 0.5:
            clean.append(round(score, 2))

    if not clean:
        return None

    return max(clean)


def _logic_check_has_fatal(parsed: JsonDict) -> bool:
    """Check explicit fatal markers already produced by the logic-check layer."""
    logic_eval = (
        parsed.get("logic_check_evaluation")
        or parsed.get("logic_check_result")
        or parsed.get("logic_check")
        or {}
    )

    if not isinstance(logic_eval, dict):
        return False

    if logic_eval.get("fatal_error_detected"):
        return True

    verdict = str(logic_eval.get("verdict") or "").strip().lower()
    if verdict == "fatal":
        return True

    findings = logic_eval.get("findings") or []
    if not isinstance(findings, list):
        return False

    for item in findings:
        if not isinstance(item, dict):
            continue
        severity = str(item.get("severity") or item.get("verdict") or "").strip().lower()
        if severity == "fatal":
            return True

    return False


def _compact_grade_payload_for_llm(parsed: JsonDict) -> JsonDict:
    """Keep the adjudicator prompt focused and reasonably small."""
    keys = [
        "total_score",
        "max_score",
        "score_range",
        "grade_confidence",
        "confidence",
        "summary",
        "one_line_summary",
        "overall_comment",
        "rater_summary",
        "question_type",
        "question_type_v2",
        "question_type_coverage",
        "question_type_coverage_summary",
        "difficulty_ceiling_evaluation",
        "logic_check_evaluation",
        "logic_check_result",
        "breakdown",
        "rater_results",
        "strengths",
        "weaknesses",
        "rewrite_advice",
        "next_practice_focus",
    ]
    return {key: parsed.get(key) for key in keys if key in parsed}


def _safe_extract_json(text: str) -> JsonDict | None:
    """Extract a JSON object from an LLM response."""
    if not text:
        return None

    text = str(text).strip()

    if text.startswith("```"):
        lines = text.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]
        text = "\n".join(lines).strip()

    start = text.find("{")
    end = text.rfind("}")

    if start < 0 or end <= start:
        return None

    try:
        parsed = json.loads(text[start : end + 1])
    except Exception:
        return None

    if not isinstance(parsed, dict):
        return None

    return parsed


def _default_adjudication(reason: str) -> JsonDict:
    return {
        "fatal_logic_error": False,
        "cap_decision": "keep",
        "demand_alignment": "major_drift",
        "question_type_decision": "keep",
        "suggested_question_type": "UNKNOWN",
        "confidence": "low",
        "reason": reason,
        "schema_valid": False,
    }


def _normalize_adjudication(result: Any) -> JsonDict:
    """
    Normalize and validate the LLM adjudicator output.

    This function does not infer semantic quality from answer keywords.
    It only validates enum fields and accepts a small structural legacy alias:
    "decision" may be treated as "cap_decision" only if the value is exactly
    keep, soften, or remove.
    """
    if not isinstance(result, dict):
        return _default_adjudication("LLM adjudicator returned non-object JSON")

    allowed_cap = {"keep", "soften", "remove"}
    allowed_alignment = {"full", "minor_drift", "major_drift", "off_topic"}
    allowed_type_decision = {"keep", "change"}
    allowed_confidence = {"high", "medium", "low"}
    allowed_question_types = {
        "DEFINE",
        "PRINCIPLE_INTERPRETATION",
        "STRUCTURE",
        "COMPARE_SELECTION",
        "DIAGNOSIS_ACTION",
        "IMPLEMENTATION_EVALUATION",
        "PROBLEM_SOLVE",
        "CAUSE_ACTION",
        "PROCEDURE",
        "CALC_DESIGN",
        "UNKNOWN",
    }

    schema_valid = True

    cap_decision = result.get("cap_decision")
    if cap_decision is None:
        legacy = result.get("decision")
        if legacy in allowed_cap:
            cap_decision = legacy
        else:
            schema_valid = False

    if cap_decision not in allowed_cap:
        cap_decision = "keep"
        schema_valid = False

    demand_alignment = result.get("demand_alignment")
    if demand_alignment not in allowed_alignment:
        demand_alignment = "major_drift"
        schema_valid = False

    question_type_decision = result.get("question_type_decision")
    if question_type_decision not in allowed_type_decision:
        question_type_decision = "keep"
        schema_valid = False

    suggested_question_type = result.get("suggested_question_type") or "UNKNOWN"
    if suggested_question_type not in allowed_question_types:
        suggested_question_type = "UNKNOWN"
        schema_valid = False

    confidence = result.get("confidence")
    if confidence not in allowed_confidence:
        confidence = "low"
        schema_valid = False

    reason = result.get("reason")
    if not isinstance(reason, str) or not reason.strip():
        reason = "LLM adjudicator response did not include a valid reason"
        schema_valid = False

    normalized = {
        "fatal_logic_error": bool(result.get("fatal_logic_error")),
        "cap_decision": cap_decision,
        "demand_alignment": demand_alignment,
        "question_type_decision": question_type_decision,
        "suggested_question_type": suggested_question_type,
        "confidence": confidence,
        "reason": reason.strip(),
        "schema_valid": schema_valid,
    }

    if not schema_valid:
        normalized["raw_adjudication"] = result

    return normalized


def _build_cap_adjudicator_prompt(
    *,
    raw_text: str,
    parsed: JsonDict,
    current_score: float,
    uncapped_score: float,
) -> str:
    payload = {
        "student_submission": raw_text,
        "current_score_after_cap": current_score,
        "uncapped_numeric_score_before_cap": uncapped_score,
        "score_gap": round(uncapped_score - current_score, 2),
        "grade_result": _compact_grade_payload_for_llm(parsed),
    }

    return f"""
너는 기술사 논술형 답안의 사후 검증자다.

너의 임무는 점수를 새로 매기는 것이 아니다.
너의 임무는 기존 채점 결과에서 difficulty ceiling 또는 cap이 의미적으로 타당한지 판정하는 것이다.

용어 정의:
- current_score_after_cap: 현재 최종 점수다. 이미 cap이 적용된 뒤의 점수일 수 있다.
- uncapped_numeric_score_before_cap: Python이 기존 채점 결과의 A/B/C/D/E, rater total, pre-cap 필드에서 추출한 cap 적용 전 후보 점수다.
- cap_decision:
  - keep: 현재 cap 점수를 그대로 유지해야 한다.
  - soften: cap은 일부 타당하지만 너무 강하므로 current_score와 uncapped_score 사이로 부분 회복해야 한다.
  - remove: fatal 오류가 없고 문제 요구를 충족하므로 cap을 제거하고 uncapped_score를 기준으로 해야 한다.

중요 판단 원칙:
- 숫자 점수를 새로 계산하지 마라.
- 최종 점수 숫자를 제안하지 마라.
- 특정 단어 포함 여부로 판정하지 마라.
- 문제 요구와 답안 내용의 의미 관계를 판단하라.
- 핵심 이론 fatal이 명시적으로 있으면 fatal_logic_error=true로 한다.
- 단순 누락, 표현 부족, 일부 전개 미흡, 추가 설명은 fatal이 아니다.
- 답안이 문제 핵심 요구를 충족하고 fatal이 없으면, 큰 score_gap을 만드는 strict cap은 보통 keep이 아니라 soften 또는 remove 대상이다.
- 답안이 문제 요구를 벗어나거나 핵심 요구를 흐리면 demand_alignment를 낮게 판단한다.
- cap_decision의 keep은 피드백을 유지한다는 뜻이 아니라 낮아진 cap 점수를 유지한다는 뜻이다.

반드시 아래 JSON 형식으로만 답하라.
다른 설명, markdown, 코드블록을 출력하지 마라.

{{
  "fatal_logic_error": false,
  "cap_decision": "remove",
  "demand_alignment": "full",
  "question_type_decision": "keep",
  "suggested_question_type": "UNKNOWN",
  "confidence": "high",
  "reason": "판정 사유를 한두 문장으로 설명"
}}

허용값:
- cap_decision: keep, soften, remove
- demand_alignment: full, minor_drift, major_drift, off_topic
- question_type_decision: keep, change
- suggested_question_type: DEFINE, PRINCIPLE_INTERPRETATION, STRUCTURE, COMPARE_SELECTION, DIAGNOSIS_ACTION, IMPLEMENTATION_EVALUATION, PROBLEM_SOLVE, CAUSE_ACTION, PROCEDURE, CALC_DESIGN, UNKNOWN
- confidence: high, medium, low

입력:
{json.dumps(payload, ensure_ascii=False, indent=2)}
""".strip()


def _build_schema_repair_prompt(
    *,
    first_response: str,
    raw_text: str,
    parsed: JsonDict,
    current_score: float,
    uncapped_score: float,
) -> str:
    payload = {
        "student_submission": raw_text,
        "current_score_after_cap": current_score,
        "uncapped_numeric_score_before_cap": uncapped_score,
        "score_gap": round(uncapped_score - current_score, 2),
        "grade_result": _compact_grade_payload_for_llm(parsed),
        "invalid_previous_response": first_response,
    }

    return f"""
이전 응답은 요구 JSON 스키마를 지키지 않았다.

다시 판정하라.

주의:
- decision 이라는 키를 쓰지 마라.
- 반드시 cap_decision 키를 써라.
- confidence를 반드시 high, medium, low 중 하나로 써라.
- demand_alignment를 반드시 full, minor_drift, major_drift, off_topic 중 하나로 써라.
- question_type_decision을 반드시 keep 또는 change 중 하나로 써라.
- suggested_question_type을 반드시 허용값 중 하나로 써라.
- 숫자 점수를 제안하지 마라.
- cap_decision은 현재 cap 점수를 유지할지 여부에 대한 판단이다.

반드시 아래 JSON만 출력하라.

{{
  "fatal_logic_error": false,
  "cap_decision": "remove",
  "demand_alignment": "full",
  "question_type_decision": "keep",
  "suggested_question_type": "UNKNOWN",
  "confidence": "high",
  "reason": "판정 사유를 한두 문장으로 설명"
}}

허용값:
- cap_decision: keep, soften, remove
- demand_alignment: full, minor_drift, major_drift, off_topic
- question_type_decision: keep, change
- suggested_question_type: DEFINE, PRINCIPLE_INTERPRETATION, STRUCTURE, COMPARE_SELECTION, DIAGNOSIS_ACTION, IMPLEMENTATION_EVALUATION, PROBLEM_SOLVE, CAUSE_ACTION, PROCEDURE, CALC_DESIGN, UNKNOWN
- confidence: high, medium, low

입력:
{json.dumps(payload, ensure_ascii=False, indent=2)}
""".strip()


def call_llm_cap_adjudicator(
    *,
    raw_text: str,
    parsed: JsonDict,
    current_score: float,
    uncapped_score: float,
    call_llm_fn: Callable[[str], str],
) -> JsonDict:
    """
    Ask the LLM to judge cap validity semantically.

    The callback may return either a legacy
    string or a mapping containing content
    and llm_request metadata.
    """
    request_metadata = []

    def invoke(prompt: str) -> str:
        response = call_llm_fn(prompt)

        if isinstance(response, dict):
            raw = (
                response.get("content")
                or response.get("raw_text")
                or response.get("text")
                or ""
            )

            metadata = response.get(
                "llm_request"
            )

            if isinstance(metadata, dict):
                request_metadata.append(
                    dict(metadata)
                )

            return str(raw)

        return str(response or "")

    def attach_metadata(
        result: JsonDict,
    ) -> JsonDict:
        output = dict(result)

        if request_metadata:
            output["llm_request"] = dict(
                request_metadata[-1]
            )
            output["llm_requests"] = [
                dict(item)
                for item in request_metadata
            ]

        return output

    first_prompt = (
        _build_cap_adjudicator_prompt(
            raw_text=raw_text,
            parsed=parsed,
            current_score=current_score,
            uncapped_score=uncapped_score,
        )
    )

    first_raw = invoke(first_prompt)
    first_result = _safe_extract_json(
        first_raw
    )
    first_normalized = (
        _normalize_adjudication(
            first_result
        )
    )

    if first_normalized.get(
        "schema_valid"
    ):
        first_normalized.pop(
            "schema_valid",
            None,
        )
        return attach_metadata(
            first_normalized
        )

    repair_prompt = (
        _build_schema_repair_prompt(
            first_response=first_raw,
            raw_text=raw_text,
            parsed=parsed,
            current_score=current_score,
            uncapped_score=uncapped_score,
        )
    )

    repair_raw = invoke(repair_prompt)
    repair_result = _safe_extract_json(
        repair_raw
    )
    repair_normalized = (
        _normalize_adjudication(
            repair_result
        )
    )

    if repair_normalized.get(
        "schema_valid"
    ):
        repair_normalized[
            "schema_repaired"
        ] = True
        repair_normalized[
            "first_invalid_response"
        ] = first_raw
        repair_normalized.pop(
            "schema_valid",
            None,
        )

        return attach_metadata(
            repair_normalized
        )

    fallback = _structured_cap_fallback(
        parsed=parsed,
        current_score=current_score,
        uncapped_score=uncapped_score,
        first_invalid_response=first_raw,
        repair_invalid_response=repair_raw,
    )

    return attach_metadata(fallback)



def _nested_dict(value: Any) -> JsonDict:
    return value if isinstance(value, dict) else {}


def _semantic_coverage_is_strong(parsed: JsonDict) -> bool:
    """
    Use already-structured semantic coverage from the grading pipeline.

    This function does not inspect topic-specific words.
    It only reads normalized coverage fields already produced upstream.
    """
    coverage = _nested_dict(parsed.get("question_type_coverage"))

    overall = str(
        coverage.get("overall_coverage")
        or coverage.get("detail_coverage")
        or coverage.get("coverage")
        or ""
    ).strip().lower()

    if overall in {"strong", "excellent", "high", "full"}:
        return True

    missing = coverage.get("missing_sub_criteria")
    if isinstance(missing, list) and len(missing) == 0:
        c_focus = _nested_dict(coverage.get("c_fact_focus_coverage"))
        d_focus = _nested_dict(coverage.get("d_field_judgement_focus_coverage"))

        c_missing = c_focus.get("missing")
        d_missing = d_focus.get("missing")

        if isinstance(c_missing, list) and isinstance(d_missing, list):
            return len(c_missing) == 0 and len(d_missing) == 0

    return False


def _structured_cap_fallback(
    *,
    parsed: JsonDict,
    current_score: float,
    uncapped_score: float,
    first_invalid_response: str = "",
    repair_invalid_response: str = "",
) -> JsonDict:
    """
    Fallback when the LLM adjudicator repeatedly fails the JSON contract.

    This fallback does not use topic-specific keywords.
    It relies only on structured outputs already produced by earlier grading phases:
    - difficulty_ceiling_evaluation
    - theory_core_evidence
    - logic_check flags
    - question_type_coverage
    """
    max_score = _to_float(parsed.get("max_score"), 25.0) or 25.0
    high_target = _to_float(parsed.get("high_score_target"), round(max_score * 0.8, 2))

    cap_eval = _nested_dict(parsed.get("difficulty_ceiling_evaluation"))
    theory_evidence = _nested_dict(cap_eval.get("theory_core_evidence"))

    original_score = _to_float(cap_eval.get("original_score"), uncapped_score)
    if original_score is None:
        original_score = uncapped_score

    score_gap = round(uncapped_score - current_score, 2)

    cap_applied = bool(cap_eval.get("cap_applied")) or score_gap >= 1.0
    unlock_high_band = bool(theory_evidence.get("unlock_high_band")) or bool(
        cap_eval.get("unlock_high_band")
    )

    fatal = (
        _logic_check_has_fatal(parsed)
        or bool(theory_evidence.get("fatal_error_suspected"))
        or bool(cap_eval.get("logic_check_fatal_error_detected"))
    )

    coverage_strong = _semantic_coverage_is_strong(parsed)

    base = {
        "fatal_logic_error": fatal,
        "question_type_decision": "keep",
        "suggested_question_type": "UNKNOWN",
        "confidence": "medium",
        "schema_fallback": True,
        "first_invalid_response": first_invalid_response,
        "repair_invalid_response": repair_invalid_response,
        "structured_signals": {
            "current_score": current_score,
            "uncapped_score": uncapped_score,
            "original_score": original_score,
            "score_gap": score_gap,
            "cap_applied": cap_applied,
            "unlock_high_band": unlock_high_band,
            "coverage_strong": coverage_strong,
            "fatal": fatal,
            "high_target": high_target,
        },
    }

    if fatal:
        return {
            **base,
            "cap_decision": "keep",
            "demand_alignment": "major_drift",
            "reason": (
                "LLM adjudicator가 JSON 스키마를 반복 실패했으나, "
                "기존 구조화 logic-check 신호에서 fatal 가능성이 있어 cap을 유지함."
            ),
        }

    if not cap_applied or score_gap < 1.0:
        return {
            **base,
            "cap_decision": "keep",
            "demand_alignment": "major_drift",
            "reason": (
                "LLM adjudicator가 JSON 스키마를 반복 실패했고, "
                "구조화 점수 신호상 cap 보정이 필요한 큰 점수 차이가 없어 cap을 유지함."
            ),
        }

    if original_score >= high_target and coverage_strong and unlock_high_band:
        return {
            **base,
            "cap_decision": "soften",
            "demand_alignment": "full",
            "reason": (
                "LLM adjudicator가 JSON 스키마를 반복 실패했으나, "
                "기존 구조화 채점 결과에서 fatal 없음, high-band unlock, strong coverage, "
                "큰 cap gap이 확인되어 strict cap을 부분 완화함."
            ),
        }

    if original_score >= high_target and coverage_strong:
        return {
            **base,
            "cap_decision": "soften",
            "demand_alignment": "minor_drift",
            "reason": (
                "LLM adjudicator가 JSON 스키마를 반복 실패했으나, "
                "기존 구조화 채점 결과에서 고득점권 원점수와 strong coverage가 확인되어 "
                "strict cap을 제한적으로 완화함."
            ),
        }

    return {
        **base,
        "cap_decision": "keep",
        "demand_alignment": "major_drift",
        "reason": (
            "LLM adjudicator가 JSON 스키마를 반복 실패했고, "
            "구조화 신호만으로 cap 완화 조건을 충분히 확인하지 못해 cap을 유지함."
        ),
    }


def _alignment_penalty(alignment: Any) -> float:
    """
    Convert LLM demand-alignment enum into a numeric penalty.

    The semantic choice is made by the LLM.
    Python only applies this fixed numeric table.
    """
    table = {
        "full": 0.0,
        "minor_drift": 1.0,
        "major_drift": 2.5,
        "off_topic": 999.0,
    }
    return table.get(str(alignment or "").strip(), 2.5)


def _is_close_score(left: Any, right: Any, tolerance: float = 0.011) -> bool:
    left_value = _to_float(left, None)
    right_value = _to_float(right, None)

    if left_value is None or right_value is None:
        return False

    return abs(left_value - right_value) <= tolerance


def _final_binding_cap(
    parsed: JsonDict,
    total: float,
) -> float | None:
    """Return an actually applied cap that binds the final score.

    A Logic Check fatal finding may recommend a ceiling, but it does
    not mean that a numeric cap changed the score. Cap wording is valid
    only when an applied cap equals the final total within rounding
    tolerance.
    """
    applied_cap = _applied_upper_cap(
        parsed
    )
    cap_value = _to_float(
        applied_cap,
        None,
    )
    total_value = _to_float(
        total,
        None,
    )

    if (
        cap_value is None
        or total_value is None
    ):
        return None

    if abs(
        total_value - cap_value
    ) <= 0.01:
        return round(
            cap_value,
            2,
        )

    return None


def _applied_upper_cap(parsed: JsonDict) -> float | None:
    caps = []

    explicit = parsed.get("explicit_requirement_cap_evaluation")
    if isinstance(explicit, dict) and explicit.get("applied") is True:
        cap = _to_float(explicit.get("total_cap"), None)
        if cap is not None:
            caps.append(cap)

    difficulty = parsed.get("difficulty_ceiling_evaluation")
    if isinstance(difficulty, dict) and difficulty.get("cap_applied") is True:
        cap = _to_float(
            difficulty.get("capped_score")
            or difficulty.get("recommended_cap"),
            None,
        )
        if cap is not None:
            caps.append(cap)

    verified = parsed.get("verified_correctness_score_cap")
    if isinstance(verified, dict) and verified.get("score_effect") == "hard_cap":
        cap = _to_float(verified.get("cap"), None)
        if cap is not None:
            caps.append(cap)

    high_elig = parsed.get("high_score_eligibility")
    if isinstance(high_elig, dict) and (
        high_elig.get("cap_applied") is True
        or high_elig.get("score_effect") == "hard_cap"
    ):
        cap = _to_float(high_elig.get("cap"), None)
        if cap is not None:
            caps.append(cap)

    max_score = _to_float(parsed.get("max_score"), 25.0) or 25.0
    applied_ceiling = _to_float(parsed.get("applied_ceiling"), None)
    if applied_ceiling is not None and applied_ceiling < max_score:
        caps.append(applied_ceiling)

    return min(caps) if caps else None


def _apply_numeric_flags(parsed: JsonDict) -> JsonDict:
    """
    Synchronize all user-facing numeric metadata from final total_score.

    This function is called on every reconciliation return path, so it is the
    canonical final writer for final_total_score, score_range, and threshold
    flags.
    """
    from grading.scoring.explicit_requirement_cap import (
        enforce_existing_explicit_requirement_cap,
    )
    from grading.scoring.high_score_eligibility import (
        apply_high_score_eligibility_cap,
    )
    from grading.scoring.verified_correctness_score_cap import (
        apply_verified_correctness_score_cap,
    )

    parsed = enforce_existing_explicit_requirement_cap(parsed)
    if isinstance(parsed.get("verified_correctness_score_cap"), dict):
        parsed = apply_verified_correctness_score_cap(parsed)
    if isinstance(parsed.get("high_score_eligibility"), dict):
        parsed = apply_high_score_eligibility_cap(parsed)

    total = _to_float(parsed.get("total_score"), 0.0) or 0.0
    max_score = _to_float(parsed.get("max_score"), 25.0) or 25.0
    applied_ceiling = _to_float(parsed.get("applied_ceiling"), None)
    if applied_ceiling is not None and applied_ceiling < total:
        total = applied_ceiling

    total = round(max(0.0, min(total, max_score)), 2)
    parsed["total_score"] = total
    parsed["final_total_score"] = total

    binding_cap = _final_binding_cap(parsed, total)

    if binding_cap is not None:
        parsed["score_range"] = f"{total:g}점 cap 적용"
    else:
        lower = max(0.0, total - 0.5)
        upper = min(max_score, total + 0.5)

        applied_upper_cap = _applied_upper_cap(parsed)
        if applied_upper_cap is not None:
            upper = min(upper, applied_upper_cap)

        parsed["score_range"] = f"{lower:.1f}~{upper:.1f}"

    official = _to_float(
        parsed.get("official_pass_score"),
        round(max_score * 0.60, 2),
    )
    practical = _to_float(
        parsed.get("practical_target_score"),
        round(max_score * 0.70, 2),
    )
    high = _to_float(
        parsed.get("high_score_target"),
        round(max_score * 0.80, 2),
    )

    parsed["official_pass_score"] = official
    parsed["practical_target_score"] = practical
    parsed["high_score_target"] = high

    passing_disallowed = parsed.get("passing_score_allowed") is False
    parsed["official_pass_met"] = False if passing_disallowed else (total >= official)
    parsed["practical_target_met"] = False if passing_disallowed else (total >= practical)
    parsed["average_target_met"] = False if passing_disallowed else (total >= practical)
    parsed["high_score_met"] = False if passing_disallowed else (total >= high)

    return parsed


def reconcile_grade_score(
    *,
    parsed: JsonDict,
    raw_text: str,
    call_llm_fn: Callable[[str], str],
) -> JsonDict:
    """
    Generic cap reconciliation.

    Semantic judgment:
    - LLM adjudicator

    Numeric calculation:
    - Python only

    No topic-specific keyword rules are used.
    """
    if not isinstance(parsed, dict):
        return parsed

    # Deterministic primary owns both the capped score and final verdict.
    # Do not even inspect an uncapped candidate: doing so can invoke the
    # legacy LLM adjudicator and raise a deterministic ceiling.
    if parsed.get("marker") == "DETERMINISTIC_GRADING_PRIMARY_V1":
        return parsed

    parsed = apply_generic_de_policy(parsed)

    max_score = _to_float(parsed.get("max_score"), 25.0) or 25.0
    current_score = _to_float(parsed.get("total_score"), None)

    if current_score is None:
        return parsed

    uncapped_score = best_uncapped_numeric_score(parsed)

    if uncapped_score is None:
        parsed["llm_cap_adjudication_skipped"] = {
            "reason": "uncapped numeric score 후보가 없어 보정하지 않음",
        }
        return _apply_numeric_flags(parsed)

    cap_eval = parsed.get("difficulty_ceiling_evaluation")
    if not isinstance(cap_eval, dict):
        cap_eval = {}
        parsed["difficulty_ceiling_evaluation"] = cap_eval

    score_gap = round(uncapped_score - current_score, 2)

    if score_gap < 1.0:
        parsed["llm_cap_adjudication_skipped"] = {
            "reason": "uncapped_score와 current_score 차이가 작아 보정 불필요",
            "current_score": current_score,
            "uncapped_score": uncapped_score,
            "score_gap": score_gap,
        }
        return _apply_numeric_flags(parsed)

    if _logic_check_has_fatal(parsed):
        parsed["llm_cap_adjudication_skipped"] = {
            "reason": "기존 Logic Check fatal이 있어 cap 유지",
            "current_score": current_score,
            "uncapped_score": uncapped_score,
            "score_gap": score_gap,
        }
        return _apply_numeric_flags(parsed)

    adjudication = call_llm_cap_adjudicator(
        raw_text=raw_text,
        parsed=parsed,
        current_score=current_score,
        uncapped_score=uncapped_score,
        call_llm_fn=call_llm_fn,
    )

    parsed["llm_cap_adjudication"] = adjudication

    fatal = bool(adjudication.get("fatal_logic_error"))
    cap_decision = str(adjudication.get("cap_decision") or "keep").strip()
    alignment = str(adjudication.get("demand_alignment") or "major_drift").strip()
    confidence = str(adjudication.get("confidence") or "low").strip()

    if fatal:
        cap_eval["llm_cap_reconciliation"] = "kept_due_to_llm_fatal"
        return _apply_numeric_flags(parsed)

    if confidence == "low":
        cap_eval["llm_cap_reconciliation"] = "kept_due_to_low_confidence"
        return _apply_numeric_flags(parsed)

    if alignment == "off_topic":
        cap_eval["llm_cap_reconciliation"] = "kept_due_to_off_topic"
        return _apply_numeric_flags(parsed)

    if cap_decision == "keep":
        cap_eval["llm_cap_reconciliation"] = "kept_by_llm"
        return _apply_numeric_flags(parsed)

    penalty = _alignment_penalty(alignment)

    if cap_decision == "soften":
        target = current_score + (score_gap * 0.6) - penalty
    elif cap_decision == "remove":
        target = uncapped_score - penalty
    else:
        cap_eval["llm_cap_reconciliation"] = "kept_due_to_unknown_decision"
        return _apply_numeric_flags(parsed)

    adjusted = round(max(current_score, min(target, max_score)), 1)

    if adjusted <= current_score:
        cap_eval["llm_cap_reconciliation"] = "no_numeric_raise_after_penalty"
        cap_eval["uncapped_score_detected"] = uncapped_score
        cap_eval["alignment_penalty"] = penalty
        return _apply_numeric_flags(parsed)

    parsed["total_score"] = adjusted
    cap_eval["cap_applied"] = False
    cap_eval["cap_overridden_by_llm_adjudication"] = True
    cap_eval["original_capped_score"] = current_score
    cap_eval["uncapped_score_detected"] = uncapped_score
    cap_eval["alignment_penalty"] = penalty
    cap_eval["adjusted_score"] = adjusted
    cap_eval["effective_score"] = adjusted
    cap_eval["effective_policy"] = "llm_adjusted_cap_relaxation"
    cap_eval["llm_cap_reconciliation"] = "adjusted"

    # Keep final grade-level score metadata consistent with the adjusted score.
    # Deterministic strict cap was calculated first, but later adjudication
    # partially relaxed it because fatal error was not found and high-band
    # unlock evidence existed.
    parsed["total_score"] = adjusted
    parsed["final_total_score"] = adjusted
    parsed["pre_ceiling_total_score"] = uncapped_score

    cap_eval["reason"] = (
        f"THEORY_CORE strict ceiling 후보 {current_score}점이 산출되었으나, "
        f"fatal 오류 없음, high-band unlock 근거, 구조화 채점 강도를 반영하여 "
        f"최종 점수를 {adjusted}점으로 부분 완화했습니다."
    )
    cap_eval["llm_reason"] = adjudication.get("reason", "")

    if adjudication.get("question_type_decision") == "change":
        suggested = adjudication.get("suggested_question_type")
        if suggested and suggested != "UNKNOWN":
            parsed["question_type"] = suggested

            coverage = parsed.get("question_type_coverage")
            if not isinstance(coverage, dict):
                coverage = {}
                parsed["question_type_coverage"] = coverage

            coverage["question_type_lens"] = suggested
            coverage["reason"] = adjudication.get("reason", "")

    parsed["ceiling_reconciliation_note"] = (
        f"LLM cap adjudication applied: {current_score} -> {adjusted}. "
        f"uncapped={uncapped_score}, cap_decision={cap_decision}, "
        f"demand_alignment={alignment}, penalty={penalty}."
    )

    return _apply_numeric_flags(parsed)
