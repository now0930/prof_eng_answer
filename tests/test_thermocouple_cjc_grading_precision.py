"""Regression tests for Thermocouple Cold Junction Compensation (CJC) grading precision.

Covers TC-TEST-01..TC-TEST-10, Case 1 & Case 2 from the 2026-12-06 specification,
OCR uncertainty UNRESOLVED handling, D/E guardrails, and 5-section report output.
"""

from __future__ import annotations

import pytest

from grading.scoring.deterministic_primary_grader import grade_deterministically
from grading.scoring.deterministic_score_evidence import evaluate_score_evidence
from grading.scoring.grade_submission_normalizer import normalize_grade_submission
from grading.scoring.judgment_guardrails import is_bare_term_enumeration_clause
from grading.scoring.structured_grade_report import format_structured_grade_report

QUESTION = "Thermocouple 산업 현장에서 냉접점 보상 원리 설명, 적용되는 보상 방법"
TOPIC_ID = "thermocouple_temperature_sensor_seebeck_reference_junction_compensation"

CASE_1_ANSWER = """배경
- 온도 측정 종류
- 온도: 내부에 에너지를 측정한 에너지 관리
- Thermocouple, RTD, Thermistor 등으로 측정
- 온도는 1차 시스템이기 때문에 일정 지연 필요
- 속도가 빠른 시스템에 대응하기 어려움

본론: Thermocouple
- Seebeck 현상. 온도 차이를 전류로 발생
- 이종 금속 간 접점(Junction)에서 발생
- 측정 지점과 전류 측정 지점 등의 설명
- 냉접점 보상
  - 온도 차이에 따라 전류 발생
  - 얼음을 사용하여 현재 온도를 0℃로 유지
  - Thermistor를 이용하여 적합한 전류를 생성하는 냉접점 보상

결론
- 온도는 공정의 에너지 상태를 관리하는 수단
- Thermocouple은 넓은 온도 영역을 측정하는 수단
- Thermistor를 이용한 냉접점 보상 필요
- CBM 기법 필요"""

CASE_2_ANSWER = """배경
- 온도는 공정 내부의 에너지 상태를 나타내는 중요한 공정변수
- 온도 측정 방법에는 Thermocouple, RTD, Thermistor 등이 있음
- 고온 영역 및 산업 현장에서 Thermocouple이 널리 사용됨

본론
1. Thermocouple 측정 원리
   - Seebeck Effect 이용
   - 이종금속 접점(Junction)에서 열기전력(EMF) 발생
   - 출력전압은 Hot Junction과 Cold Junction 온도차에 비례
   - Thermocouple은 절대온도 측정기가 아니라 온도차 측정기(Differential Sensor)

2. 냉접점 보상 필요성
   - 측정접점(Hot Junction) 온도가 일정하더라도
   - 기준접점(Cold Junction) 온도가 변하면
   - Thermocouple 출력전압 변화
   - 측정오차 발생
   - 따라서 Cold Junction Compensation 필요

3. 냉접점 보상 방법
   (1) Ice Point Compensation
   - 기준접점을 0℃ 유지
   - 얼음조(Ice Bath) 사용
   - 가장 정확하지만 산업현장 적용 곤란

   (2) Electronic CJC
   - Thermistor
   - RTD
   - Semiconductor Temperature Sensor
   - 기준접점 온도 측정
   - 기준접점 전압을 계산하여 자동 보상
   - 현재 산업현장에서 가장 많이 사용됨

결론
- Thermocouple은 Hot Junction과 Cold Junction 온도차에 비례하는 열기전력을 발생시키는 차동 온도센서임
- 정확한 온도측정을 위해 냉접점 보상이 필수적임
- 산업현장에서는 Electronic CJC 방식이 표준적으로 적용되고 있음"""


def _status_map(grade: dict) -> dict[str, str]:
    return {row["requirement_id"]: row["status"] for row in grade["requirements"]}


def test_tc_test_01_seebeck_and_temperature_difference_only_is_partial() -> None:
    """TC-TEST-01: Seebeck Effect와 온도차만 설명 -> PARTIAL."""
    answer = "Thermocouple은 Seebeck Effect를 이용하며 두 접점의 온도차에 반응한다."
    grade = grade_deterministically(question_text=QUESTION, answer_text=answer)
    assert grade["topic_id"] == TOPIC_ID
    assert _status_map(grade)["thermocouple_seebeck_effect_dissimilar_conductors"] == "PARTIAL"


def test_tc_test_02_seebeck_with_emf_is_satisfied() -> None:
    """TC-TEST-02: Seebeck Effect로 열기전력 발생 설명 -> SATISFIED."""
    answer = (
        "Thermocouple은 이종 금속 접점 간 온도차에 의해 열기전력(EMF)이 발생하는 "
        "Seebeck Effect를 이용한다."
    )
    grade = grade_deterministically(question_text=QUESTION, answer_text=answer)
    assert _status_map(grade)["thermocouple_seebeck_effect_dissimilar_conductors"] == "SATISFIED"


def test_tc_test_03_seebeck_generating_current_is_wrong() -> None:
    """TC-TEST-03: Seebeck Effect로 전류 발생 설명 -> 기술적 오류(WRONG) 판정."""
    answer = "Seebeck 현상에 의해 온도 차이를 전류로 발생시켜 온도를 측정한다."
    grade = grade_deterministically(question_text=QUESTION, answer_text=answer)
    statuses = _status_map(grade)
    assert statuses["thermocouple_seebeck_effect_dissimilar_conductors"] == "WRONG"
    row = next(
        r for r in grade["requirements"]
        if r["requirement_id"] == "thermocouple_seebeck_effect_dissimilar_conductors"
    )
    assert row["source_span"] is not None
    assert "전류" in row["evidence_text"]


def test_tc_test_04_ice_bath_zero_degree_is_satisfied() -> None:
    """TC-TEST-04: Ice Bath 0℃ 유지 설명 -> 해당 요구 SATISFIED."""
    answer = "Ice Bath(얼음조)를 사용하여 기준접점을 0℃로 일정하게 유지한다."
    grade = grade_deterministically(question_text=QUESTION, answer_text=answer)
    assert _status_map(grade)["thermocouple_ice_point_compensation"] == "SATISFIED"


def test_tc_test_05_thermistor_cjc_mention_is_partial_or_satisfied() -> None:
    """TC-TEST-05: Thermistor를 이용한 CJC 언급 -> PARTIAL 또는 SATISFIED (not MISSING)."""
    answer = "Thermistor를 이용하여 냉접점 보상을 수행한다."
    grade = grade_deterministically(question_text=QUESTION, answer_text=answer)
    assert _status_map(grade)["thermocouple_electronic_cjc_method"] in {"PARTIAL", "SATISFIED"}


def test_tc_test_06_cj_temp_and_compensation_voltage_calc_is_satisfied() -> None:
    """TC-TEST-06: 기준접점 온도 측정과 보상 전압 계산 설명 -> SATISFIED."""
    answer = (
        "Thermistor로 기준접점 온도를 측정하고 해당 기준접점 온도에 대응하는 "
        "보상 전압(열기전력 E(Tc,0))을 계산하여 측정 열기전력 E(Th,Tc)와 합산"
        "(E(Th,0)=E(Th,Tc)+E(Tc,0))한 뒤 온도로 환산한다."
    )
    grade = grade_deterministically(question_text=QUESTION, answer_text=answer)
    statuses = _status_map(grade)
    assert statuses["thermocouple_electronic_cjc_method"] == "SATISFIED"
    assert statuses["thermocouple_reference_junction_compensation"] == "SATISFIED"


def test_tc_test_07_cjc_necessity_only_marks_methods_missing() -> None:
    """TC-TEST-07: CJC 필요성만 설명하고 방법 누락 -> 방법 요구 MISSING."""
    answer = (
        "측정접점 온도가 일정하더라도 기준접점 온도가 변하면 열전대 출력전압이 변해 "
        "측정오차가 발생하므로 냉접점 보상이 필요하다."
    )
    grade = grade_deterministically(question_text=QUESTION, answer_text=answer)
    statuses = _status_map(grade)
    assert statuses["thermocouple_cjc_necessity"] == "SATISFIED"
    assert statuses["thermocouple_ice_point_compensation"] == "MISSING"
    assert statuses["thermocouple_electronic_cjc_method"] == "MISSING"
    assert statuses["thermocouple_reference_junction_compensation"] == "MISSING"


def test_tc_test_08_ocr_unreadable_formula_is_unresolved() -> None:
    """TC-TEST-08: OCR 수식 판독 불가 -> UNRESOLVED."""
    answer = (
        "1. 원리\n"
        "이종금속 접점에서 Seebeck Effect로 열기전력(EMF)이 발생한다.\n"
        "2. 냉접점 보상 수식\n"
        "보상 전압 수식: [OCR 수식 판독 불가]\n"
    )
    grade = grade_deterministically(question_text=QUESTION, answer_text=answer)
    statuses = _status_map(grade)
    assert statuses["thermocouple_reference_junction_compensation"] == "UNRESOLVED"
    assert grade["resolution_review"]["required"] is True
    assert grade["resolution_review"]["reason"] == "ocr_unreadable_span"
    assert grade["resolution_review"]["score_status"] == "provisional"


def test_tc_test_09_conclusion_linking_cjc_necessity_earns_partial_e_credit() -> None:
    """TC-TEST-09: 결론에서 CJC 필요성을 본론과 연결 -> E 부분 점수 인정."""
    answer = (
        "1. 원리\n"
        "열전대는 이종금속 접점 간 온도차에 비례하는 열기전력(EMF)을 발생시키는 Seebeck Effect를 이용한다.\n"
        "Hot Junction과 Cold Junction의 온도차를 측정하는 차동 온도센서이다.\n"
        "2. 결론\n"
        "정확한 온도 측정을 위해 냉접점 보상이 필수적이다.\n"
    )
    grade = grade_deterministically(question_text=QUESTION, answer_text=answer)
    e_score = grade["deterministic_score"]["score_breakdown"]["E_linkage"]
    assert 0.0 < e_score <= 1.0


def test_tc_test_10_term_enumeration_only_prevents_high_d_score() -> None:
    """TC-TEST-10: 기술 용어만 나열 -> D 고득점 방지."""
    term_only_answer = (
        "배경\n- Thermocouple, RTD, Thermistor\n"
        "본론\n- Seebeck Effect, Hot Junction, Cold Junction, Ice Bath, Electronic CJC\n"
        "- PLC, DCS, Transmitter, Terminal Block\n"
        "결론\n- CBM 기법 필요\n- SIL, HART, Fieldbus 필요\n"
    )
    assert is_bare_term_enumeration_clause("- CBM 기법 필요") is True
    assert is_bare_term_enumeration_clause("Thermocouple, RTD, Thermistor") is True
    assert is_bare_term_enumeration_clause(
        "현장 단자대 온도구배를 최소화하고 CJC 센서 정확도를 주기적으로 교정·점검한다."
    ) is False

    det = evaluate_score_evidence(term_only_answer)
    assert det["engineering_judgment"]["score"] == 0.0
    assert det["engineering_judgment"]["reason"]


def test_case_1_regression_grounding_and_non_missing_methods() -> None:
    """Case 1: Seebeck 전류 오류는 WRONG, Ice Point·Thermistor CJC는 MISSING 아님, D/E=0 근거 존재."""
    grade = grade_deterministically(question_text=QUESTION, answer_text=CASE_1_ANSWER)
    statuses = _status_map(grade)
    assert grade["topic_id"] == TOPIC_ID
    assert statuses["thermocouple_seebeck_effect_dissimilar_conductors"] == "WRONG"
    assert statuses["thermocouple_ice_point_compensation"] == "SATISFIED"
    assert statuses["thermocouple_electronic_cjc_method"] == "PARTIAL"
    assert statuses["thermocouple_reference_junction_compensation"] == "MISSING"
    assert statuses["thermocouple_temperature_measurement_chain"] == "MISSING"
    assert statuses["thermocouple_extension_compensating_wire_polarity"] == "MISSING"

    bd = grade["deterministic_score"]["score_breakdown"]
    assert bd["D_engineering_judgment"] == 0.0
    assert bd["E_linkage"] == 0.0
    score_ev = grade["deterministic_score"]["score_evidence"]
    assert score_ev["engineering_judgment"]["reason"]
    assert score_ev["linkage"]["reason"]

    # Electronic CJC evidence must point to the Thermistor CJC line, not background sensor list.
    elec_row = next(
        r for r in grade["requirements"]
        if r["requirement_id"] == "thermocouple_electronic_cjc_method"
    )
    assert "냉접점 보상" in elec_row["evidence_text"]


def test_case_2_regression_core_principles_not_unfairly_penalized_in_c() -> None:
    """Case 2: 핵심 원리 6개 SATISFIED, 보상 수식 PARTIAL, 현장/설치 2개 MISSING, C 점수 정당화."""
    grade = grade_deterministically(question_text=QUESTION, answer_text=CASE_2_ANSWER)
    statuses = _status_map(grade)
    assert grade["topic_id"] == TOPIC_ID
    assert statuses["thermocouple_seebeck_effect_dissimilar_conductors"] == "SATISFIED"
    assert statuses["thermocouple_hot_cold_junction_roles"] == "SATISFIED"
    assert statuses["thermocouple_measures_temperature_difference"] == "SATISFIED"
    assert statuses["thermocouple_cjc_necessity"] == "SATISFIED"
    assert statuses["thermocouple_ice_point_compensation"] == "SATISFIED"
    assert statuses["thermocouple_electronic_cjc_method"] == "SATISFIED"
    assert statuses["thermocouple_reference_junction_compensation"] == "PARTIAL"
    assert statuses["thermocouple_temperature_measurement_chain"] == "MISSING"
    assert statuses["thermocouple_extension_compensating_wire_polarity"] == "MISSING"

    bd = grade["deterministic_score"]["score_breakdown"]
    assert bd["C_fact_correctness"] >= 7.0
    assert bd["B_requirement_completeness"] < 6.0
    assert bd["E_linkage"] >= 1.0


def test_structured_five_section_grade_report_contains_all_sections() -> None:
    """5-section learner-facing report includes original text, verdicts, deductions, remediation, final score."""
    grade = grade_deterministically(question_text=QUESTION, answer_text=CASE_1_ANSWER)
    report = format_structured_grade_report(
        grade,
        question_text=QUESTION,
        answer_text=CASE_1_ANSWER,
        previous_grade={"total_score": 10.0, "breakdown": [
            {"item": "A_structure", "score": 3.0, "max_score": 3.0},
            {"item": "B_requirement_completeness", "score": 3.0, "max_score": 6.0},
            {"item": "C_fact_correctness", "score": 4.0, "max_score": 8.0},
            {"item": "D_engineering_judgment", "score": 0.0, "max_score": 6.0},
            {"item": "E_linkage", "score": 0.0, "max_score": 2.0},
        ]},
        change_reason="TC-01~TC-09 세부 요구사항 분리 및 Seebeck 전류 오개념 WRONG 판정 반영",
    )
    for heading in (
        "## ① 답안지 원문",
        "## ② 채점기 판단",
        "## ③ 틀린 부분 및 감점 사유",
        "## ④ 보완 부분",
        "## ⑤ 최종 점수",
    ):
        assert heading in report
    assert "[TC-01]" in report
    assert "WRONG" in report
    assert "E(Th,0) = E(Th,Tc) + E(Tc,0)" in report
    assert "변경 전후 총점" in report


SESSION_20261206_055352_RAW = """산업현장 냉접점 보상 원리. 적용
문제: Thermo couple 되는 보상 방법
1. 배경
 * 온도 측정.
 * ① 온도는 용기, 대상의 에너지를 측정하는 쉬운 방법
 * ② thormo couple - Geebuck 현상, RTD, 서미스터
 * ③ Thermo Couple은 온도 차이를 전류로 변환
본론: 측정 원리,
2
 * Thermocouple 보상 방법/원리
 * Tas cold Junction
 * Ti : hot junction
 * ② Ti에 금속 접속 (이기종), 에서 Voltage 발생
 * ③ Voltage T_{1}-T_{2}n\\vert{} 비례하여 1 발생
 * Differential Sensor.
[2쪽]
 * 냉 접점 보상 원리
 * ① T₁= 축정부, T₂: Gold Junction 부
 * ② 알고싶은 온도는 녀 온도
 * V Seeback = α な)로 가 함에 포함
 * ④ 를 보정 냉점점 보상
 * 산업계 사용 방법
 * ① 과거 ice'를 직접 사용하여 °C로 설정
 * ② 물은 에너지가 주입되어도(외부영향), 잠열로 온도 변화가 적음
 * ③ 크기, 유지 관리 문제로 반포체로 변경 현재는 thermistor 적용하여 보정
 * Vo: O°C 전압, Vold: Cold 접점 온도의 전압 보정
 * V Seeback = ( ) + =
 * thermistor는 좁은 범위 선형성이 매우
3. 결론
 * () thormo Couple 고온 측정에 적합한 온도 측점계
 *    * 절대 온도 가 아닌 성온도 차이를 전압으로 변환
 *    * 냉 접점이 상온에 맞는 전압이 인가되는지 확인.
끝."""


def test_session_20261206_055352_wrapped_question_and_ocr_cjc_evidence_not_false_missing() -> None:
    """Session 20261206_055352: wrapped OCR question, Cold Junction/Ice/Thermistor, and broken OCR equations."""
    norm = normalize_grade_submission(SESSION_20261206_055352_RAW)
    assert "냉접점 보상 원리" in norm["question_text"]
    assert "Thermo couple" in norm["question_text"]

    grade = grade_deterministically(
        question_text=norm["question_text"],
        answer_text=norm["answer_text"],
    )
    assert grade["topic_id"] == TOPIC_ID
    statuses = _status_map(grade)
    # Must not collapse into single MISSING=1 with 4.5 attempt floor
    assert len(statuses) == 9
    assert statuses["thermocouple_seebeck_effect_dissimilar_conductors"] == "WRONG"
    assert statuses["thermocouple_hot_cold_junction_roles"] == "SATISFIED"
    assert statuses["thermocouple_measures_temperature_difference"] == "SATISFIED"
    assert statuses["thermocouple_cjc_necessity"] == "PARTIAL"
    assert statuses["thermocouple_ice_point_compensation"] == "SATISFIED"
    assert statuses["thermocouple_electronic_cjc_method"] == "PARTIAL"
    assert statuses["thermocouple_reference_junction_compensation"] == "UNRESOLVED"
    assert statuses["thermocouple_temperature_measurement_chain"] == "MISSING"
    assert statuses["thermocouple_extension_compensating_wire_polarity"] == "MISSING"
    assert grade["resolution_review"]["required"] is True
    assert grade["resolution_review"]["reason"] == "ocr_unreadable_span"
    assert grade["deterministic_score"]["attempt_floor_applied"] is False
    assert grade["deterministic_score"]["score_breakdown"]["B_requirement_completeness"] > 0.0
    assert grade["deterministic_score"]["score_breakdown"]["C_fact_correctness"] > 0.0

