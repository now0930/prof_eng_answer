from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from grading.scoring.deterministic_primary_grader import grade_deterministically
from grading.scoring.grade_submission_normalizer import normalize_grade_submission


def test_instruction_only_answer_body_requires_manual_review() -> None:
    submission = (
        "온도 측정 시 열전달에 의한 측정오차의 발생 원인과 저감 대책에 대하여 설명하시오.\n"
        "답안 작성 조건:\n"
        "1. 전도, 대류, 복사에 의한 온도 측정오차를 구분하여 설명하시오.\n"
        "2. 담금 깊이 부족과 줄기 전도 오차가 측정값에 미치는 영향을 설명하시오.\n"
        "3. 오차 저감 대책을 설치 개선, 복사 차폐, 단열 관점에서 제시하시오."
    )
    normalized = normalize_grade_submission(submission)
    boundary = normalized["question_answer_boundary"]
    assert boundary["question_answer_separated"] is False
    assert boundary["manual_review_required"] is True
    assert boundary["status"] == "instruction_only_answer_body"
    assert boundary["confidence"] == "low"


def test_instruction_only_body_gets_no_lexical_credit_in_direct_grader() -> None:
    question = "온도 측정 시 열전달에 의한 측정오차의 발생 원인과 저감 대책에 대하여 설명하시오."
    instruction_only_answer = (
        "답안 작성 조건:\n"
        "1. 전도, 대류, 복사에 의한 온도 측정오차를 구분하여 설명하시오.\n"
        "2. 담금 깊이 부족과 줄기 전도 오차가 측정값에 미치는 영향을 설명하시오.\n"
        "3. 보호관, 유속, 설치 위치, 주변 열환경이 오차에 미치는 영향을 설명하시오.\n"
        "4. 오차 저감 대책을 설치 개선, 복사 차폐, 단열, 보정, 교정 관점에서 제시하시오."
    )
    grade = grade_deterministically(
        question_text=question,
        answer_text=instruction_only_answer,
    )
    assert grade["official_pass_met"] is False
    assert grade["verdict"] != "PASS"
    assert all(row["status"] == "MISSING" for row in grade["requirements"])


def test_normal_declarative_answer_remains_separated_and_gradable() -> None:
    submission = (
        "온도 측정 시 열전달에 의한 측정오차의 발생 원인과 저감 대책에 대하여 설명하시오.\n"
        "1. 열전달 오차 원인\n"
        "전도, 대류, 복사에 의한 열교환으로 센서 측정온도는 실제 대상 온도와 차이가 발생한다.\n"
        "2. 담금 깊이 및 보호관 영향\n"
        "담금 깊이가 부족하면 줄기 전도 오차가 커지고 보호관은 열저항과 응답 지연을 유발한다.\n"
        "3. 저감 대책\n"
        "충분한 담금 깊이 확보, 복사 차폐, 단열, 보정 및 교정을 통해 오차를 저감한다."
    )
    normalized = normalize_grade_submission(submission)
    boundary = normalized["question_answer_boundary"]
    assert boundary["question_answer_separated"] is True
    assert boundary["manual_review_required"] is False


def test_temperature_error_misconception_marked_wrong_and_fails() -> None:
    question = "온도 측정 시 열전달에 의한 측정오차의 발생 원인과 저감 대책에 대하여 설명하시오."
    misconception_answer = (
        "온도 측정오차는 센서 교정만 정확히 하면 대부분 해결된다.\n"
        "보호관을 설치하면 센서가 보호되므로 항상 측정 정확도가 향상된다.\n"
        "전도, 대류, 복사는 온도센서 오차와 큰 관계가 없고,\n"
        "담금 깊이는 대략 80mm 정도만 확보하면 모든 현장에서 충분하다.\n"
        "대책은 센서를 좋은 제품으로 교체하고 정기 교정을 하면 된다."
    )
    grade = grade_deterministically(
        question_text=question,
        answer_text=misconception_answer,
    )
    by_id = {row["requirement_id"]: row["status"] for row in grade["requirements"]}
    assert by_id["temperature_heat_transfer_error_paths"] == "WRONG"
    assert by_id["temperature_error_reduction_measures"] == "WRONG"
    assert grade["official_pass_met"] is False
    assert grade["verdict"] == "FAIL"
    assert grade["total_score"] < 10.0


def test_temperature_error_valid_answer_with_rebuttal_not_marked_wrong() -> None:
    question = "온도 측정 시 열전달에 의한 측정오차의 발생 원인과 저감 대책에 대하여 설명하시오."
    valid_answer = (
        "1. 전도·대류·복사 열교환\n"
        "온도센서는 대상 유체와의 대류, 보호관 및 줄기 전도, 주변 벽면과의 복사 열교환 결과로 측정온도가 결정된다.\n"
        "따라서 센서 교정만 하면 해결된다는 주장은 잘못이다.\n"
        "2. 저감 대책\n"
        "담금 깊이를 충분히 확보하고 복사 차폐 및 단열, 유속 고려, 보호관 열저항 검토와 보정·교정을 병행한다."
    )
    grade = grade_deterministically(
        question_text=question,
        answer_text=valid_answer,
    )
    by_id = {row["requirement_id"]: row["status"] for row in grade["requirements"]}
    assert by_id["temperature_heat_transfer_error_paths"] == "SATISFIED"
    assert by_id["temperature_error_reduction_measures"] != "WRONG"


def test_sil_inverted_demand_frequency_pfdavg_pfh_triggers_fatal_invariant() -> None:
    from grading.evidence.engineering_invariant_evaluator import evaluate_engineering_invariants

    question = "과압을 고려한 SIS 적용 시 SIL 결정 방법과 안전무결성 확보 대책을 설명하시오."
    inverted_answer = (
        "1. SIL 지표 선정\n"
        "고장 빈도가 높은 설비는 평균 고장 확률(PFDavg), 낮은 설비는 시간당 고장 확률(PFH)로 계산한다.\n"
        "2. 결론\n"
        "위험 감소 요구에 맞춰 목표 SIL을 설정한다."
    )
    inv = evaluate_engineering_invariants(
        inverted_answer,
        topic_ids=["sil_target_determination_risk_reduction_and_lifecycle"],
    )
    assert "DEMAND_MODE_DIAGNOSTIC_ROLE_CONFUSION" in {row["code"] for row in inv["violations"]}

    grade = grade_deterministically(
        question_text=question,
        answer_text=inverted_answer,
    )
    assert grade["verdict"] == "NEEDS_CORRECTION"
    assert grade["official_pass_met"] is False
    assert grade["total_score"] <= 13.0
    assert any(
        row.get("invariant_code") == "DEMAND_MODE_DIAGNOSTIC_ROLE_CONFUSION"
        and row.get("severity") == "fatal"
        for row in grade["logic_check_evaluation"]["findings"]
    )


def test_sil_correct_and_rebutted_demand_frequency_claims_have_no_violation() -> None:
    from grading.evidence.engineering_invariant_evaluator import evaluate_engineering_invariants

    topic = "sil_target_determination_risk_reduction_and_lifecycle"
    correct_answer = (
        "저요구 모드(요구 빈도가 낮은 설비)는 평균 고장 확률(PFDavg), "
        "고요구·연속 모드(빈도가 높은 설비)는 시간당 고장 확률(PFH)을 적용한다."
    )
    rebutted_answer = (
        "고장 빈도가 높은 설비는 평균 고장 확률, 낮은 설비는 시간당 고장 확률로 계산한다는 주장은 틀리다."
    )
    assert evaluate_engineering_invariants(correct_answer, topic_ids=[topic])["violations"] == []
    assert evaluate_engineering_invariants(rebutted_answer, topic_ids=[topic])["violations"] == []


def test_radar_level_gauge_fmcw_pulse_and_ocr_variant_route_to_radar_topic() -> None:
    from grading.routing.deterministic_topic_router import route_question_topics

    radar_topic = "radar_level_gauge_fmcw_pulse_distance_level_dielectric_constant_false_echo_installation_error"
    passive_topic = "passive_sensor_resistive_capacitive_inductive_transduction"

    clean_q = "레이더 액위계의 FMCW 방식과 펄스 방식 측정 원리 비교 및 저유전율 매질 신뢰성 확보방안"
    ocr_q = "레이더 액위계의 FMCM 방식과 덜스 방식 측정 원리 비교, 유전율이 낮은 매질"
    passive_q = "정전용량형 센서의 유전율 변화에 따른 변환 원리"

    assert route_question_topics(clean_q)["primary_topic_id"] == radar_topic
    assert route_question_topics(ocr_q)["primary_topic_id"] == radar_topic
    assert route_question_topics(passive_q)["primary_topic_id"] == passive_topic



