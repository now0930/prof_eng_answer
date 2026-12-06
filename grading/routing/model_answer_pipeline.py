from __future__ import annotations

import json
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




def _phase10_run_semantic_router_shadow(
    question_text,
    question_demand_result,
    rule_result,
    session_dir,
):
    "Run semantic routing as a non-authoritative shadow side effect."
    try:
        from grading.routing.semantic_router_shadow import (
            SEMANTIC_ROUTER_SHADOW_FILE,
            augment_rule_candidates_for_shadow,
            semantic_route_shadow,
        )

        shadow_rule_result = (
            augment_rule_candidates_for_shadow(
                question_text=question_text,
                rule_result=rule_result,
            )
        )

        result = semantic_route_shadow(
            question_text=question_text,
            question_demand_result=question_demand_result,
            rule_result=shadow_rule_result,
        )

        if not isinstance(result, dict):
            raise TypeError(
                "semantic_route_shadow must return dict, "
                f"got {type(result).__name__}"
            )

    except Exception as error:
        result = {
            "version": "semantic_router_shadow_v1_fallback",
            "shadow": True,
            "enabled": False,
            "status": "fallback",
            "ok": False,
            "routing_mode": None,
            "candidate_topic_ids": [],
            "demand_mappings": [],
            "uncovered_demand_ids": [],
            "primary_topic_ids": [],
            "supporting_topic_ids": [],
            "reason": "",
            "error": repr(error),
            "llm_called": False,
            "routing_effect": "none",
            "score_effect": "none",
            "student_answer_used": False,
            "legacy_router_authoritative": True,
        }
        SEMANTIC_ROUTER_SHADOW_FILE = (
            "semantic_router_shadow.json"
        )

    if (
        result.get("status") != "disabled"
        and session_dir is not None
    ):
        try:
            try:
                from grading.coverage_feedback.persistence import (
                    persist_session_coverage_feedback_event,
                )
                persist_session_coverage_feedback_event(
                    session_dir,
                    result,
                    question_demand_result,
                )
            except Exception:
                pass
            _phase2_json_write(
                session_dir / SEMANTIC_ROUTER_SHADOW_FILE,
                result,
            )
        except Exception as write_error:
            print(
                "[agent] semantic router shadow persistence "
                f"failed: {write_error!r}"
            )

    if result.get("ok"):
        print(
            "[agent] semantic router shadow completed: "
            f"{result.get('routing_mode')}"
        )
    elif result.get("status") != "disabled":
        print(
            "[agent] semantic router shadow fallback: "
            f"{result.get('error')}"
        )

    return result


def _phase10_run_question_demand_shadow(
    question_text,
    session_dir,
):
    """Run demand decomposition as a non-authoritative shadow side effect."""
    try:
        from grading.routing.question_demand_shadow import (
            QUESTION_DEMAND_SHADOW_FILE,
            extract_question_demands,
        )

        result = extract_question_demands(
            question_text=question_text,
        )

        if not isinstance(result, dict):
            raise TypeError(
                "extract_question_demands must return dict, "
                f"got {type(result).__name__}"
            )

    except Exception as error:
        result = {
            "version": "question_demand_shadow_v1_fallback",
            "shadow": True,
            "enabled": False,
            "status": "fallback",
            "ok": False,
            "mode": "question_demand_decomposition_only",
            "demands": [],
            "demand_count": 0,
            "error": repr(error),
            "routing_effect": "none",
            "score_effect": "none",
            "student_answer_used": False,
            "topic_selection_performed": False,
        }
        QUESTION_DEMAND_SHADOW_FILE = (
            "question_demand_shadow.json"
        )

    # Default-OFF must be behaviorally identical to the legacy phase10:
    # no LLM call and no extra persistence side effect.
    if (
        result.get("status") != "disabled"
        and session_dir is not None
    ):
        try:
            _phase2_json_write(
                session_dir / QUESTION_DEMAND_SHADOW_FILE,
                result,
            )
        except Exception as write_error:
            print(
                "[agent] question demand shadow persistence "
                f"failed: {write_error!r}"
            )

    if result.get("ok"):
        print(
            "[agent] question demand shadow completed: "
            f"{result.get('demand_count', 0)} demands"
        )
    elif result.get("status") != "disabled":
        print(
            "[agent] question demand shadow fallback: "
            f"{result.get('error')}"
        )

    return result




def _phase10_subject_rubric_with_model_answer_reference(subject_rubric, model_answer_ref):
    import copy

    if isinstance(subject_rubric, dict):
        data = copy.deepcopy(subject_rubric)
    else:
        data = {}

    data["model_answer_reference"] = model_answer_ref
    return data


def _phase10_merge_model_answer_feedback(grade, model_answer_ref):
    if not isinstance(grade, dict):
        return grade

    grade["model_answer_reference"] = model_answer_ref

    if not isinstance(model_answer_ref, dict) or not model_answer_ref.get("matched"):
        return grade

    ref = model_answer_ref.get("primary_reference") or {}

    from grading.evidence.hybrid_demand_scope_guard import (
        project_hybrid_model_answer_feedback,
    )
    (
        feedback_ref,
        model_feedback_scope_guard,
    ) = project_hybrid_model_answer_feedback(
        model_answer_ref
    )
    if model_feedback_scope_guard.get(
        "active"
    ):
        grade[
            "hybrid_model_answer_feedback_scope_guard"
        ] = model_feedback_scope_guard
    else:
        feedback_ref = ref

    grade["model_answer_id"] = ref.get("id")
    grade["model_answer_topic_id"] = ref.get("topic_id")
    grade["model_answer_question_type"] = ref.get("question_type")

    summary = str(grade.get("summary") or "")
    title = ref.get("title") or ref.get("id")
    msg = f" 모범 답안 Bank에서는 '{title}'를 기준 답안으로 참조했으며, 동일 문장 매칭이 아니라 구조·깊이·현장 적용성 기준으로 활용했습니다."

    if "모범 답안 Bank" not in summary:
        grade["summary"] = (summary + msg).strip()

    advice = grade.get("rewrite_advice")
    if not isinstance(advice, list):
        advice = []

    expected = feedback_ref.get("expected_structure") or []
    if expected:
        tip = "모범 답안 구조 참고: " + " → ".join(str(x) for x in expected)
        if tip not in advice:
            advice.append(tip)

    field_points = feedback_ref.get("field_connection_points") or []
    if field_points:
        tip = "현장 연결 포인트 보완: " + ", ".join(str(x) for x in field_points[:8])
        if tip not in advice:
            advice.append(tip)

    low_patterns = feedback_ref.get("low_score_patterns") or []
    if low_patterns:
        tip = "피해야 할 저득점 패턴: " + " / ".join(str(x) for x in low_patterns[:3])
        if tip not in advice:
            advice.append(tip)

    grade["rewrite_advice"] = advice
    return grade

