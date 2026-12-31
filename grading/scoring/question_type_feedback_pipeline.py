from __future__ import annotations

from grading.scoring.pipeline_io import (
    extract_question_text as _phase3_extract_question_text,
)


def _phase9_question_type_id(question_type_eval):
    # Normalize the active v2 Question Type id.
    if not isinstance(question_type_eval, dict):
        return ""

    for key in (
        "question_type",
        "primary_lens",
        "id",
    ):
        value = question_type_eval.get(key)

        if isinstance(value, dict):
            value = (
                value.get("id")
                or value.get("question_type")
                or value.get("primary_lens")
            )

        if isinstance(value, str) and value.strip():
            return value.strip()

    return ""


def _phase9_resolve_authoritative_de_question_type(
    question_type_eval,
    gemini_eval,
):
    current = (
        dict(question_type_eval)
        if isinstance(question_type_eval, dict)
        else {}
    )

    if bool(
        current.get("question_type_locked")
        or current.get("locked")
    ):
        current["d_e_owner_source"] = (
            "locked_deterministic_question_type"
        )
        return current

    valid_types = {
        "PRINCIPLE_INTERPRETATION",
        "DIAGNOSIS_ACTION",
        "COMPARE_SELECTION",
        "IMPLEMENTATION_EVALUATION",
    }

    containers = []
    if isinstance(gemini_eval, dict):
        containers.append(gemini_eval)
        parsed = gemini_eval.get("parsed")
        if isinstance(parsed, dict):
            containers.append(parsed)

    semantic_type = ""
    semantic_source = ""

    for container in containers:
        coverage = container.get(
            "question_type_coverage"
        )
        if not isinstance(coverage, dict):
            continue

        candidate = str(
            coverage.get("question_type") or ""
        ).strip()
        coverage_source = str(
            coverage.get("coverage_source") or ""
        ).strip()

        if (
            candidate in valid_types
            and coverage_source
            in {
                "semantic_grader",
                "semantic_grader_v1",
            }
        ):
            semantic_type = candidate
            semantic_source = coverage_source
            break

    if not semantic_type:
        current["d_e_owner_source"] = (
            "provisional_deterministic_question_type"
        )
        return current

    previous_type = _phase9_question_type_id(
        current
    )

    current["question_type"] = semantic_type
    current["d_e_owner_source"] = (
        "semantic_question_type_coverage"
    )
    current["d_e_owner_semantic_source"] = (
        semantic_source
    )
    current["d_e_owner_previous_question_type"] = (
        previous_type or None
    )

    return current


def _phase9_subject_rubric_with_question_type_lens(subject_rubric, question_type_eval):
    import copy

    if isinstance(subject_rubric, dict):
        data = copy.deepcopy(subject_rubric)
    else:
        data = {}

    data["question_type_evaluation"] = question_type_eval
    return data


def _phase9_merge_question_type_feedback(
    grade,
    question_type_eval,
):
    if not isinstance(grade, dict):
        return grade

    question_type_eval = (
        question_type_eval
        if isinstance(
            question_type_eval,
            dict,
        )
        else {}
    )

    grade[
        "question_type_evaluation"
    ] = question_type_eval

    primary = (
        question_type_eval.get(
            "primary_type"
        )
        or {}
    )

    qid = primary.get("id")
    qname = primary.get("name")
    lens = primary.get("c_lens")

    confidence = (
        question_type_eval.get(
            "confidence"
        )
        or "low"
    )
    status = (
        question_type_eval.get(
            "status"
        )
        or "provisional"
    )
    locked = bool(
        question_type_eval.get(
            "question_type_locked"
        )
    )
    warning = str(
        question_type_eval.get(
            "warning"
        )
        or ""
    ).strip()

    if qid and qname:
        grade["question_type"] = qid
        grade["question_type_name"] = (
            qname
        )

    grade[
        "question_type_confidence"
    ] = confidence
    grade[
        "question_type_status"
    ] = status
    grade[
        "question_type_locked"
    ] = locked
    grade[
        "question_type_source"
    ] = question_type_eval.get(
        "source",
        "unknown",
    )

    if warning:
        grade[
            "question_type_warning"
        ] = warning
    else:
        grade.pop(
            "question_type_warning",
            None,
        )

    summary = str(
        grade.get("summary")
        or ""
    )

    message = (
        f" 문제 유형은 {qid}({qname})로 판단하고, "
        "C항목은 해당 유형의 Fact 설명 렌즈로 "
        "평가했습니다."
    )

    if qid and "문제 유형은" not in summary:
        summary = (
            summary
            + message
        ).strip()

    if (
        warning
        and warning not in summary
    ):
        summary = (
            summary
            + " "
            + warning
        ).strip()

    grade["summary"] = summary

    advice = grade.get(
        "rewrite_advice"
    )

    if not isinstance(advice, list):
        advice = []

    if lens:
        tip = (
            f"C항목 보완: {qname} 유형에서는 "
            f"'{lens}'를 충족하도록 답안을 "
            "전개하세요."
        )

        if tip not in advice:
            advice.append(tip)

    common_tip = (
        "D/E항목: 문제 유형과 명시 Question Demand 범위 안에서 "
        "연결성, 공학적 판단, 검증 가능성을 보강하세요."
    )

    if common_tip not in advice:
        advice.append(common_tip)

    grade["rewrite_advice"] = advice

    return grade


def _phase9_question_has_explicit_field_extension(
    input_text,
):
    try:
        question_text = _phase3_extract_question_text(
            input_text
        )
    except Exception:
        # Preserve the Phase2 recovery contract: a question extraction
        # failure must not abort post-processing or public feedback.
        question_text = str(input_text or "")
    normalized_question = str(
        question_text or ""
    ).lower()

    explicit_field_terms = (
        "비용",
        "경제성",
        "경제",
        "선정",
        "비교",
        "설치",
        "운전",
        "유지보수",
        "현장",
        "적용 조건",
        "적용성",
        "trade-off",
        "tradeoff",
        "대안",
    )

    return any(
        token.lower() in normalized_question
        for token in explicit_field_terms
    )


def _phase9_reconcile_principle_semantic_d_score(
    layer_scores,
    question_type_eval,
    input_text,
):
    if not isinstance(layer_scores, list):
        return layer_scores

    if (
        _phase9_question_type_id(question_type_eval)
        != "PRINCIPLE_INTERPRETATION"
    ):
        return layer_scores

    if _phase9_question_has_explicit_field_extension(
        input_text
    ):
        return layer_scores

    out = []

    for raw_row in layer_scores:
        if not isinstance(raw_row, dict):
            out.append(raw_row)
            continue

        row = dict(raw_row)

        if str(row.get("layer_id") or "") != "D":
            out.append(row)
            continue

        if row.get("gemini_adjustment_limited") is not True:
            out.append(row)
            continue

        reason = str(row.get("reason") or "")
        if (
            "해당 단계의 명확한 서술 근거가 부족함"
            not in reason
        ):
            out.append(row)
            continue

        try:
            current = float(row.get("score") or 0.0)
            raw_semantic = float(
                row.get("gemini_semantic_raw_score")
            )
            maximum = float(row.get("max") or 6.0)
        except (
            TypeError,
            ValueError,
            OverflowError,
        ):
            out.append(row)
            continue

        raw_semantic = max(
            0.0,
            min(maximum, raw_semantic),
        )

        if raw_semantic <= current:
            out.append(row)
            continue

        row[
            "score_before_type_aware_d_reconciliation"
        ] = round(current, 3)
        row[
            "legacy_gemini_semantic_limited_score"
        ] = row.get("gemini_semantic_score")
        row[
            "legacy_gemini_adjustment_limited"
        ] = True
        row[
            "type_aware_d_reconciliation_applied"
        ] = True
        row[
            "type_aware_d_reconciliation_policy"
        ] = (
            "PRINCIPLE_INTERPRETATION uses the in-scope "
            "semantic D score without the generic unasked "
            "field-stage baseline raise limit; downstream "
            "Fact dependency caps remain authoritative."
        )

        reconciled = round(raw_semantic, 2)
        row["score"] = reconciled
        row["gemini_semantic_score"] = reconciled
        row["gemini_adjustment_limited"] = False

        gemini_reason = str(
            row.get("gemini_reason") or ""
        ).strip()

        prefix = (
            f"Gemini 의미 평가: {gemini_reason} / "
            if gemini_reason
            else ""
        )
        row["reason"] = (
            prefix
            + "원리·해석형 D: 명시 Question Demand 범위 "
              "안의 공학적 판단 근거에는 비요구 현장 적용 "
              "단계의 generic baseline 상향 제한을 적용하지 "
              "않음. 후속 Fact dependency cap은 유지함."
        )

        out.append(row)

    return out


def _phase9_project_generic_public_feedback_to_question_demand(
    grade,
    input_text,
    question_type_id,
):
    # GENERIC_PUBLIC_FEEDBACK_QUESTION_DEMAND_PROJECTION_V1
    # This projection owns only user-facing feedback strings.
    # It must not alter scores, difficulty, or internal audit trails.
    if not isinstance(grade, dict):
        return grade

    try:
        question_text = _phase3_extract_question_text(
            input_text
        )
    except Exception:
        question_text = str(input_text or "")

    question = str(question_text or "").casefold()

    explicit_cost = any(
        token in question
        for token in (
            "비용",
            "경제성",
            "경제",
            "투자비",
            "운영비",
            "유지보수",
            "정비",
            "기존 설비",
            "legacy",
            "life cycle",
            "lifecycle",
        )
    )

    explicit_field = any(
        token in question
        for token in (
            "현장",
            "설치",
            "운전",
            "실무",
            "적용",
            "설비",
            "유지보수",
            "정비",
        )
    )

    explicit_tradeoff = any(
        token in question
        for token in (
            "비교",
            "선정",
            "대안",
            "장단점",
            "trade-off",
            "tradeoff",
        )
    ) or str(question_type_id or "") in {
        "COMPARE",
        "COMPARE_SELECTION",
    }

    universal_tokens = (
        "모든 문제 유형에서",
        "현장 적용·설계 판단·제언 순서로",
        "현장 적용/설계 판단/제언",
    )

    cost_tokens = (
        "비용, 시간, 적용 가능성, 기존 설비 영향",
        "비용·유지보수·기존 설비",
        "비용·유지보수 영향",
        "Cost-Benefit",
        "비용 대비 성능",
        "비용 대비 정밀도",
    )

    field_tokens = (
        "현장 적용성, 제언, 기술사적 판단 제시",
        "현장 설치 기준",
        "실제 현장에서",
        "현장 문제 해결",
        "FIELD_APPLICATION 보완:",
        "FIELD_APPLICATION 고득점 조건:",
    )

    tradeoff_tokens = (
        "현장 조건, 대안별 trade-off",
        "현장 조건, 대안 비교",
        "대안별 trade-off",
        "대안 비교",
    )

    def keep(value):
        message = str(value or "").strip()

        if not message:
            return False

        if any(
            token in message
            for token in universal_tokens
        ):
            return False

        if (
            not explicit_cost
            and any(
                token in message
                for token in cost_tokens
            )
        ):
            return False

        if (
            not explicit_field
            and any(
                token in message
                for token in field_tokens
            )
        ):
            return False

        if (
            not explicit_tradeoff
            and any(
                token in message
                for token in tradeoff_tokens
            )
        ):
            return False

        return True

    for key in (
        "rewrite_advice",
        "improvement_points",
        "next_practice_focus",
        "weaknesses",
    ):
        value = grade.get(key)

        if isinstance(value, list):
            grade[key] = [
                item
                for item in value
                if keep(item)
            ]

    grade["public_feedback_question_demand_projection"] = {
        "version": "generic_public_feedback_question_demand_projection_v1",
        "question_type": question_type_id or None,
        "explicit_cost_or_lifecycle_demand": explicit_cost,
        "explicit_field_demand": explicit_field,
        "explicit_tradeoff_demand": explicit_tradeoff,
        "score_axis_changed": False,
        "difficulty_axis_changed": False,
    }

    return grade


def _phase9_apply_rater_public_feedback_boundary(
    grade,
    input_text,
    question_type_id,
):
    # RATER_PUBLIC_FEEDBACK_BOUNDARY_V1
    # Professor / Professional Engineer / Executive remain internal
    # scoring/audit perspectives. They are not independent public
    # Question-Demand owners.
    if not isinstance(grade, dict):
        return grade

    rater_results = grade.get("rater_results")
    internal_rater_ids = []

    if isinstance(rater_results, list):
        for row in rater_results:
            if not isinstance(row, dict):
                continue

            rid = (
                row.get("rater_id")
                or row.get("id")
                or row.get("rater_name")
                or row.get("name")
            )

            if rid is not None:
                value = str(rid).strip()

                if value and value not in internal_rater_ids:
                    internal_rater_ids.append(value)

    persona_tokens = (
        "교수 관점",
        "교수 채점자",
        "기술사 관점",
        "기술사 채점자",
        "임원 관점",
        "임원 채점자",
        "professor perspective",
        "professional engineer perspective",
        "executive perspective",
    )

    def is_persona_owned_public_message(value):
        message = str(value or "").strip().casefold()

        if not message:
            return False

        return any(
            token.casefold() in message
            for token in persona_tokens
        )

    removed = {}

    for key in (
        "rewrite_advice",
        "improvement_points",
        "next_practice_focus",
        "weaknesses",
    ):
        value = grade.get(key)

        if not isinstance(value, list):
            continue

        kept = []
        removed_items = []

        for item in value:
            if is_persona_owned_public_message(item):
                removed_items.append(item)
            else:
                kept.append(item)

        grade[key] = kept

        if removed_items:
            removed[key] = len(removed_items)

    # Keep the public rater summary neutral. Detailed perspective strings
    # remain in rater_results / rater_weighted_evaluation for audit.
    if isinstance(rater_results, list) and rater_results:
        grade["rater_summary"] = (
            "Professor·Professional Engineer·Executive 관점은 "
            "내부 채점·감사에 사용하며, 사용자 보완 요구는 "
            "Question Type과 명시 Question Demand 범위만 따릅니다."
        )

    grade["rater_public_feedback_boundary"] = {
        "version": "rater_public_feedback_boundary_v1",
        "question_type": question_type_id or None,
        "internal_rater_ids": internal_rater_ids,
        "rater_results_internal_diagnostic_only": True,
        "rater_weighted_evaluation_internal_diagnostic_only": True,
        "public_feedback_owner": (
            "question_type_and_explicit_question_demand"
        ),
        "persona_owned_public_messages_removed": removed,
        "rater_results_preserved": True,
        "score_axis_changed": False,
        "difficulty_axis_changed": False,
    }

    return grade


def _phase9_apply_type_aware_de_feedback_policy(
    grade,
    question_type_eval,
    input_text,
):
    # Remove universal field-solution requirements from PRINCIPLE feedback.
    if not isinstance(grade, dict):
        return grade

    qid = _phase9_question_type_id(
        question_type_eval
    )

    neutral_common_rule = (
        "D/E는 문제 유형과 명시 Question Demand "
        "범위 안에서 연결성·공학적 판단을 평가한다."
    )

    qte = grade.get("question_type_evaluation")
    if isinstance(qte, dict):
        qte = dict(qte)
        qte["common_D_E_rule"] = neutral_common_rule
        grade["question_type_evaluation"] = qte

    grade["d_e_question_type_policy"] = {
        "version": "de_question_type_policy_v1",
        "question_type": qid or None,
        "common_rule": neutral_common_rule,
        "difficulty_axis_changed": False,
    }

    grade = (
        _phase9_project_generic_public_feedback_to_question_demand(
            grade=grade,
            input_text=input_text,
            question_type_id=qid,
        )
    )
    grade = (
        _phase9_apply_rater_public_feedback_boundary(
            grade=grade,
            input_text=input_text,
            question_type_id=qid,
        )
    )

    field_explicit = (
        _phase9_question_has_explicit_field_extension(
            input_text
        )
    )

    if qid != "PRINCIPLE_INTERPRETATION":
        grade["d_e_question_type_policy"].update({
            "field_extension_explicitly_requested": (
                field_explicit
            ),
            "unasked_field_extension_is_mandatory": False,
        })
        return grade

    always_remove = (
        "모든 문제 유형에서",
        "현장 적용·설계 판단·제언 순서로",
        "대책은 비용, 시간, 적용 가능성, "
        "기존 설비 영향, 운전 리스크까지",
        "현장 적용·제언은 비용, 시간, "
        "적용 가능성, 기존 설비 영향, "
        "운전 리스크까지",
    )
    conditional_remove = (
        "Cost-Benefit",
        "비용 대비 성능",
        "현장 조건, 대안별 trade-off",
        "현장 조건, 대안 비교",
        "설치 시 발생 가능한",
        "현장 설치 기준",
        "실제 현장에서",
        "편심 하중",
        "환경 노이즈",
        "비용 대비 정밀도",
        "최적의 솔루션",
        "현장 문제 해결",
        "FIELD_APPLICATION 보완:",
        "FIELD_APPLICATION 고득점 조건:",
    )

    def keep_message(value):
        message = str(value or "").strip()

        if not message:
            return False

        if any(
            token in message
            for token in always_remove
        ):
            return False

        if (
            not field_explicit
            and any(
                token in message
                for token in conditional_remove
            )
        ):
            return False

        return True

    advice = grade.get("rewrite_advice")
    if isinstance(advice, list):
        filtered = [
            item
            for item in advice
            if keep_message(item)
        ]
    else:
        filtered = []

    principle_advice = (
        "원리·해석형 D/E: 원리→수식·변수 의미"
        "→결과 해석을 문제 요구와 연결하고, "
        "설계·현장 판단은 명시 요구 또는 답안의 "
        "직접 근거가 있을 때만 확장하세요."
    )

    if principle_advice not in filtered:
        filtered.append(principle_advice)

    grade["rewrite_advice"] = filtered

    improvement_points = grade.get(
        "improvement_points"
    )
    if isinstance(improvement_points, list):
        grade["improvement_points"] = [
            item
            for item in improvement_points
            if keep_message(item)
        ]

    breakdown = grade.get("breakdown")
    if isinstance(breakdown, list):
        for row in breakdown:
            if (
                isinstance(row, dict)
                and str(row.get("layer_id") or "")
                == "D"
            ):
                old_item = str(row.get("item") or "")
                if (
                    old_item
                    == "D. 현장 적용·설계 판단·제언"
                ):
                    row.setdefault(
                        "legacy_item",
                        old_item,
                    )
                    row["item"] = (
                        "D. 공학적 판단·조건·검증"
                    )

    focus = grade.get("next_practice_focus")
    if isinstance(focus, list):
        focus = [
            item
            for item in focus
            if str(item or "").strip()
            != "현장 적용성, 제언, 기술사적 판단 제시"
        ]
    else:
        focus = []

    principle_focus = (
        "원리·수식·변수 의미·결과 해석의 연결"
    )

    if principle_focus not in focus:
        focus.append(principle_focus)

    grade["next_practice_focus"] = focus

    originality_score = grade.get(
        "originality_score"
    )

    try:
        originality_score = float(
            originality_score
        )
    except (TypeError, ValueError):
        originality_score = None

    weaknesses = grade.get("weaknesses")
    if isinstance(weaknesses, list):
        cleaned_weaknesses = []

        for item in weaknesses:
            item_text = str(item or "")
            generic_zero_bonus = (
                originality_score == 0.0
                and "독창성/기술사적 판단성 부족"
                in item_text
                and any(
                    token in item_text
                    for token in (
                        "현장 조건",
                        "대안 비교",
                        "우선순위",
                        "검증 기준",
                    )
                )
                and not field_explicit
            )

            if generic_zero_bonus:
                continue

            cleaned_weaknesses.append(item)

        grade["weaknesses"] = cleaned_weaknesses

    grade["d_e_question_type_policy"].update({
        "field_extension_explicitly_requested": (
            field_explicit
        ),
        "principle_e_required_links": [
            "background_to_problem",
            "problem_to_fact",
        ],
        "principle_e_diagnostic_only_links": [
            "fact_to_solution",
            "solution_to_problem",
        ],
        "unasked_field_extension_is_mandatory": False,
    })

    return grade
