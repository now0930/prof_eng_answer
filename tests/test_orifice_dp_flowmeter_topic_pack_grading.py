"""Synthetic regression tests for orifice_dp_flowmeter_principle_system_accuracy_field_application."""

from __future__ import annotations

import pytest

from grading.routing.deterministic_topic_router import route_question_topics
from grading.scoring.deterministic_primary_grader import grade_deterministically

TOPIC_ID = "orifice_dp_flowmeter_principle_system_accuracy_field_application"
FLOW_TOPIC = "flow_measurement_meter_principles_velocity_selection"
LEVEL_TOPIC = (
    "differential_pressure_level_measurement_density_compensation_"
    "wet_leg_dry_leg_remote_seal_error"
)

FULL_QUESTION = (
    "오리피스 차압 유량계의 기본원리와 계측시스템 구성, "
    "물성·설치조건·운전범위가 측정 정확도에 미치는 영향 및 현장 적용 시 확인 사항을 설명하시오."
)
COMPACT_QUESTION = (
    "오리피스 차압 유량계 기본원리, 계측시스템 구성, "
    "물성/설치조건/운전범위 측정 정확도에 미치는 영향, 현장 적용 시 확인 사항"
)

ALL_SEVEN_ANCHORS = {
    "odp_01_bernoulli_continuity_square_root_principle",
    "odp_02_measurement_system_architecture_signal_chain",
    "odp_03_fluid_properties_density_viscosity_compensation",
    "odp_04_installation_straight_run_geometry_orientation",
    "odp_05_operating_range_turndown_low_flow_error",
    "odp_06_field_impulse_line_diagnostics_zero_check",
    "odp_07_error_classification_and_sis_sil_boundary",
}


def _status_map(grade: dict) -> dict[str, str]:
    return {row["requirement_id"]: row["status"] for row in grade["requirements"]}


@pytest.mark.parametrize("question", [FULL_QUESTION, COMPACT_QUESTION])
def test_orifice_dp_questions_route_with_seven_anchor_contract(question: str) -> None:
    route = route_question_topics(question)
    assert route["status"] == "ROUTED"
    assert route["primary_topic_id"] == TOPIC_ID
    assert route["topic_ids"] == [TOPIC_ID]

    grade = grade_deterministically(
        question_text=question,
        answer_text="오리피스판 전후의 차압으로 유량을 측정한다.",
        qualitative_de_mode="off",
    )
    assert grade["topic_id"] == TOPIC_ID
    assert set(_status_map(grade)) == ALL_SEVEN_ANCHORS


@pytest.mark.parametrize(
    "nearby_question,expected_topic_id",
    [
        (
            "유량계의 종류별 측정원리와 적용조건을 비교하시오.",
            FLOW_TOPIC,
        ),
        (
            "차압식 유량계와 층류식 유량계에서 차압과 유량의 관계를 비교하고 적용 조건을 설명하시오.",
            FLOW_TOPIC,
        ),
        (
            "오리피스, 노즐, 벤투리 차압식 유량계의 구성상 차이와 환산 시 고려사항을 설명하시오.",
            FLOW_TOPIC,
        ),
        (
            "차압식 유량계의 원리와 유량 환산 시 적용조건을 설명하시오.",
            FLOW_TOPIC,
        ),
        (
            "차압식 액위계의 원리와 밀도 보정 방법을 설명하시오.",
            LEVEL_TOPIC,
        ),
    ],
)
def test_nearby_flow_and_dp_level_routing_remains_isolated(
    nearby_question: str,
    expected_topic_id: str,
) -> None:
    route = route_question_topics(nearby_question)
    assert route["primary_topic_id"] == expected_topic_id
    assert TOPIC_ID not in route["topic_ids"]


def test_dp_impulse_blockage_diagnostic_stays_unresolved_and_isolated() -> None:
    question = "차압식 유량계에서 도압관 막힘으로 발생하는 이상 및 진단 방법을 설명하라."
    route = route_question_topics(question)
    assert route["primary_topic_id"] == FLOW_TOPIC
    assert TOPIC_ID not in route["topic_ids"]

    grade = grade_deterministically(
        question_text=question,
        answer_text="도압관이 막히면 압력 전달 지연과 영점 편향이 발생한다.",
        qualitative_de_mode="off",
    )
    assert grade["topic_id"] == FLOW_TOPIC
    assert grade["question_scope_evaluation"]["resolved"] is False
    assert grade["verdict"] == "REVIEW_REQUIRED"


def test_clean_synthetic_answer_satisfies_all_seven_anchors_and_beats_flawed_echo() -> None:
    clean_answer = (
        "1. 기본원리와 계측시스템 구성\n"
        "오리피스 차압식 유량계는 배관 내에 오리피스판을 설치해 유로를 축소하고, "
        "연속방정식(Q=Av)과 베르누이 원리에 따라 vena contracta 부근에서 유속이 증가하며 정압이 감소할 때 생기는 차압으로 유량을 간접 측정한다. "
        "유량과 차압은 대략 ΔP ∝ Q² 관계이므로 선형 유량 지시를 위해 차압 신호에 제곱근 연산이 필요하다.\n"
        "계측시스템은 오리피스판, 상·하류 압력 탭, 도압관(impulse line) 및 매니폴드, 차압전송기, 신호처리기와 DCS로 구성된다. "
        "차압전송기에서 전기신호(4–20 mA)로 변환하고, 제곱근 연산은 전송기 또는 DCS 중 한 곳에서만 적용한다.\n"
        "2. 물성과 설치조건 영향\n"
        "유체의 밀도와 점도 변화는 Reynolds수와 유량계수(Cd) 및 차압-유량 환산에 영향을 준다. "
        "공정 온도·압력 변화로 밀도가 변동하면 온도·압력 보정(밀도 보상)이 필요하다. "
        "상류 엘보·밸브 등은 유속 분포를 교란하므로 직관 길이는 β비와 설치 조건 및 ISO 5167 같은 계기 기준에 따라 결정한다. "
        "현장에서는 오리피스판의 설치 방향, 동심도, 상류 모서리 마모와 압력 탭 위치를 확인한다.\n"
        "3. 운전범위와 현장 적용 확인\n"
        "유량이 절반(1/2)으로 줄면 차압은 약 1/4이 되므로 저유량 영역에서는 신호 대 잡음비(SNR)가 급감하고 영점 오차 영향이 커진다. "
        "따라서 최소·최대 유량 조건에 맞춰 차압전송기 범위(span)를 선정하고 제한적인 turndown을 검토한다. "
        "현장에서는 도압관(impulse line) 막힘, 누설, 기포, 응축액이 측정 편향이나 응답 지연을 일으키므로 정기 점검과 영점 확인을 수행한다.\n"
        "4. 측정 오차 구분과 SIL 검증 경계\n"
        "반복 측정은 무작위 오차 평가에는 유효하지만 계통 오차를 제거하지 못하므로 주기적 교정과 점검이 필요하다. "
        "또한 SIL 적용 여부는 교정·점검 주기 단축만으로 결정하지 않으며, 안전계장기능(SIF) 전체 요구사항과 proof-test 기준에 따라 검증한다.\n"
    )
    flawed_echo_answer = (
        "오리피스 차압 유량계 기본원리, 계측시스템 구성\n"
        "물성, 설치조건, 운전범위가 측정 정확도에 미치는 영향 및 현장 적용 확인 사항\n"
        "유량이 흐르면 오리피스에서 압력 차이가 발생한다.\n"
        "곡선부 이후 3~5D의 직선부 필요하므로 짧게 설치한다.\n"
        "반복 측정을 하면 정밀도가 올라가며, 교정 주기 단축으로 SIL 등급 만족이 가능하다.\n"
    )

    clean_grade = grade_deterministically(
        question_text=COMPACT_QUESTION,
        answer_text=clean_answer,
        qualitative_de_mode="off",
    )
    flawed_grade = grade_deterministically(
        question_text=COMPACT_QUESTION,
        answer_text=flawed_echo_answer,
        qualitative_de_mode="off",
    )

    assert clean_grade["topic_id"] == TOPIC_ID
    assert _status_map(clean_grade) == {aid: "SATISFIED" for aid in ALL_SEVEN_ANCHORS}

    flawed_statuses = _status_map(flawed_grade)
    assert flawed_statuses["odp_04_installation_straight_run_geometry_orientation"] == "WRONG"
    assert flawed_statuses["odp_07_error_classification_and_sis_sil_boundary"] == "WRONG"
    assert flawed_statuses["odp_01_bernoulli_continuity_square_root_principle"] == "MISSING"
    assert flawed_statuses["odp_05_operating_range_turndown_low_flow_error"] == "MISSING"
    assert clean_grade["total_score"] > flawed_grade["total_score"]


@pytest.mark.parametrize(
    "claim,expected_anchor",
    [
        (
            "오리피스 차압 유량계는 유량이 차압에 선형 비례하므로 제곱근 연산이 불필요하다.",
            "odp_01_bernoulli_continuity_square_root_principle",
        ),
        (
            "곡선부 이후 3~5D의 직선부 필요하므로 모든 배관에 동일하게 적용한다.",
            "odp_04_installation_straight_run_geometry_orientation",
        ),
        (
            "유량이 절반이 되면 차압도 절반만 줄어 저유량 정밀도 저하 없다.",
            "odp_05_operating_range_turndown_low_flow_error",
        ),
        (
            "반복 측정만으로 계통 오차를 제거할 수 있다.",
            "odp_07_error_classification_and_sis_sil_boundary",
        ),
        (
            "교정 주기 단축으로 SIL 등급 만족이 보장된다.",
            "odp_07_error_classification_and_sis_sil_boundary",
        ),
        (
            "유체 밀도와 온도·압력 변화는 차압 유량 측정 정확도에 영향이 없다.",
            "odp_03_fluid_properties_density_viscosity_compensation",
        ),
    ],
)
def test_odp_misconceptions_marked_wrong_with_spans(
    claim: str,
    expected_anchor: str,
) -> None:
    grade = grade_deterministically(
        question_text=FULL_QUESTION,
        answer_text=claim,
        qualitative_de_mode="off",
    )
    assert grade["topic_id"] == TOPIC_ID
    statuses = _status_map(grade)
    assert statuses[expected_anchor] == "WRONG"
    row = next(r for r in grade["requirements"] if r["requirement_id"] == expected_anchor)
    assert row["source_span"] is not None


def test_quoted_or_negated_misconceptions_are_not_marked_wrong() -> None:
    answer = (
        "'곡선부 이후 3~5D의 직선부 필요'라는 표현은 잘못된 주장으로, 상류 엘보·밸브 교란 완화를 위한 직관 길이는 "
        "β비와 설치 조건 및 ISO 5167 계기 기준에 따라 정해야 하며 오리피스 방향·동심도·모서리·압력 탭 위치를 확인한다.\n"
        "반복 측정은 무작위 오차 평가에는 유효하나 계통 오차를 제거하지 못한다.\n"
        "SIL 적용 여부는 교정 주기 단축만으로 결정하지 않으며, 전체 SIF 요구사항과 proof-test 기준에 따라 검증한다.\n"
        "유량이 절반이면 차압이 1/4이 되므로 저유량 SNR과 영점 오차를 고려하고 최소·최대 유량 기준 전송기 범위(span)와 turndown을 검토한다.\n"
        "유체 밀도·점도 변화가 유량계수에 영향을 주므로 온도·압력 보정이 필요하다."
    )
    grade = grade_deterministically(
        question_text=FULL_QUESTION,
        answer_text=answer,
        qualitative_de_mode="off",
    )
    statuses = _status_map(grade)
    assert statuses["odp_03_fluid_properties_density_viscosity_compensation"] == "SATISFIED"
    assert statuses["odp_04_installation_straight_run_geometry_orientation"] == "SATISFIED"
    assert statuses["odp_05_operating_range_turndown_low_flow_error"] == "SATISFIED"
    assert statuses["odp_07_error_classification_and_sis_sil_boundary"] == "SATISFIED"
