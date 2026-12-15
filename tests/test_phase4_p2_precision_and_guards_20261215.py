"""Synthetic regression tests for Phase 4 P2 evidence precision and misconception guards."""

from __future__ import annotations

import pytest

from grading.evidence.fact_anchor_evidence_adapter import evaluate_fact_anchor_requirements
from grading.scoring.deterministic_primary_grader import grade_deterministically


def test_cv_kv_superficial_text_does_not_earn_unit_or_conversion_credit() -> None:
    question = "Cv와 Kv를 비교하고 적용 기준을 설명하시오."
    superficial = (
        "Cv와 Kv는 밸브 유량계수이다. Cv는 미국식이고 Kv는 SI 단위이다. 둘 다 밸브 선정에 사용된다."
    )
    bad = grade_deterministically(
        question_text=question,
        answer_text=superficial,
        qualitative_de_mode="off",
    )
    rows = {r["requirement_id"]: r["status"] for r in bad["requirements"]}
    assert rows["cv_kv_conversion_relation"] == "MISSING"
    assert rows["cv_reference_definition_us_units"] == "MISSING"
    assert rows["kv_reference_definition_metric_units"] == "MISSING"
    assert bad["total_score"] < 9.0

    valid_answer = (
        "Cv는 60℉ 물이 1 psi 차압에서 흐르는 US gpm 유량이며 미국식 단위계에서 사용한다.\n"
        "Kv는 5~40℃ 물이 1 bar 차압에서 흐르는 m³/h 유량으로 SI/미터법 단위이다.\n"
        "두 유량계수의 환산 관계는 Cv = 1.156 Kv (또는 Kv = 0.865 Cv)이다."
    )
    good = grade_deterministically(
        question_text=question,
        answer_text=valid_answer,
        qualitative_de_mode="off",
    )
    good_rows = {r["requirement_id"]: r["status"] for r in good["requirements"]}
    assert good_rows["cv_kv_conversion_relation"] == "SATISFIED"
    assert good_rows["cv_reference_definition_us_units"] in {"PARTIAL", "SATISFIED"}
    assert good_rows["kv_reference_definition_metric_units"] in {"PARTIAL", "SATISFIED"}


def test_second_order_damping_precision_cap_and_angle_wd_misconceptions() -> None:
    question = "2차 시스템의 감쇠비에 따른 응답특성을 설명하시오."
    superficial = (
        "2차 시스템은 입력에 대한 출력의 동특성을 나타내며 감쇠비에 따라 응답이 달라진다. "
        "감쇠비가 작으면 진동이 발생하고, 감쇠비가 크면 응답이 느려진다."
    )
    low = grade_deterministically(
        question_text=question,
        answer_text=superficial,
        qualitative_de_mode="off",
    )
    low_rows = {r["requirement_id"]: r["status"] for r in low["requirements"]}
    assert low_rows["so2_damping_ratio_definition"] == "PARTIAL"
    assert low["total_score"] < 10.0

    wrong_bullets = (
        "1. 감쇠비별 특성\n"
        "* 임계 감쇠\n"
        "  * $\\omega_d = \\sigma, \\zeta = 45^\\circ$\n"
        "* 부족 감쇠\n"
        "  * $\\omega_d = 0, \\zeta = 90^\\circ$\n"
    )
    bad = grade_deterministically(
        question_text="[문제: 2차 지연 시스템의 응답특성을 감쇠비에 따라 구분 특성을 비교하여 설명]",
        answer_text=wrong_bullets,
        qualitative_de_mode="off",
    )
    bad_rows = {r["requirement_id"]: r["status"] for r in bad["requirements"]}
    assert bad_rows["so2_damping_ratio_definition"] == "WRONG"
    assert bad_rows["so2_critical_damping_response"] == "WRONG"
    assert bad_rows["so2_underdamped_response"] == "WRONG"

    negated = (
        "잘못된 표현 예시: 임계 감쇠에서 ωd = σ, ζ = 45°라고 볼 수 없다.\n"
        "부족 감쇠에서도 ωd = 0 또는 ζ = 90°가 아니다."
    )
    safe = grade_deterministically(
        question_text="[문제: 2차 지연 시스템의 응답특성을 감쇠비에 따라 구분 특성을 비교하여 설명]",
        answer_text=negated,
        qualitative_de_mode="off",
    )
    safe_rows = {r["requirement_id"]: r["status"] for r in safe["requirements"]}
    assert safe_rows["so2_critical_damping_response"] != "WRONG"
    assert safe_rows["so2_underdamped_response"] != "WRONG"


def test_pid_latex_action_evidence_and_misconception_preservation() -> None:
    question = (
        "PID 제어기의 비례, 적분, 미분 동작이 제어기 응답특성, 안정성에 미치는 영향. "
        "실제 공정에서 제어 성능이 저하되는 원인, 개선 대책."
    )
    answer = (
        "1. 동작별 영향\n"
        "$K_p$ 비례 이득을 높이면 반응 속도가 빨라지지만 과도하면 오버슈트와 진동으로 안정성이 저하된다.\n"
        "$K_i$ 적분 동작으로 정상상태 오차 $e_{ss}$를 제거한다. Integral windup이 발생하면 Anti windup으로 오차 누적을 제한한다.\n"
        "$K_d$ 미분 동작은 변화율로 감쇠를 개선하나 고주파 노이즈에 민감해 필터가 필요하다."
    )
    ev = evaluate_fact_anchor_requirements(
        topic_ids=["pid_controller_tuning_sequence_gain_effects"],
        question_text=question,
        answer_text=answer,
    )
    rows = {r["requirement_id"]: r["status"] for r in ev["requirements"]}
    assert rows["p_action_effect"] == "SATISFIED"
    assert rows["i_action_effect"] == "SATISFIED"
    assert rows["d_action_effect"] == "SATISFIED"

    # Misconception guard must still flag $K_i$ increasing stability as WRONG
    wrong_ev = evaluate_fact_anchor_requirements(
        topic_ids=["pid_controller_tuning_sequence_gain_effects"],
        question_text="PID 제어기의 튜닝 순서와 각 게인의 영향을 설명하시오.",
        answer_text="$K_i$를 높이면 안정성이 향상되고 오버슈트가 줄어든다.",
    )
    wrong_rows = {r["requirement_id"]: r["status"] for r in wrong_ev["requirements"]}
    assert wrong_rows["i_action_effect"] == "WRONG"
