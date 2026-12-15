"""Synthetic regression tests for process_control_dead_time_causes_impact_compensation."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from grading.routing.deterministic_topic_router import (
    _ontology_anchor_alias_index,
    normalize_text,
    route_question_topics,
)
from grading.scoring.deterministic_primary_grader import grade_deterministically

ROOT = Path(__file__).resolve().parents[1]
TOPIC_ID = "process_control_dead_time_causes_impact_compensation"
BODE_TOPIC = "bode_frequency_response_stability_margin_bandwidth"
VALVE_RESPONSE_TOPIC = "control_valve_deadband_stiction_response_time_positioner_dynamic_performance"
PID_TOPIC = "pid_controller_tuning_sequence_gain_effects"
LOOP_ARCH_TOPIC = "process_control_loop_architecture_cascade_ratio_feedforward_override_split_range"

MAIN_QUESTION = (
    "공정제어시스템에서 불감시간(Dead Time)이 발생하는 원인과 제어 성능 및 안정성에 미치는 영향을 설명하고, "
    "불감시간이 큰 공정의 제어 성능 개선 방안에 대하여 설명하시오."
)
ALT_QUESTION = (
    "공정제어시스템에서 불감시간(Dead time) 발생 원인, 제어 성능에 미치는 영향, 불감시간이 큰 경우 제어 성능 개선 방향."
)
ALL_SEVEN_ANCHORS = {
    "dt_01_dead_time_definition_and_transfer_model",
    "dt_02_dead_time_generation_sources_in_control_loop",
    "dt_03_stability_phase_lag_and_performance_degradation",
    "dt_04_process_and_hardware_dead_time_reduction",
    "dt_05_smith_predictor_dead_time_compensation",
    "dt_06_advanced_control_strategies_ff_cascade_mpc",
    "dt_07_field_verification_and_robustness_boundaries",
}


def _status_map(grade: dict) -> dict[str, str]:
    return {row["requirement_id"]: row["status"] for row in grade["requirements"]}


@pytest.mark.parametrize("question", [MAIN_QUESTION, ALT_QUESTION])
def test_dead_time_causes_impact_questions_route_with_all_anchors(question: str) -> None:
    route = route_question_topics(question)
    assert route["status"] == "ROUTED"
    assert route["primary_topic_id"] == TOPIC_ID
    assert route["topic_ids"] == [TOPIC_ID]

    grade = grade_deterministically(
        question_text=question,
        answer_text="불감시간은 입력 변화 후 출력 최초 응답까지 걸리는 시간지연이다.",
        qualitative_de_mode="off",
    )
    assert grade["topic_id"] == TOPIC_ID
    assert ALL_SEVEN_ANCHORS <= set(_status_map(grade))


def test_dead_time_strong_partial_and_misconception_grades() -> None:
    strong_answer = (
        "1. 정의 및 전달함수\n"
        "불감시간(Dead Time)은 입력 변화 후 출력의 최초 응답이 시작되기까지의 순수 지연시간으로, 동적 시정수와 구분되며 전달함수 e^(-Ls)는 크기 1을 유지한 채 위상지연 -ωL을 부가한다.\n"
        "2. 발생 원인\n"
        "공정 배관 물질 수송지연(L=d/v), 계측기·분석기 샘플링 및 신호처리 지연, 제어기(PLC/DCS) 스캔 및 통신 지연, 최종제어요소(FCE) 제어밸브의 정지마찰·Deadband에서 발생한다.\n"
        "3. 제어 성능 및 안정성 영향\n"
        "추가 위상지연으로 위상여유(PM)와 이득여유(GM)가 줄어 진동·불안정이 유발되며, Tracking(추종 지연·정착시간·오버슈트 증가) 및 Regulation(외란 억제 저하)이 악화되고 L/τ 비율이 클수록 제어가 어렵다.\n"
        "4. 개선 방안 및 검증\n"
        "먼저 검출단(센서)을 조작점 가까이 이설해 거리를 단축하고, 유속 증대·포지셔너/볼륨 부스터 적용·PLC 스캔 주기 단축으로 물리적 불감시간을 줄인다.\n"
        "물리적 저감이 어려운 경우 내부 공정·지연 모델로 특성방정식에서 지연항을 제거하는 Smith Predictor를 적용하되 모델 불일치(Model Mismatch) 민감도에 유의한다.\n"
        "또한 외란을 선제 보상하는 Feedforward, 빠른 내부 루프를 두는 Cascade, MPC 및 보수적 PID 이득 감소(Detuning)를 활용하고, 유량 변동에 따른 가변 지연 L=d/v, 게인 스케줄링, 구동기 포화·변화율 제한, 계단/외란 현장 시험으로 검증한다."
    )
    strong_grade = grade_deterministically(
        question_text=MAIN_QUESTION,
        answer_text=strong_answer,
        qualitative_de_mode="off",
    )
    assert strong_grade["total_score"] >= 17.0
    assert strong_grade["verdict"] in {"PASS", "PRACTICAL_TARGET", "HIGH_SCORE"}
    rows = _status_map(strong_grade)
    assert all(rows[a] == "SATISFIED" for a in ALL_SEVEN_ANCHORS)
    assert sum(1 for v in rows.values() if v == "WRONG") == 0

    partial_answer = (
        "불감시간은 공정 수송지연 L=d/v에서 발생하며 위상여유를 줄여 불안정하게 만든다.\n"
        "개선을 위해 PID 이득을 낮추어 튜닝한다."
    )
    partial_grade = grade_deterministically(
        question_text=MAIN_QUESTION,
        answer_text=partial_answer,
        qualitative_de_mode="off",
    )
    assert partial_grade["total_score"] < 14.0
    assert _status_map(partial_grade)["dt_05_smith_predictor_dead_time_compensation"] == "MISSING"


@pytest.mark.parametrize(
    "wrong_sentence,target_anchor",
    [
        (
            "순수 불감시간 e^(-Ls)는 위상진상(+)을 만들어 안정성에 영향이 없다.",
            "dt_01_dead_time_definition_and_transfer_model",
        ),
        (
            "불감시간은 1차 시정수와 완전히 동일하므로 구분 불필요하다.",
            "dt_01_dead_time_definition_and_transfer_model",
        ),
        (
            "불감시간이 클수록 PID 비례·미분 이득을 무조건 최대로 높이면 지연 없이 항상 안정적으로 제어된다.",
            "dt_06_advanced_control_strategies_ff_cascade_mpc",
        ),
        (
            "스미스 예측기는 모델 불일치 상황에서도 오차나 불안정성이 전혀 없다.",
            "dt_05_smith_predictor_dead_time_compensation",
        ),
        (
            "설비나 배관·센서 위치 개선 없이 제어기 소프트웨어 설정만으로 물질 수송지연 L=d/v 자체를 0으로 없앨 수 있다.",
            "dt_04_process_and_hardware_dead_time_reduction",
        ),
    ],
)
def test_dead_time_misconceptions_flagged_wrong_unless_negated(
    wrong_sentence: str,
    target_anchor: str,
) -> None:
    bad_grade = grade_deterministically(
        question_text=MAIN_QUESTION,
        answer_text=wrong_sentence,
        qualitative_de_mode="off",
    )
    assert _status_map(bad_grade)[target_anchor] == "WRONG"

    safe = f"틀린 주장 예시: '{wrong_sentence}' 라고 볼 수 없다."
    safe_grade = grade_deterministically(
        question_text=MAIN_QUESTION,
        answer_text=safe,
        qualitative_de_mode="off",
    )
    assert _status_map(safe_grade)[target_anchor] != "WRONG"


def test_dead_time_preserves_bode_valve_pid_loop_and_abstain_contracts() -> None:
    assert route_question_topics(
        "공정제어계 불감시간의 영향과 현장 대책을 설명하시오."
    )["primary_topic_id"] == BODE_TOPIC
    assert route_question_topics(
        "공정제어계의 시간지연(불감시간)이 폐루프 대역폭과 안정여유에 미치는 영향 및 현장 검증 방법을 설명하시오."
    )["primary_topic_id"] == BODE_TOPIC
    assert route_question_topics(
        "제어밸브 응답시간을 dead time과 dynamic time으로 구분하여 설명하시오."
    )["primary_topic_id"] == VALVE_RESPONSE_TOPIC
    assert route_question_topics(
        "공정제어계의 불감시간을 현장 실험으로 추정하는 절차와 모델 파라미터 식별 방법을 설명하시오."
    )["status"] == "ABSTAIN"
    assert route_question_topics(
        "PID 제어기에서 P, I, D 각 동작이 제어 응답에 미치는 영향과 올바른 현장 튜닝 순서를 설명하시오."
    )["primary_topic_id"] == PID_TOPIC
    pid_action_route = route_question_topics(
        "PID 제어기의 비례, 적분, 미분 동작이 제어기 응답특성, 안정성에 미치는 영향 및 공정 제어 성능 저하 원인과 개선 대책."
    )
    assert pid_action_route["status"] == "ROUTED"
    assert pid_action_route["primary_topic_id"] == PID_TOPIC
    assert pid_action_route["source"] != "question_pack_similarity_fallback"
    assert TOPIC_ID not in pid_action_route["topic_ids"]
    assert route_question_topics(
        "Cascade 제어, Ratio 제어, Feedforward 제어의 원리와 적용 조건을 비교 설명하시오."
    )["primary_topic_id"] == LOOP_ARCH_TOPIC


def test_dead_time_anchors_have_zero_ontology_alias_collision() -> None:
    ont_idx = _ontology_anchor_alias_index()
    fa = json.loads((ROOT / "rubrics/topic_packs" / TOPIC_ID / "fact_anchor.json").read_text())
    collisions = [
        (anchor["anchor_id"], field, term)
        for anchor in fa["anchors"]
        for field in ("keywords", "core_terms")
        for term in anchor.get(field, [])
        if normalize_text(term) in ont_idx
    ]
    assert collisions == []
