from __future__ import annotations

import json
import sys
from pathlib import Path
from unittest.mock import patch


REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import bot
from grading.routing.deterministic_topic_router import route_question_topics
from grading.scoring.deterministic_primary_grader import (
    DeterministicPrimaryError,
    grade_deterministically,
)


DEAD_TIME_TOPIC = "bode_frequency_response_stability_margin_bandwidth"
VALVE_RESPONSE_TOPIC = "control_valve_deadband_stiction_response_time_positioner_dynamic_performance"
UNSUPPORTED_QUESTION = "측정 원리와 개선 대책을 설명하시오."


def test_short_and_detailed_process_dead_time_questions_route_to_bode_topic() -> None:
    questions = (
        "공정제어계 불감시간의 영향과 현장 대책을 설명하시오.",
        (
            "공정제어계의 시간지연(불감시간)이 폐루프 대역폭과 위상여유, "
            "강인 안정성에 미치는 영향 및 현장 검증 방법을 설명하시오."
        ),
    )
    for question in questions:
        route = route_question_topics(question)
        assert route["status"] == "ROUTED"
        assert route["primary_topic_id"] == DEAD_TIME_TOPIC, route
        assert "control_valve_authority_rangeability_gain_installed_performance" not in route["topic_ids"]


def test_answer_valve_mentions_do_not_change_primary_topic() -> None:
    question = (
        "공정제어계의 시간지연(불감시간)이 폐루프 대역폭과 위상여유, "
        "강인 안정성에 미치는 영향 및 현장 검증 방법을 설명하시오."
    )
    answers = (
        "시간지연은 위상여유와 달성 가능한 대역폭을 제한한다. "
        "지연을 고려해 안정여유와 시간응답을 검증한다.",
        "시간지연은 위상여유와 달성 가능한 대역폭을 제한한다. "
        "제어밸브 권한도와 스틱션은 별도 원인으로 확인하고, 안정여유와 시간응답을 검증한다.",
    )
    observed_routes = []

    def observe_route(question_text: str):
        route = route_question_topics(question_text)
        observed_routes.append(route)
        return route

    with patch(
        "grading.scoring.deterministic_primary_grader.route_question_topics",
        side_effect=observe_route,
    ):
        for answer in answers:
            try:
                grade_deterministically(
                    question_text=question,
                    answer_text=answer,
                    qualitative_de_mode="off",
                )
            except DeterministicPrimaryError as exc:
                assert str(exc) == "deterministic score engine abstained"

    assert {route["primary_topic_id"] for route in observed_routes} == {DEAD_TIME_TOPIC}


def test_valve_response_time_problem_keeps_its_existing_owner() -> None:
    question = "제어밸브 응답시간을 dead time과 dynamic time으로 구분하여 설명하시오."
    route = route_question_topics(question)
    assert route["status"] == "ROUTED"
    assert route["primary_topic_id"] == VALVE_RESPONSE_TOPIC


def test_unsupported_question_still_abstains() -> None:
    route = route_question_topics(
        "공정제어계의 불감시간을 현장 실험으로 추정하는 절차와 "
        "모델 파라미터 식별 방법을 설명하시오."
    )
    assert route["status"] == "ABSTAIN"
    assert route["primary_topic_id"] is None


def test_topic_routing_abstention_is_persisted_without_a_grade(tmp_path) -> None:
    sid = "synthetic-topic-routing-abstention"
    session_dir = tmp_path / sid
    session_dir.mkdir()
    submission = (
        f"문제: {UNSUPPORTED_QUESTION}\n"
        "답안:\n원리를 설명하고 대책을 제시한다."
    )
    with (
        patch.object(bot, "SESSIONS_DIR", tmp_path),
        patch.object(bot, "get_active_session", return_value=sid),
        patch.object(bot, "load_meta", return_value={"images": []}),
        patch.object(bot, "save_meta") as save_meta,
        patch.object(bot, "load_rubric", return_value={}),
        patch.object(
            bot,
            "run_agent_pipeline",
            side_effect=DeterministicPrimaryError(
                "deterministic topic routing abstained",
                failure_stage="deterministic_topic_routing",
            ),
        ),
        patch.object(bot, "log") as log,
        patch.object(bot, "send_message") as send_message,
    ):
        returned_sid, raw_result, parsed = bot.grade_answer(1, submission, {})
        assert bot._notify_topic_routing_abstention(1, returned_sid, raw_result)

    failure = json.loads((session_dir / "grading_failure.json").read_text(encoding="utf-8"))
    assert returned_sid == sid
    assert parsed is None
    assert raw_result == {
        "topic_routing_abstained": True,
        "failure_stage": "deterministic_topic_routing",
    }
    assert failure["session_id"] == sid
    assert failure["failure_stage"] == "deterministic_topic_routing"
    assert failure["telegram_notification"] == {"status": "sent"}
    assert save_meta.call_args.args[1]["status"] == "grading_abstained"
    assert not (session_dir / "grade.json").exists()
    send_message.assert_called_once_with(
        1,
        "문제에 맞는 채점 기준을 확정하지 못해 채점을 종료했습니다",
    )
    assert any(
        f"session={sid}" in call.args[0]
        and "failure_stage=deterministic_topic_routing" in call.args[0]
        for call in log.call_args_list
    )


def test_telegram_failure_has_a_distinct_recorded_stage(tmp_path) -> None:
    sid = "synthetic-telegram-notification-failure"
    session_dir = tmp_path / sid
    session_dir.mkdir()
    (session_dir / "grading_failure.json").write_text(
        json.dumps(
            {
                "session_id": sid,
                "failure_stage": "deterministic_topic_routing",
                "telegram_notification": {"status": "pending"},
            }
        ),
        encoding="utf-8",
    )
    with (
        patch.object(bot, "SESSIONS_DIR", tmp_path),
        patch.object(bot, "send_message", side_effect=RuntimeError("offline")),
        patch.object(bot, "log") as log,
    ):
        assert bot._notify_topic_routing_abstention(
            1,
            sid,
            {"topic_routing_abstained": True},
        )

    failure = json.loads((session_dir / "grading_failure.json").read_text(encoding="utf-8"))
    assert failure["telegram_notification"] == {
        "status": "failed",
        "failure_stage": "telegram_notification",
        "error_type": "RuntimeError",
    }
    assert "failure_stage=telegram_notification" in log.call_args.args[0]
