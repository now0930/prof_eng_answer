"""Extracted pure Phase 6 semantic guard and Gemini score limiting helpers from grading_agents."""

from __future__ import annotations

import math

from grading.scoring.rater_weighted_pipeline import (
    _coerce_finite_nonboolean_score,
)


def _phase6_clamp_score(score, max_score):
    score_value = (
        _coerce_finite_nonboolean_score(
            score,
            "phase6 score",
        )
    )
    maximum_value = (
        _coerce_finite_nonboolean_score(
            max_score,
            "phase6 max_score",
        )
    )

    return round(
        max(
            0.0,
            min(
                score_value,
                maximum_value,
            ),
        ),
        2,
    )


def _phase6_get_layer_max(scoring_model):
    return {
        str(x.get("id")): float(x.get("points", 0))
        for x in scoring_model.get("layers", [])
    }


def _phase6_semantic_guard_maximum(
    layer_id,
    layer_row,
    scoring_model,
):
    if isinstance(layer_row, dict):
        for key in (
            "max_score",
            "max",
            "maximum",
        ):
            try:
                value = float(
                    layer_row.get(key)
                )

                if value > 0:
                    return value
            except (
                TypeError,
                ValueError,
                OverflowError,
            ):
                pass

    if isinstance(scoring_model, dict):
        for row in (
            scoring_model.get("layers")
            or []
        ):
            if not isinstance(row, dict):
                continue

            candidate_id = str(
                row.get("id")
                or row.get("layer_id")
                or ""
            ).strip().upper()

            if candidate_id != layer_id:
                continue

            for key in (
                "points",
                "max_score",
                "max",
                "maximum",
            ):
                try:
                    value = float(
                        row.get(key)
                    )

                    if value > 0:
                        return value
                except (
                    TypeError,
                    ValueError,
                    OverflowError,
                ):
                    pass

    return {
        "A": 3.0,
        "B": 6.0,
        "C": 8.0,
        "D": 6.0,
        "E": 2.0,
    }.get(layer_id, 0.0)


def _phase6_semantic_guard_evidence(
    gemini_eval,
):
    parsed = (
        gemini_eval.get("parsed")
        if isinstance(gemini_eval, dict)
        else None
    )

    if not isinstance(parsed, dict):
        parsed = {}

    coverage = parsed.get(
        "question_type_coverage"
    )

    if not isinstance(coverage, dict):
        coverage = {}

    incorrect_count = 0
    missing_count = 0

    for row in (
        coverage.get(
            "sub_criteria_coverage"
        )
        or []
    ):
        if not isinstance(row, dict):
            continue

        status = str(
            row.get("status") or ""
        ).strip().lower()

        if status == "incorrect":
            incorrect_count += 1
        elif status == "missing":
            missing_count += 1

    explicit = coverage.get(
        "explicit_requirement_coverage"
    )

    if not isinstance(explicit, dict):
        explicit = {}

    core_incorrect = 0
    core_missing = 0

    for row in (
        explicit.get("requirements")
        or []
    ):
        if not isinstance(row, dict):
            continue

        if row.get("is_core") is not True:
            continue

        status = str(
            row.get("status") or ""
        ).strip().lower()

        if status == "incorrect":
            core_incorrect += 1
        elif status == "missing":
            core_missing += 1

    major_or_fatal_correctness_error = False
    issue_rows = []

    for row in (
        parsed.get("layer_issue_ownership")
        or []
    ):
        if not isinstance(row, dict):
            continue

        issue_type = str(
            row.get("issue_type") or ""
        ).strip().lower()
        severity = str(
            row.get("severity") or ""
        ).strip().lower()
        invalidates = (
            row.get(
                "invalidates_core_conclusion"
            )
            is True
        )

        if (
            issue_type == "correctness_error"
            and (
                severity in {"major", "fatal"}
                or invalidates
            )
        ):
            major_or_fatal_correctness_error = True

        issue_rows.append(
            {
                "issue_id": row.get("issue_id"),
                "primary_owner_layer": row.get(
                    "primary_owner_layer"
                ),
                "issue_type": issue_type,
                "severity": severity,
                "invalidates_core_conclusion": (
                    invalidates
                ),
            }
        )

    eligible = (
        incorrect_count == 0
        and missing_count == 0
        and core_incorrect == 0
        and core_missing == 0
        and not major_or_fatal_correctness_error
    )

    return {
        "version": (
            "plan_c_semantic_downward_guard_v1"
        ),
        "eligible": eligible,
        "overall_coverage": str(
            coverage.get("overall_coverage")
            or ""
        ).strip().lower(),
        "incorrect_count": incorrect_count,
        "missing_count": missing_count,
        "core_incorrect": core_incorrect,
        "core_missing": core_missing,
        "major_or_fatal_correctness_error": (
            major_or_fatal_correctness_error
        ),
        "issue_rows": issue_rows,
    }


def _phase6_apply_coverage_semantic_downward_guard(
    layer_scores,
    baseline_scores,
    gemini_eval,
    scoring_model,
):
    evidence = (
        _phase6_semantic_guard_evidence(
            gemini_eval
        )
    )
    diagnostic = {
        **evidence,
        "applied": False,
        "adjustments": [],
        "policy": {
            "A": 0.15,
            "B": 0.15,
            "C": 0.20,
            "D": 0.15,
            "E": 0.15,
        },
        "reason": (
            "incorrect, missing 또는 major/fatal "
            "correctness error가 있어 semantic "
            "하향 제한을 적용하지 않음."
        ),
    }

    if not isinstance(layer_scores, list):
        return layer_scores, diagnostic

    if evidence.get("eligible") is not True:
        return layer_scores, diagnostic

    baseline = (
        dict(baseline_scores)
        if isinstance(baseline_scores, dict)
        else {}
    )
    max_drop_ratio = {
        "A": 0.15,
        "B": 0.15,
        "C": 0.20,
        "D": 0.15,
        "E": 0.15,
    }

    for row in layer_scores:
        if not isinstance(row, dict):
            continue

        layer_id = str(
            row.get("layer_id") or ""
        ).strip().upper()

        if layer_id not in max_drop_ratio:
            continue

        try:
            before_semantic = float(
                baseline.get(layer_id)
            )
            current_score = float(
                row.get("score") or 0.0
            )
        except (
            TypeError,
            ValueError,
            OverflowError,
        ):
            continue

        maximum = (
            _phase6_semantic_guard_maximum(
                layer_id,
                row,
                scoring_model,
            )
        )
        max_drop = round(
            maximum
            * max_drop_ratio[layer_id],
            4,
        )
        minimum_allowed = round(
            max(
                0.0,
                before_semantic - max_drop,
            ),
            4,
        )

        if current_score >= minimum_allowed:
            continue

        guarded_score = round(
            min(
                before_semantic,
                minimum_allowed,
            ),
            2,
        )
        row[
            "score_before_semantic_downward_guard"
        ] = current_score
        row["score"] = guarded_score
        row[
            "semantic_downward_guard_floor"
        ] = round(
            minimum_allowed,
            2,
        )
        row[
            "semantic_downward_guard_applied"
        ] = True

        reason = str(
            row.get("reason") or ""
        ).strip()
        guard_reason = (
            "명시 요구 누락·오답 및 major/fatal "
            "핵심 오류가 없는 depth-only 평가이므로 "
            "단일 semantic pass의 과도한 하향폭을 제한함."
        )

        if guard_reason not in reason:
            row["reason"] = (
                reason + " / " + guard_reason
            ).strip(" /")

        diagnostic["adjustments"].append(
            {
                "layer_id": layer_id,
                "before_semantic": round(
                    before_semantic,
                    4,
                ),
                "semantic_result": round(
                    current_score,
                    4,
                ),
                "maximum": round(
                    maximum,
                    4,
                ),
                "max_drop": round(
                    max_drop,
                    4,
                ),
                "guarded_score": guarded_score,
            }
        )

    diagnostic["applied"] = bool(
        diagnostic["adjustments"]
    )
    diagnostic["reason"] = (
        "명시 요구 누락·오답과 major/fatal "
        "correctness error가 없는 depth-only "
        "평가에서 계층별 semantic 하향폭을 제한함."
    )

    return layer_scores, diagnostic


_PHASE6_GEMINI_LAYER_RAISE_CAPS = {
    "A": 0.50,
    "B": 0.50,
    "C": 0.75,
    "D": 0.75,
    "E": 0.25,
}


def _phase6_limit_gemini_score(
    layer_id,
    base_score,
    gemini_score,
    max_score,
    *,
    allow_full_raise=False,
):
    normalization_fallbacks: list[str] = []

    def coerce_finite_score(
        value,
        fallback,
        label,
    ):
        try:
            numeric = float(value)
        except (
            TypeError,
            ValueError,
            OverflowError,
        ):
            normalization_fallbacks.append(
                f"{label}_invalid"
            )
            return float(fallback)

        if not math.isfinite(numeric):
            normalization_fallbacks.append(
                f"{label}_non_finite"
            )
            return float(fallback)

        return numeric

    maximum = max(
        0.0,
        coerce_finite_score(
            max_score,
            0.0,
            "max_score",
        ),
    )

    base = coerce_finite_score(
        base_score,
        0.0,
        "base_score",
    )
    base = max(
        0.0,
        min(maximum, base),
    )

    raw_gemini = coerce_finite_score(
        gemini_score,
        base,
        "gemini_score",
    )
    raw_gemini = max(
        0.0,
        min(maximum, raw_gemini),
    )

    full_raise_authorized = allow_full_raise is True
    raise_cap = (
        maximum
        if full_raise_authorized
        else max(
            0.0,
            float(
                _PHASE6_GEMINI_LAYER_RAISE_CAPS.get(
                    str(layer_id),
                    0.50,
                )
            ),
        )
    )

    if raw_gemini <= base:
        effective = raw_gemini
        limited = False
    else:
        effective = min(
            raw_gemini,
            base + raise_cap,
        )
        limited = effective < raw_gemini

    return {
        "base_score": round(base, 2),
        "raw_gemini_score": round(
            raw_gemini,
            2,
        ),
        "effective_score": round(
            effective,
            2,
        ),
        "raise_cap": round(
            raise_cap,
            2,
        ),
        "raise_limited": limited,
        "full_raise_authorized": full_raise_authorized,
        "normalization_fallbacks": (
            normalization_fallbacks
        ),
    }


def _phase6_merge_gemini_feedback(grade, gemini_eval):
    if not gemini_eval or not gemini_eval.get("ok"):
        grade["gemini_semantic_evaluation"] = gemini_eval or {
            "ok": False,
            "error": "Gemini evaluation was not executed."
        }
        return grade

    parsed = gemini_eval.get("parsed") or {}

    grade["gemini_semantic_evaluation"] = {
        "ok": True,
        "model": gemini_eval.get("model"),
        "parsed": parsed,
        "raw_text": gemini_eval.get("raw_text", ""),
        "llm_request": gemini_eval.get("llm_request"),
    }

    if parsed.get("overall_comment"):
        grade["summary"] = parsed.get("overall_comment")

    if parsed.get("confidence"):
        # Gemini confidence는 "채점 판단 신뢰도"로 별도 보관한다.
        # OCR warning 등 시스템 신뢰도 low를 무조건 덮어쓰지 않는다.
        grade["gemini_confidence"] = parsed.get("confidence")

        volume = grade.get("volume_evaluation") or {}
        if not volume.get("ocr_warning"):
            grade["confidence"] = parsed.get("confidence")

    if parsed.get("improvement_advice"):
        existing = grade.get("rewrite_advice") or []
        merged = list(existing)
        for x in parsed.get("improvement_advice", []):
            if x not in merged:
                merged.append(x)
        grade["rewrite_advice"] = merged

    if parsed.get("risks"):
        existing = grade.get("weaknesses") or []
        merged = list(existing)
        for x in parsed.get("risks", []):
            if x not in merged:
                merged.append(x)
        grade["weaknesses"] = merged

    rater_comments = {
        x.get("rater_id"): x.get("comment")
        for x in parsed.get("rater_comments", [])
        if x.get("rater_id")
    }

    for r in grade.get("rater_results", []):
        rid = r.get("rater_id")
        if rid in rater_comments and rater_comments[rid]:
            r["gemini_comment"] = rater_comments[rid]
            r["perspective"] = rater_comments[rid]
            r["comment"] = rater_comments[rid]
            r["reason"] = rater_comments[rid]

    return grade


def _phase6_apply_semantic_downward_guard(
    layer_scores,
    baseline_scores,
    gemini_eval,
    scoring_model,
):
    from grading.evidence.layer_evidence_guard import (
        apply_layer_specific_evidence_guard,
        has_general_evidence_contract,
    )

    if not has_general_evidence_contract(
        gemini_eval
    ):
        return (
            _phase6_apply_coverage_semantic_downward_guard(
                layer_scores,
                baseline_scores,
                gemini_eval,
                scoring_model,
            )
        )

    return apply_layer_specific_evidence_guard(
        layer_scores,
        baseline_scores,
        gemini_eval,
        scoring_model,
        maximum_resolver=(
            _phase6_semantic_guard_maximum
        ),
    )
