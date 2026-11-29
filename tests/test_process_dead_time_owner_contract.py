from __future__ import annotations

import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from grading.routing.deterministic_topic_router import route_question_topics
from grading.scoring.deterministic_primary_grader import (
    DeterministicPrimaryError,
    grade_deterministically,
)


DEAD_TIME_TOPIC = "bode_frequency_response_stability_margin_bandwidth"
VALVE_RESPONSE_TOPIC = "control_valve_deadband_stiction_response_time_positioner_dynamic_performance"
VALVE_AUTHORITY_TOPIC = "control_valve_authority_rangeability_gain_installed_performance"
HELD_BODE_ANCHORS = {
    "delay_and_nonminimum_phase_limits",
    "compensator_and_field_validation",
}


def test_short_and_detailed_process_dead_time_prompts_select_bode_topic() -> None:
    questions = (
        "공정제어계 불감시간이 위상여유와 폐루프 안정성에 미치는 영향 및 검증 방법을 설명하시오.",
        (
            "공정제어계의 시간지연(불감시간)이 폐루프 대역폭과 위상여유, "
            "강인 안정성에 미치는 영향 및 현장 검증 방법을 설명하시오."
        ),
    )
    for question in questions:
        route = route_question_topics(question)
        assert route["status"] == "ROUTED", route
        assert route["primary_topic_id"] == DEAD_TIME_TOPIC, route
        assert VALVE_AUTHORITY_TOPIC not in route["topic_ids"]


def test_answer_valve_mentions_do_not_change_dead_time_owner() -> None:
    question = (
        "공정제어계의 시간지연(불감시간)이 폐루프 대역폭과 위상여유, "
        "강인 안정성에 미치는 영향 및 현장 검증 방법을 설명하시오."
    )
    answers = (
        "순수 시간지연 Gd(s)=e^(-sτ)는 크기 1이고 위상에 -ωτ를 더한다. "
        "이 추가 위상지연은 이득교차주파수에서 위상여유를 낮추며 폐루프 안정성과 "
        "달성 가능한 대역폭을 제한한다. PM=180°+∠L(jωgc)로 검토하고 Bode 및 "
        "시간응답 시험으로 확인한다.",
        "순수 시간지연 Gd(s)=e^(-sτ)는 크기 1이고 위상에 -ωτ를 더한다. "
        "이 추가 위상지연은 이득교차주파수에서 위상여유를 낮추며 폐루프 안정성과 "
        "달성 가능한 대역폭을 제한한다. 제어밸브 권한도와 스틱션은 별도 원인으로 "
        "진단한다. PM=180°+∠L(jωgc)로 검토하고 Bode 및 시간응답 시험으로 확인한다.",
    )
    grades = [
        grade_deterministically(
            question_text=question,
            answer_text=answer,
            qualitative_de_mode="off",
        )
        for answer in answers
    ]
    assert [grade["topic_id"] for grade in grades] == [
        DEAD_TIME_TOPIC,
        DEAD_TIME_TOPIC,
    ]
    for grade in grades:
        assert HELD_BODE_ANCHORS.isdisjoint(
            {row["requirement_id"] for row in grade["requirements"]}
        )


def test_process_dead_time_identification_is_not_routed_to_frequency_response() -> None:
    question = (
        "공정제어계의 불감시간을 현장 실험으로 추정하는 절차와 "
        "모델 파라미터 식별 방법을 설명하시오."
    )
    route = route_question_topics(question)
    assert route["status"] == "ABSTAIN", route
    assert route["primary_topic_id"] is None
    with pytest.raises(DeterministicPrimaryError) as error:
        grade_deterministically(question_text=question, answer_text="현장 응답을 기록한다.")
    assert error.value.failure_stage == "deterministic_topic_routing"
    assert error.value.failure_context["hold_reason"] == (
        route.get("diagnostic", {}).get("reason") or route["source"]
    )


def test_valve_dead_time_and_dynamic_time_keep_valve_topic_owner() -> None:
    route = route_question_topics(
        "제어밸브 응답시간을 dead time과 dynamic time으로 구분하여 설명하시오."
    )
    assert route["status"] == "ROUTED", route
    assert route["primary_topic_id"] == VALVE_RESPONSE_TOPIC
