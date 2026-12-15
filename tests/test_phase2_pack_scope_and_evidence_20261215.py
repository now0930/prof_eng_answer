from __future__ import annotations

import sys
from pathlib import Path

WT = Path(__file__).resolve().parents[1]
if str(WT) not in sys.path:
    sys.path.insert(0, str(WT))

from grading.evidence.cavitation_flashing_anchor_policy import (
    CAVITATION_FLASHING_TOPIC_ID,
    select_cavitation_only_scope,
)
from grading.evidence.fact_anchor_evidence_adapter import (
    evaluate_fact_anchor_requirements,
)
from grading.evidence.process_control_loop_anchor_policy import (
    PROCESS_CONTROL_LOOP_TOPIC_ID,
    evaluate_process_control_loop_evidence,
    select_process_control_loop_scope,
)
from grading.scoring.deterministic_primary_grader import grade_deterministically


def test_process_control_loop_multi_arch_scope_and_bounded_evidence() -> None:
    question = "피드백 제어, 케스케이드 제어, 피드 포워드 제어 특성과 공정 적용 방안을 설명하시오."
    scope = select_process_control_loop_scope(PROCESS_CONTROL_LOOP_TOPIC_ID, question)
    assert scope == {
        "single_loop_architecture",
        "process_loop_signal_chain",
        "cascade_structure",
        "cascade_secondary_faster",
        "cascade_disturbance_condition",
        "feedforward_principle",
        "feedforward_feedback_combination",
        "feedforward_dynamic_compensation_timing",
    }
    assert (
        select_process_control_loop_scope(
            PROCESS_CONTROL_LOOP_TOPIC_ID,
            "피드백 제어와 Ratio 제어를 비교하시오.",
        )
        is None
    )

    strong_answer = (
        "1. 피드백 제어기\n"
        "기본 공정제어 루프는 센서로 PV를 측정하고 제어기에서 SP와 비교해 CO 출력을 내보내 밸브 MV를 조작한다.\n"
        "가장 단순한 기본 루프로 오차 발생 후 보정하는 PID 제어로 발전했다.\n"
        "2. 케스케이드 제어기\n"
        "주 제어기(Primary)의 출력이 종 제어기(Secondary)의 설정값(SP)이 되는 이중 루프 구조이다.\n"
        "안쪽 루프는 바깥쪽 루프보다 시정수가 작아 빠르게 응답해야 상호작용 진동을 막고 추종성이 유지된다.\n"
        "외란을 내부 루프가 먼저 감지해 선행 보상하므로 1차 외란 억제에 유리하다.\n"
        "3. 피드 포워드 제어기\n"
        "외란을 측정해 영향 전 미리 보상하며 G_ff=-G_d/G_u 모델 기반 동적 보상(Lead-lag)과 시간 지연 시점 정렬이 필요하다.\n"
        "모델 오차와 미측정 외란 보완을 위해 피드백과 결합해 사용한다."
    )
    grade = grade_deterministically(question_text=question, answer_text=strong_answer)
    req_map = {r["requirement_id"]: r["status"] for r in grade["requirements"]}
    assert req_map["cascade_structure"] == "SATISFIED"
    assert req_map["cascade_secondary_faster"] == "SATISFIED"
    assert req_map["cascade_disturbance_condition"] == "SATISFIED"
    assert req_map["feedforward_principle"] == "SATISFIED"
    assert req_map["feedforward_feedback_combination"] == "SATISFIED"
    assert req_map["feedforward_dynamic_compensation_timing"] == "SATISFIED"

    # Cross-section mention without inner-loop link stays PARTIAL, not SATISFIED
    weak_answer = (
        "Feed back 제어기는 기본 제어기이다.\n"
        "Cascade 제어기는 2개의 중첩된 피드백 형식이며 안쪽 루프는 빠르게 구성한다.\n"
        "Feed forward 제어기는 외란을 예측하여 시간 지연을 고려해 반대 신호를 준다."
    )
    weak_eval = evaluate_fact_anchor_requirements(
        topic_ids=[PROCESS_CONTROL_LOOP_TOPIC_ID],
        question_text=question,
        answer_text=weak_answer,
    )
    weak_map = {r["requirement_id"]: r["status"] for r in weak_eval["requirements"]}
    assert evaluate_process_control_loop_evidence(
        "cascade_disturbance_condition", weak_answer, "MISSING"
    ) is None
    assert weak_map["cascade_disturbance_condition"] != "SATISFIED"
    assert weak_map["cascade_structure"] == "PARTIAL"
    assert weak_map["cascade_secondary_faster"] == "PARTIAL"


def test_electromechanical_analogy_leibniz_and_korean_mapping() -> None:
    question = "다음 전기계와 기계계의 유사 관계를 설명하시오."
    answer = (
        "전기계의 RLC 직렬회로는 전하 q 기준 L d²q/dt² + R dq/dt + (1/C)q = E(t) 이다.\n"
        "기계계 질량-스프링-댐퍼는 변위 x 기준 m d²x/dt² + D dx/dt + kx = f(t) 이다.\n"
        "전압 E는 외력 f에, 인덕턴스 L은 질량 m에, 저항 R은 댐퍼 D에, 역커패시턴스 1/C는 스프링 k에 대응된다.\n"
        "전하 q는 변위 x, 전류 i=dq/dt는 속도 dx/dt에 해당한다."
    )
    grade = grade_deterministically(question_text=question, answer_text=answer)
    req_map = {r["requirement_id"]: r["status"] for r in grade["requirements"]}
    assert req_map["second_order_system_modeling_electromechanical_analogy_anchor_03"] == "SATISFIED"

    unrelated = "단순 제어 루프는 오차를 줄이기 위해 사용한다."
    unrelated_eval = evaluate_fact_anchor_requirements(
        topic_ids=["second_order_system_modeling_electromechanical_analogy"],
        question_text=question,
        answer_text=unrelated,
    )
    assert all(r["status"] == "MISSING" for r in unrelated_eval["requirements"])


def test_pid_action_scope_and_latex_ki_misconception_guard() -> None:
    question = "PID 제어기 응답 특성과 안정성에 미치는 영향 및 개선 대책을 설명하시오."
    wrong_answer = (
        "비례, 적분, 미분 동작으로 오차를 제어한다.\n"
        "$K_i$(적분 인자)는 안정성 개선에 사용한다."
    )
    grade = grade_deterministically(question_text=question, answer_text=wrong_answer)
    req_map = {r["requirement_id"]: r["status"] for r in grade["requirements"]}
    assert {
        "pid_controller_definition",
        "p_action_effect",
        "i_action_effect",
        "d_action_effect",
        "pi_controller_common_in_process_control",
    }.issubset(req_map.keys())
    assert req_map["i_action_effect"] == "WRONG"

    rebutted = "$K_i$(적분 인자)가 안정성 개선에 사용된다고 보는 것은 오개념이며 정상상태 오차 제거용이다."
    rebutted_grade = grade_deterministically(question_text=question, answer_text=rebutted)
    assert all(r["status"] != "WRONG" for r in rebutted_grade["requirements"])


def test_cavitation_only_scope_and_korean_latex_evidence() -> None:
    cav_only_q = "제어밸브의 캐비테이션 발생 원인과 방지대책을 설명하시오."
    assert select_cavitation_only_scope(CAVITATION_FLASHING_TOPIC_ID, cav_only_q) == {
        "cavitation_classification",
        "vapor_formation_condition",
        "downstream_pressure_recovery",
        "pressure_drop_staging_prevention",
        "higher_fl_low_recovery_selection",
    }
    assert (
        select_cavitation_only_scope(
            CAVITATION_FLASHING_TOPIC_ID,
            "액체 제어밸브의 캐비테이션과 플래싱 발생 원리, 차이점 및 방지대책을 설명하시오.",
        )
        is None
    )

    cav_answer = (
        "고차압으로 유속이 빨라져 국부 압력이 포화증기압 이하(Pvc <= Pv)로 떨어지면 기포가 발생한다.\n"
        "이 기포가 하류 압력 회복부에서 P2 > Pv 조건으로 복구되며 붕괴해 소음·진동·침식을 일으킨다.\n"
        "방지대책으로 높은 FL의 저회복 밸브 선정과 다단 감압 트림 적용을 검토한다."
    )
    grade = grade_deterministically(question_text=cav_only_q, answer_text=cav_answer)
    req_map = {r["requirement_id"]: r["status"] for r in grade["requirements"]}
    assert req_map["cavitation_classification"] == "SATISFIED"
    assert req_map["vapor_formation_condition"] == "SATISFIED"
    assert req_map["downstream_pressure_recovery"] == "SATISFIED"
    assert req_map["pressure_drop_staging_prevention"] == "SATISFIED"
    assert req_map["higher_fl_low_recovery_selection"] == "SATISFIED"
