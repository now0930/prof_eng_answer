from __future__ import annotations

from unittest.mock import patch

from grading.routing.deterministic_topic_router import route_question_topics
from grading.scoring.deterministic_primary_grader import (
    DeterministicPrimaryError,
    grade_deterministically,
)


PROCESS_DEAD_TIME_SHORT = "공정제어계 불감시간의 영향과 현장 대책을 설명하시오."
PROCESS_DEAD_TIME_DETAILED = (
    "공정제어계의 시간지연(불감시간)이 폐루프 대역폭과 안정여유에 "
    "미치는 영향 및 현장 검증 방법을 설명하시오."
)
VALVE_RESPONSE_QUESTION = (
    "제어밸브 응답시간을 dead time과 dynamic time으로 구분하여 설명하시오."
)
VALVE_RESPONSE_TOPIC = (
    "control_valve_deadband_stiction_response_time_positioner_dynamic_performance"
)
DEAD_TIME_TOPIC = "bode_frequency_response_stability_margin_bandwidth"


def test_process_dead_time_alias_and_detailed_contract_route_to_bode_pack():
    for question in (PROCESS_DEAD_TIME_SHORT, PROCESS_DEAD_TIME_DETAILED):
        route = route_question_topics(question)

        assert route["status"] == "ROUTED", route
        assert route["primary_topic_id"] == DEAD_TIME_TOPIC, route


def test_unowned_topic_abstains_instead_of_guessing_a_neighboring_pack():
    route = route_question_topics(
        "공정제어계의 불감시간을 현장 실험으로 추정하는 절차와 모델 파라미터 "
        "식별 방법을 설명하시오."
    )

    assert route["status"] == "ABSTAIN", route
    assert route["primary_topic_id"] is None, route
    assert route["topic_ids"] == [], route


def test_same_dead_time_question_routes_independently_of_answer_valve_mentions():
    answers = (
        "시간지연은 폐루프 대역폭과 안정여유를 제한하므로 현장 검증이 필요하다.",
        "제어밸브의 응답 지연도 공정의 불감시간에 포함해 검증하고, "
        "대역폭과 안정여유를 확인한다.",
    )

    observed_routes = []

    def observe_route(question):
        route = route_question_topics(question)
        observed_routes.append(route)
        return route

    with patch(
        "grading.scoring.deterministic_primary_grader.route_question_topics",
        side_effect=observe_route,
    ):
        for answer in answers:
            try:
                grade_deterministically(
                    question_text=PROCESS_DEAD_TIME_DETAILED,
                    answer_text=answer,
                )
            except DeterministicPrimaryError as exc:
                assert str(exc) == "deterministic score engine abstained"

    assert [route["primary_topic_id"] for route in observed_routes] == [
        DEAD_TIME_TOPIC,
        DEAD_TIME_TOPIC,
    ]


def test_valve_response_question_routes_to_valve_dynamic_performance_pack():
    route = route_question_topics(VALVE_RESPONSE_QUESTION)

    assert route["status"] == "ROUTED", route
    assert route["primary_topic_id"] == VALVE_RESPONSE_TOPIC
