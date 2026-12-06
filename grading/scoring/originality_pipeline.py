from __future__ import annotations

import json
import math
import re
from pathlib import Path


def _phase2_json_write(path, data):
    Path(path).write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def _phase3_extract_question_text(raw_text):
    text = raw_text or ""
    if "답안:" in text:
        before = text.split("답안:", 1)[0]
    else:
        before = text
    if "문제:" in before:
        return before.split("문제:", 1)[1].strip()
    heading = re.search(r"(?m)^##\s+", before)
    if heading and heading.start() > 0:
        return before[: heading.start()].strip()
    return before.strip()


def _phase8_clamp(value, low=0.0, high=1.0):
    try:
        v = float(value)
    except Exception:
        return low
    return max(low, min(high, v))


def _phase8_normalize_originality_evaluation(parsed):
    """
    Normalize Gemini originality metadata against its own O1~O5 anchors.

    Gemini may return a raw score that contradicts both average_level and
    individual anchor levels. Anchor-derived score is therefore treated as
    the maximum score supported by the structured evidence.

    A model-reported score lower than the anchor-derived score is preserved
    as the conservative holistic judgment. The normalizer never raises the
    model-reported score.
    """
    if not isinstance(parsed, dict):
        return {}

    levels = []

    for row in parsed.get("anchors") or []:
        if not isinstance(row, dict):
            continue

        try:
            level = float(row.get("level"))
        except (TypeError, ValueError):
            continue

        levels.append(_phase8_clamp(level, 0.0, 1.0))

    # Preserve the original Gemini value for diagnostics. This function is
    # called both immediately after evaluation and again before applying the
    # D/E bonus, so prefer the already-preserved value on repeated calls.
    reported_candidate = parsed.get(
        "reported_raw_originality_score"
    )

    if reported_candidate is None:
        reported_candidate = parsed.get("raw_originality_score")

    reported_raw = None
    bounded_reported_raw = None

    try:
        if reported_candidate is not None:
            reported_raw = float(reported_candidate)
            bounded_reported_raw = _phase8_clamp(
                reported_raw,
                0.0,
                2.0,
            )
    except (TypeError, ValueError):
        reported_raw = None
        bounded_reported_raw = None

    structured_score_available = bool(levels)

    if levels:
        anchor_average = sum(levels) / len(levels)
        anchor_score = anchor_average * 2.0

        if bounded_reported_raw is None:
            effective_raw = anchor_score
            source = "anchor_derived"
        else:
            effective_raw = min(
                bounded_reported_raw,
                anchor_score,
            )
            source = (
                "reported_raw"
                if bounded_reported_raw <= anchor_score
                else "anchor_upper_bound"
            )

        parsed["average_level"] = round(anchor_average, 3)
        parsed["anchor_derived_originality_score"] = round(
            anchor_score,
            3,
        )
    else:
        average_candidate = parsed.get("average_level")
        average = 0.0

        if average_candidate is not None:
            try:
                average = float(average_candidate)
                average = _phase8_clamp(
                    average,
                    0.0,
                    1.0,
                )
                structured_score_available = True
            except (TypeError, ValueError):
                average = 0.0

        anchor_average = average
        anchor_score = average * 2.0

        if not structured_score_available:
            # A standalone raw score has no structured evidence supporting
            # it. Do not award originality points from that value alone.
            effective_raw = 0.0
            source = "no_structured_evidence"
        elif bounded_reported_raw is None:
            effective_raw = anchor_score
            source = "average_level_fallback"
        else:
            effective_raw = min(
                bounded_reported_raw,
                anchor_score,
            )
            source = (
                "reported_raw"
                if bounded_reported_raw <= anchor_score
                else "average_level_upper_bound"
            )

        parsed["average_level"] = round(anchor_average, 3)
        parsed["anchor_derived_originality_score"] = round(
            anchor_score,
            3,
        )

    parsed["reported_raw_originality_score"] = (
        round(reported_raw, 3)
        if reported_raw is not None
        else None
    )
    parsed["bounded_reported_raw_originality_score"] = (
        round(bounded_reported_raw, 3)
        if bounded_reported_raw is not None
        else None
    )
    parsed["raw_originality_score"] = round(effective_raw, 3)
    parsed["originality_score_source"] = source

    adjustment_applied = (
        reported_raw is not None
        and abs(reported_raw - effective_raw) > 1e-9
    )

    parsed["originality_score_consistency_adjustment"] = {
        "applied": adjustment_applied,
        "reported_raw_score": (
            round(reported_raw, 3)
            if reported_raw is not None
            else None
        ),
        "anchor_average_level": round(anchor_average, 3),
        "anchor_derived_score": round(anchor_score, 3),
        "effective_raw_score": round(effective_raw, 3),
        "policy": (
            "구조화된 O1~O5 anchor 또는 average_level이 지지하는 "
            "점수보다 Gemini raw 점수가 높으면 구조화 산출값으로 "
            "제한한다. 구조화 근거가 전혀 없으면 raw 점수만으로 "
            "가점을 부여하지 않으며, 더 낮은 Gemini 평가는 유지한다."
        ),
    }

    return parsed


def _phase8_get_layer_id(row):
    if not isinstance(row, dict):
        return ""
    for key in ("layer_id", "id", "code"):
        v = row.get(key)
        if isinstance(v, str) and v.strip():
            return v.strip().upper()

    item = str(row.get("item") or row.get("name") or "")
    if item:
        first = item.strip()[:1].upper()
        if first in ("A", "B", "C", "D", "E"):
            return first
    return ""


def _phase8_find_layer(layer_scores, layer_id):
    target = str(layer_id).upper()
    for row in layer_scores or []:
        if _phase8_get_layer_id(row) == target:
            return row
    return None


def _phase8_layer_score(layer_scores, layer_id, default=0.0):
    row = _phase8_find_layer(layer_scores, layer_id)
    if not row:
        return default
    try:
        return float(row.get("score", default))
    except Exception:
        return default


def _phase8_layer_max(row, default):
    try:
        return float(row.get("max", default))
    except Exception:
        return default


def _phase8_add_reason(row, text):
    if not isinstance(row, dict):
        return
    old = str(row.get("reason") or "")
    if old:
        row["reason"] = old + " / " + text
    else:
        row["reason"] = text


def _phase8_fallback_originality_evaluation(answer_text):
    text = answer_text or ""

    checks = [
        (
            "O1",
            "문제 재해석 능력",
            ["단순히", "선정", "제어성", "운전성", "개도", "오선정", "정상 유량", "최소 유량", "최대 유량"]
        ),
        (
            "O2",
            "현장 조건 반영",
            ["기존 설비", "실제", "운전 개도", "설치 조건", "운전 조건", "배관 손실", "점도", "캐비테이션", "초크"]
        ),
        (
            "O3",
            "대안 비교와 trade-off",
            ["비용", "리스크", "공기", "교체", "수정", "trim", "트림", "튜닝", "차압 조정", "대안"]
        ),
        (
            "O4",
            "적용 우선순위 제시",
            ["우선", "먼저", "필요 시", "순서", "단계", "검토", "확인하고"]
        ),
        (
            "O5",
            "검증 가능성",
            ["확인", "검증", "trend", "트렌드", "hunting", "헌팅", "시험", "판정", "측정"]
        ),
    ]

    anchors = []
    levels = []

    for oid, name, terms in checks:
        found = [t for t in terms if t.lower() in text.lower()]
        if len(found) >= 4:
            level = 0.7
        elif len(found) >= 2:
            level = 0.5
        elif len(found) >= 1:
            level = 0.3
        else:
            level = 0.0

        anchors.append({
            "id": oid,
            "name": name,
            "level": level,
            "reason": "Gemini 독창성 평가 실패 시 사용한 보수적 fallback 평가입니다.",
            "evidence": found
        })
        levels.append(level)

    avg = sum(levels) / len(levels) if levels else 0.0

    return {
        "version": "originality_evaluator_v1_fallback",
        "confidence": "low",
        "overall_comment": "Gemini 독창성 평가를 사용할 수 없어 키워드 기반 보수 평가를 적용했습니다.",
        "anchors": anchors,
        "average_level": round(avg, 3),
        "raw_originality_score": round(avg * 2.0, 2),
        "technical_error_risk": False,
        "technical_error_reason": "",
        "false_originality_risk": False,
        "false_originality_reason": "",
        "improvement_advice": []
    }


def _phase8_originality_question_type_id(
    question_type_eval,
):
    if not isinstance(question_type_eval, dict):
        return ""

    primary = question_type_eval.get("primary_type")

    if isinstance(primary, dict):
        value = primary.get("id") or primary.get("question_type")
        if value:
            return str(value).strip().upper()

    for key in (
        "question_type",
        "type_id",
        "id",
    ):
        value = question_type_eval.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip().upper()

    return ""


def _phase8_build_question_type_originality_scope_contract(
    question_text,
    question_type_eval,
):
    qid = _phase8_originality_question_type_id(
        question_type_eval
    )
    question = str(question_text or "").strip()

    if (
        not question
        or not qid
        or qid in {"GENERAL", "UNKNOWN"}
    ):
        return {}

    allowed_by_type = {
        "DEFINE": {"O1", "O5"},
        "DEFINITION": {"O1", "O5"},
        "PRINCIPLE": {"O1", "O5"},
        "PRINCIPLE_INTERPRETATION": {"O1", "O5"},
        "STRUCTURE": {"O1", "O5"},
        "STRUCTURE_CLASSIFICATION": {"O1", "O5"},
        "COMPARE": {"O1", "O3", "O4", "O5"},
        "COMPARE_SELECTION": {"O1", "O3", "O4", "O5"},
        "PROBLEM_SOLVE": {"O1", "O2", "O3", "O4", "O5"},
        "CAUSE_ACTION": {"O1", "O2", "O3", "O4", "O5"},
        "PROCEDURE": {"O1", "O4", "O5"},
        "CALC_DESIGN": {"O1", "O3", "O4", "O5"},
        "APPLICATION": {"O1", "O2", "O3", "O4", "O5"},
        "IMPLEMENTATION_EVALUATION": {
            "O1", "O2", "O3", "O4", "O5"
        },
    }

    allowed = set(
        allowed_by_type.get(
            qid,
            {"O1", "O5"},
        )
    )

    lowered = question.casefold()

    if any(
        token in lowered
        for token in (
            "현장",
            "적용",
            "설치",
            "운전",
            "유지보수",
            "정비",
            "비용",
            "경제성",
            "기존 설비",
            "실무",
        )
    ):
        allowed.add("O2")

    if any(
        token in lowered
        for token in (
            "비교",
            "대안",
            "trade-off",
            "tradeoff",
            "장단점",
            "선정",
            "선정기준",
        )
    ):
        allowed.add("O3")

    if any(
        token in lowered
        for token in (
            "우선",
            "순위",
            "선정",
            "의사결정",
            "절차",
            "방법",
        )
    ):
        allowed.add("O4")

    return {
        "version": "question_type_originality_demand_scope_v1",
        "marker": "QUESTION_TYPE_ORIGINALITY_DEMAND_SCOPE_V1",
        "active": True,
        "question_type": qid,
        "allowed_anchor_ids": sorted(allowed),
        "demand_mappings": [
            {
                "demand_id": "QUESTION_TEXT",
                "demand_text": question,
                "role": "explicit_question_demand",
            }
        ],
        "policy": {
            "explicit_demand_fulfillment_is_baseline": True,
            "out_of_scope_absence_is_not_originality_defect": True,
            "out_of_scope_presence_is_not_originality_bonus": True,
            "bonus_requires_question_demand_relevance": True,
            "difficulty_axis_must_not_expand_scope": True,
            "one_question_one_score": True,
        },
    }


def _phase8_project_question_type_originality_scope(
    evaluation,
    question_scope_contract,
):
    if (
        not isinstance(evaluation, dict)
        or not isinstance(question_scope_contract, dict)
        or question_scope_contract.get("active") is not True
        or question_scope_contract.get("marker")
        != "QUESTION_TYPE_ORIGINALITY_DEMAND_SCOPE_V1"
    ):
        return evaluation

    import copy as _copy

    updated = _copy.deepcopy(evaluation)
    parsed = updated.get("parsed")

    if not isinstance(parsed, dict):
        return updated

    allowed = {
        str(item)
        for item in (
            question_scope_contract.get("allowed_anchor_ids")
            or []
        )
    }

    anchors = parsed.get("anchors")
    applicable_levels = []
    zeroed = []

    if isinstance(anchors, list):
        for anchor in anchors:
            if not isinstance(anchor, dict):
                continue

            anchor_id = str(anchor.get("id") or "")

            try:
                level = float(anchor.get("level") or 0.0)
            except (TypeError, ValueError, OverflowError):
                level = 0.0

            level = max(0.0, min(1.0, level))

            if anchor_id not in allowed:
                if level > 0.0:
                    zeroed.append(anchor_id)
                anchor["level"] = 0.0
                anchor["evidence"] = []
                anchor["reason"] = (
                    "Question-Type demand-scope projection: "
                    "이 Originality 축은 본 문항의 명시 요구 범위가 "
                    "아니므로 결손 또는 가점 근거로 사용하지 않음."
                )
                continue

            anchor["level"] = round(level, 3)
            applicable_levels.append(level)

    average = (
        sum(applicable_levels) / len(applicable_levels)
        if applicable_levels
        else 0.0
    )
    raw_score = average * 2.0

    parsed["average_level"] = round(average, 3)
    parsed["anchor_derived_originality_score"] = round(
        raw_score,
        3,
    )
    parsed["raw_originality_score"] = round(raw_score, 3)
    parsed["reported_raw_originality_score"] = round(
        raw_score,
        3,
    )
    parsed["bounded_reported_raw_originality_score"] = round(
        raw_score,
        3,
    )

    for key in (
        "originality_score_source",
        "originality_score_consistency_adjustment",
        "max_allowed_after_gates",
        "final_originality_score",
        "applied_caps",
        "final_bonus_to_D",
        "final_bonus_to_E",
        "bonus_policy",
    ):
        parsed.pop(key, None)

    advice = parsed.get("improvement_advice")

    if isinstance(advice, list):
        field_tokens = (
            "현장",
            "설치",
            "유지보수",
            "정비",
            "비용",
            "기존 설비",
            "RBM",
            "상태감시",
        )
        tradeoff_tokens = (
            "대안",
            "trade-off",
            "tradeoff",
            "장단점",
            "비교",
        )
        priority_tokens = (
            "우선순위",
            "우선 순위",
            "선정 순위",
        )

        cleaned = []

        for item in advice:
            text = str(item or "")

            if (
                "O2" not in allowed
                and any(token in text for token in field_tokens)
            ):
                continue

            if (
                "O3" not in allowed
                and any(token in text for token in tradeoff_tokens)
            ):
                continue

            if (
                "O4" not in allowed
                and any(token in text for token in priority_tokens)
            ):
                continue

            cleaned.append(item)

        parsed["improvement_advice"] = cleaned

    diagnostic = {
        "version": "question_type_originality_scope_projection_v1",
        "marker": "QUESTION_TYPE_ORIGINALITY_SCOPE_PROJECTION_V1",
        "active": True,
        "question_type": question_scope_contract.get(
            "question_type"
        ),
        "allowed_anchor_ids": sorted(allowed),
        "zeroed_out_of_scope_anchor_ids": zeroed,
        "normalization_denominator": len(applicable_levels),
        "score_effect": (
            "O1-O5 applicability is limited by Question Type and "
            "explicit Question Demand; non-applicable axes neither "
            "penalize nor add bonus."
        ),
    }

    parsed["question_type_originality_scope_projection"] = (
        diagnostic
    )
    updated["question_type_originality_scope_projection"] = (
        diagnostic
    )

    return updated



def _phase8_merge_originality_feedback(grade, originality_eval):
    if not isinstance(grade, dict):
        return grade

    grade["originality_evaluation"] = originality_eval

    if isinstance(originality_eval, dict):
        parsed = originality_eval.get("parsed") or {}
    else:
        parsed = {}

    if not isinstance(parsed, dict):
        parsed = {}

    final_score = parsed.get(
        "final_originality_score"
    )
    raw_score = parsed.get(
        "raw_originality_score"
    )
    comment = (
        parsed.get("overall_comment")
        or ""
    )

    fs = None
    score_error = None

    if final_score is not None:
        if isinstance(final_score, bool):
            score_error = (
                "final_originality_score must be "
                "a finite numeric value, not bool"
            )
        else:
            try:
                score_candidate = float(
                    final_score
                )
            except (
                TypeError,
                ValueError,
                OverflowError,
            ) as error:
                score_error = (
                    "final_originality_score "
                    "conversion failed: "
                    f"{error!r}"
                )
            else:
                if math.isfinite(
                    score_candidate
                ):
                    fs = score_candidate
                else:
                    score_error = (
                        "final_originality_score "
                        "must be finite"
                    )

    if score_error is not None:
        grade.pop(
            "originality_score",
            None,
        )
        grade.pop(
            "originality_raw_score",
            None,
        )

        diagnostic = {
            "field": (
                "final_originality_score"
            ),
            "error": score_error,
            "value_repr": repr(
                final_score
            ),
        }
        grade[
            "originality_feedback_diagnostic"
        ] = diagnostic

        print(
            "[agent] phase8 originality "
            "feedback score invalid: "
            f"{diagnostic!r}"
        )
    else:
        grade.pop(
            "originality_feedback_diagnostic",
            None,
        )

    if fs is not None:
        grade["originality_score"] = fs
        grade[
            "originality_raw_score"
        ] = raw_score

    if comment and fs is not None:
        old_summary = str(
            grade.get("summary") or ""
        )
        add = (
            " 독창성/기술사적 판단성 평가는 "
            f"{fs:g}/2.0점으로 D/E 항목에 "
            "반영했습니다."
        )

        if (
            "독창성/기술사적 판단성"
            not in old_summary
        ):
            grade["summary"] = (
                old_summary + add
            ).strip()

    strengths = grade.get("strengths")

    if not isinstance(strengths, list):
        strengths = []

    weaknesses = grade.get("weaknesses")

    if not isinstance(weaknesses, list):
        weaknesses = []

    advice = grade.get(
        "rewrite_advice"
    )

    if not isinstance(advice, list):
        advice = []

    if fs is not None:
        if fs >= 1.2:
            strengths.append(
                "독창성/기술사적 판단성: "
                f"{fs:g}/2.0 - {comment}"
            )
        elif fs <= 0.5:
            weaknesses.append(
                "독창성/기술사적 판단성 부족: "
                f"{fs:g}/2.0 - 현장 조건, "
                "대안 비교, 우선순위, "
                "검증 기준이 부족합니다."
            )
        else:
            weaknesses.append(
                "독창성/기술사적 판단성 보통: "
                f"{fs:g}/2.0 - 일부 판단은 "
                "있으나 구체성이 더 필요합니다."
            )

    for item in (
        parsed.get("improvement_advice")
        or []
    ):
        if item and item not in advice:
            advice.append(item)

    standard_advice = (
        "현장 조건, 대안별 trade-off, "
        "적용 우선순위, 검증 기준을 포함해 "
        "기술사적 판단성을 강화하세요."
    )

    if standard_advice not in advice:
        advice.append(
            standard_advice
        )

    grade["strengths"] = strengths
    grade["weaknesses"] = weaknesses
    grade["rewrite_advice"] = advice

    return grade

