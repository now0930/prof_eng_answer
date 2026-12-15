from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from grading.evidence.fact_anchor_evidence_adapter import evaluate_fact_anchor_requirements
from grading.routing.deterministic_topic_router import route_question_topics
from grading.scoring.deterministic_primary_grader import grade_deterministically
from grading.scoring.grade_submission_normalizer import normalize_grade_submission


def test_boundary_prevents_mid_answer_absorption_across_intro_headings() -> None:
    submission = (
        "문제 1: 2차 지연시스템의 응답 특성을 감쇠비에 따라 구분하고 비교 설명.\n"
        "#### 1. 배경:\n"
        "2차 시스템은 물리 현상을 모델링하는 기본 모델이다.\n\n"
        "#### 2. 본문:\n"
        "부족감쇠와 임계감쇠를 비교한다."
    )
    res = normalize_grade_submission(submission)
    boundary = res["question_answer_boundary"]
    assert boundary["question_answer_separated"] is True
    assert boundary["manual_review_required"] is False
    assert res["question_text"] == "2차 지연시스템의 응답 특성을 감쇠비에 따라 구분하고 비교 설명."
    assert res["answer_text"].startswith("#### 1. 배경:")
    assert "#### 2. 본문:" in res["answer_text"]


def test_boundary_markdown_question_heading_followed_by_numbered_definition() -> None:
    submission = (
        "### 문제 1: 2차 표준형 시스템의 감쇠비별 응답 특성 비교 및 제어 기준\n"
        "#### 1. 2차 표준형 시스템의 수학적 정의\n"
        "특성방정식은 s^2 + 2ζωn s + ωn^2 = 0 이다.\n\n"
        "#### 2. 감쇠비별 분류\n"
        "부족감쇠와 과감쇠를 구분한다."
    )
    res = normalize_grade_submission(submission)
    boundary = res["question_answer_boundary"]
    assert boundary["question_answer_separated"] is True
    assert res["question_text"] == "2차 표준형 시스템의 감쇠비별 응답 특성 비교 및 제어 기준"
    assert res["answer_text"].startswith("#### 1. 2차 표준형 시스템의 수학적 정의")


def test_boundary_inline_collapsed_question_and_intro() -> None:
    submission = (
        "문제 1 액체 제어밸브의 캐비테이션과 플래싱 원리, 차이점 및 방지대책을 "
        "기술하시오.   서론: 국부 압력 저하로 기포가 형성될 수 있다."
    )
    res = normalize_grade_submission(submission)
    boundary = res["question_answer_boundary"]
    assert boundary["question_answer_separated"] is True
    assert boundary["status"] == "inline_question_sentence_body_marker"
    assert res["question_text"].endswith("기술하시오.")
    assert res["answer_text"].startswith("서론:")


def test_boundary_standalone_marker_with_unnumbered_intro_heading() -> None:
    submission = (
        "문제\n"
        "열전대 냉접점 보상 원리와 적용 방법을 설명하시오\n"
        "배경\n"
        "공정 온도 측정에서 기준접점 온도가 변하면 보상 오차가 발생한다.\n"
        "본론\n"
        "1. 제벡 효과\n"
        "이종 금속 접합부 온도차에 비례하는 기전력이 발생한다."
    )
    res = normalize_grade_submission(submission)
    boundary = res["question_answer_boundary"]
    assert boundary["question_answer_separated"] is True
    assert boundary["status"] == "standalone_question_marker_body_heading"
    assert res["question_text"] == "열전대 냉접점 보상 원리와 적용 방법을 설명하시오"
    assert res["answer_text"].startswith("배경")


def test_boundary_short_title_before_intro_vs_questionless_fail_closed() -> None:
    with_title = (
        "공정제어시스템의 불감시간(Dead Time)\n"
        "1. 개요\n"
        "불감시간은 입력 변화 후 초기 응답이 나타날 때까지의 시간 지연이다."
    )
    res_title = normalize_grade_submission(with_title)
    assert res_title["question_answer_boundary"]["question_answer_separated"] is True
    assert res_title["question_answer_boundary"]["status"] == "leading_question_scope_body_heading"
    assert res_title["question_text"] == "공정제어시스템의 불감시간(Dead Time)"
    assert res_title["answer_text"].startswith("1. 개요")

    without_question = (
        "1. 개요\n"
        "공정제어는 외란 억제와 목표값 추종을 목적으로 한다.\n"
        "2. 비교\n"
        "피드백 제어와 피드포워드 제어를 조합한다."
    )
    res_no_q = normalize_grade_submission(without_question)
    assert res_no_q["question_answer_boundary"]["manual_review_required"] is True
    assert res_no_q["question_answer_boundary"]["status"] == "unknown_answer_only"


def test_cv_aliases_and_granular_definition_scope() -> None:
    for q in ("Cv(Valve Flow Coefficient)를 설명하시오.", "밸브 계수(Cv)를 설명하시오."):
        route = route_question_topics(q)
        assert route["status"] == "ROUTED", route
        assert route["topic_ids"] == ["control_valve_sizing_cv_kv_reynolds_liquid_selection"]

    fa_cv = evaluate_fact_anchor_requirements(
        topic_ids=["control_valve_sizing_cv_kv_reynolds_liquid_selection"],
        question_text="Cv(Valve Flow Coefficient)를 설명하시오.",
        answer_text="Cv는 60°F 물에서 1 psi 차압 시 통과하는 미국 갤런 유량으로 정의된다.",
    )
    assert fa_cv["question_contract_selections"][0]["reason"] == "cv_definition_granular_scope"
    req_ids = {row["requirement_id"] for row in fa_cv["requirements"]}
    assert req_ids == {
        "cv_flow_capacity_physical_meaning",
        "cv_reference_definition_us_units",
        "basic_nonchoked_liquid_flow_relation",
        "required_vs_rated_coefficient",
    }

    fa_kv = evaluate_fact_anchor_requirements(
        topic_ids=["control_valve_sizing_cv_kv_reynolds_liquid_selection"],
        question_text="Cv와 Kv를 비교하고 적용 기준을 설명하시오.",
        answer_text="Cv는 US 단위, Kv는 SI metric 단위 기준의 유량계수이다.",
    )
    kv_req_ids = {row["requirement_id"] for row in fa_kv["requirements"]}
    assert "kv_reference_definition_metric_units" in kv_req_ids


def test_secondary_topic_subsumption_and_weak_legacy_override() -> None:
    res_route = route_question_topics("표준 2차 시스템의 주파수응답과 공진주파수를 설명하시오.")
    assert res_route["topic_ids"] == ["second_order_system_resonance_frequency_response"]

    damp_route = route_question_topics("2차 시스템의 감쇠비(ζ)에 따른 과도응답 특성을 설명하시오.")
    assert damp_route["topic_ids"] == ["second_order_lag_response_by_damping_ratio"]


def test_pid_tuning_misconception_guard_vs_rebuttal() -> None:
    question = "PID 제어기의 튜닝 순서와 각 게인의 영향을 설명하시오."
    wrong_answer = (
        "PID 튜닝은 D 게인을 먼저 크게 주어 안정성을 확보한 뒤 P와 I를 조정한다.\n"
        "I 게인은 damping ratio를 증가시켜 overshoot를 줄인다.\n"
        "D 게인은 정상상태 오차를 제거한다.\n"
        "PD 제어기는 존재하지 않으므로 반드시 I 항이 있어야 한다."
    )
    wrong_grade = grade_deterministically(question_text=question, answer_text=wrong_answer)
    wrong_map = {r["requirement_id"]: r["status"] for r in wrong_grade["requirements"]}
    assert wrong_map["general_tuning_sequence"] == "WRONG"
    assert wrong_map["i_action_effect"] == "WRONG"
    assert wrong_map["d_action_effect"] == "WRONG"
    assert wrong_map["pid_controller_definition"] == "WRONG"

    rebutted_answer = (
        "일반적으로 P 게인부터 조정하고 D 게인을 먼저 크게 잡는 순서는 잘못된 오해다.\n"
        "I 동작이 감쇠비를 증가시켜 오버슈트를 줄인다는 주장도 오류가 있으며 오히려 적분 누적 위험이 있다.\n"
        "미분 동작이 정상상태 오차를 제거한다고 볼 수 없고 I 동작이 정상상태 오차를 제거한다.\n"
        "PD 제어기도 실제 공정에서 사용되며 반드시 I 항이 있어야 하는 것은 아니다."
    )
    rebutted_grade = grade_deterministically(question_text=question, answer_text=rebutted_answer)
    assert all(r["status"] != "WRONG" for r in rebutted_grade["requirements"])


def test_second_order_resonance_and_damping_misconception_guards() -> None:
    res_q = "표준 2차 시스템의 주파수응답과 공진주파수를 설명하시오."
    res_wrong = grade_deterministically(
        question_text=res_q,
        answer_text="감쇠비 ζ=1일 때 임계감쇠이며 이 조건에서 공진 peak가 발생한다. 공진주파수는 ωr=ωn√(1-ζ²)이다.",
    )
    assert {r["requirement_id"]: r["status"] for r in res_wrong["requirements"]}["F3"] == "WRONG"

    res_ok = grade_deterministically(
        question_text=res_q,
        answer_text=(
            "표준 2차 시스템에서 공진주파수는 0 < ζ < 1/√2(0.707) 구간에서 존재하며 "
            "ωr = ωn√(1 - 2ζ²)로 주어진다. ζ=1에서는 단조 감소하여 공진이 발생하지 않는다."
        ),
    )
    assert {r["requirement_id"]: r["status"] for r in res_ok["requirements"]}["F3"] != "WRONG"

    damp_q = "2차 시스템의 감쇠비(ζ)에 따른 과도응답 특성을 설명하시오."
    damp_wrong = grade_deterministically(
        question_text=damp_q,
        answer_text=(
            "감쇠비는 정상상태 오차를 결정하며 값이 클수록 진동이 증가한다.\n"
            "ζ<0이면 안정한 시스템으로 목표값에 수렴한다.\n"
            "0<ζ<1이면 임계감쇠로 중근을 가지므로 오버슈트가 발생하지 않는다.\n"
            "ζ=1이면 부족감쇠 상태로 복소극점을 가지며 진동한다.\n"
            "ζ>1이면 무감쇠 상태로 계속 진동한다."
        ),
    )
    damp_map = {r["requirement_id"]: r["status"] for r in damp_wrong["requirements"]}
    assert damp_map["so2_damping_ratio_definition"] == "WRONG"
    assert damp_map["so2_pole_response_relationship"] == "WRONG"
    assert damp_map["so2_underdamped_response"] == "WRONG"
    assert damp_map["so2_critical_damping_response"] == "WRONG"
    assert damp_map["so2_overdamped_response"] == "WRONG"

    damp_rebutted = grade_deterministically(
        question_text=damp_q,
        answer_text=(
            "ζ<0이면 안정하게 수렴한다는 생각은 잘못된 오개념이며 우반평면 극점으로 발산한다.\n"
            "ζ=1이 부족감쇠로 진동한다는 주장은 오류가 있으며 임계감쇠는 중근으로 무진동 최단 응답이다."
        ),
    )
    assert all(r["status"] != "WRONG" for r in damp_rebutted["requirements"])


def test_fieldbus_and_dcs_sil_misconception_guards() -> None:
    fb_q = "산업용 필드버스 통신 원리, 통신 신뢰성에 영향을 미치는 요인, 장애 진단 방법을 설명하시오."
    fb_wrong = grade_deterministically(
        question_text=fb_q,
        answer_text="필드버스 물리계층은 CAN 통신에 기반한 RS-485 통신으로 차동 신호를 사용한다.",
    )
    fb_map = {r["requirement_id"]: r["status"] for r in fb_wrong["requirements"]}
    assert fb_map["fb_physical_layer_differential"] == "WRONG"

    fb_ok = grade_deterministically(
        question_text=fb_q,
        answer_text="CAN 통신에 기반한 RS-485라고 보는 것은 혼동이며 RS-485와 CAN 물리계층은 별개 규격이다.",
    )
    fb_ok_map = {r["requirement_id"]: r["status"] for r in fb_ok["requirements"]}
    assert fb_ok_map["fb_physical_layer_differential"] != "WRONG"

    dcs_q = "공정제어 시스템에서 PLC와 DCS의 차이를 설명하고, 공정 자동화에서 DCS가 널리 사용되는 이유를 설명하시오."
    dcs_wrong = grade_deterministically(
        question_text=dcs_q,
        answer_text="DCS의 이중화 및 SIL 대응 장점과 PLC의 고속 처리 장점을 결합해 적용한다.",
    )
    dcs_map = {r["requirement_id"]: r["status"] for r in dcs_wrong["requirements"]}
    assert dcs_map["dpl_08_dcs_sis_sil_boundary"] == "WRONG"

    dcs_ok = grade_deterministically(
        question_text=dcs_q,
        answer_text="DCS는 BPCS로서 기본 공정을 제어하며 안전 계층인 SIS/SIL 기능은 독립적으로 분리 설계한다.",
    )
    dcs_ok_map = {r["requirement_id"]: r["status"] for r in dcs_ok["requirements"]}
    assert dcs_ok_map["dpl_08_dcs_sis_sil_boundary"] != "WRONG"
