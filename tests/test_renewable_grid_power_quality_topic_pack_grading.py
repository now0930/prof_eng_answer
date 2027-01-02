"""Synthetic regression tests for renewable_grid_connection_power_quality_monitoring_measurement."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from grading.routing.deterministic_topic_router import (
    _ontology_anchor_alias_index,
    route_question_topics,
)
from grading.rubrics.rubric_registry import normalize_text
from grading.scoring.deterministic_primary_grader import grade_deterministically

ROOT = Path(__file__).resolve().parents[1]
TOPIC_ID = "renewable_grid_connection_power_quality_monitoring_measurement"
REP_ID = "renewable_energy_power_conversion_wind_pv_mppt_fuel_cell_ess"
IMHE_ID = "inverter_motor_drive_harmonics_emi_causes_impacts_mitigation"
PEWF_ID = "power_electronics_waveform_rms_fourier_foundations"
EMC_GROUND_ID = "instrumentation_power_grounding_shielding_ups_ground_loop_emc"
SIGNAL_LINE_ID = "instrument_signal_transmission_line_reflection_termination"
SMART_MCC_ID = "smart_mcc_intelligent_motor_control_center_diagnostics"

MAIN_QUESTION = (
    "태양광, 풍력 발전 설비 전력계통 연계 시 발생하는 전력품질 문제 종류, 발생 원인을 설명하고 "
    "전력품질 감시를 위한 주요 계측 항목 / 측정 방법 제시"
)

ALL_SEVEN_ANCHORS = {
    "rgpq_01_voltage_variation_reverse_power_flow_and_flicker",
    "rgpq_02_frequency_variation_low_inertia_and_grid_code_limits",
    "rgpq_03_inverter_harmonics_interharmonics_dc_injection_and_resonance",
    "rgpq_04_voltage_unbalance_and_grid_protection_islanding_frt",
    "rgpq_05_pq_monitoring_parameters_rms_thd_tdd_flicker_unbalance_power",
    "rgpq_06_pq_measurement_methods_sensors_fft_window_sync_standards",
    "rgpq_07_grid_impedance_vs_rf_reflection_and_pcc_monitoring_mitigation",
}


def _status_map(grade: dict) -> dict[str, str]:
    return {row["requirement_id"]: row["status"] for row in grade["requirements"]}


@pytest.mark.parametrize(
    "question",
    [
        MAIN_QUESTION,
        "태양광과 풍력 발전의 전력계통 연계 시 발생하는 전력품질 저하 요인과 감시 계측 방안을 설명하시오.",
        "신재생에너지 분산형전원의 계통연계 시 전압변동, 플리커, 고조파 문제와 IEC 61000-4-30 측정 방법을 설명하시오.",
        "태양광·풍력 발전소 계통연계 전력품질 이상 항목과 계측 방법을 제시하시오.",
        "신재생 발전 계통 연계 시 전압·주파수·고조파 품질 문제와 계측 방법",
    ],
)
def test_new_topic_exact_and_paraphrased_questions_route_to_rgpq(question: str) -> None:
    route = route_question_topics(question)
    assert route["status"] == "ROUTED"
    assert route["primary_topic_id"] == TOPIC_ID
    assert route["topic_ids"] == [TOPIC_ID]
    assert REP_ID not in route["topic_ids"]


def test_preserves_all_six_adjacent_existing_owners() -> None:
    cases = [
        (
            "신재생에너지 전력변환 시스템에서 풍력(베츠 한계·PMSG), 태양광 MPPT(P&O·IncCond·듀티비), 연료전지 6종, ESS(BMS·PCS·PMS·양방향 컨버터)를 설명하시오.",
            REP_ID,
        ),
        (
            "배터리 ESS의 BMS, PCS, PMS 계층 역할과 양방향 DC-DC 컨버터(인터리브드·DAB) 및 계통 연계 인버터 통합을 설명하시오.",
            REP_ID,
        ),
        (
            "산업용 유도 전동기 인버터 구동 시 발생하는 고조파, 전자파 간섭 발생 원인 및 설비에 미치는 영향, 저감 대책 설명",
            IMHE_ID,
        ),
        (
            "전력전자공학의 4대 전력변환 방식과 비정현파의 평균값·실효값 정의 및 푸리에급수 해석 의의를 설명하시오.",
            PEWF_ID,
        ),
        (
            "계장 전원의 power quality 이상이 측정·제어 신호에 미치는 영향과 진단 절차를 설명하시오.",
            EMC_GROUND_ID,
        ),
        (
            "계장 시스템의 전원, 접지, 차폐와 EMC 문제를 진단하고 대책을 설명하시오.",
            EMC_GROUND_ID,
        ),
        (
            "계장 신호 전송선로에서 특성임피던스 불일치에 따른 반사 현상과 종단저항 설계 방법을 설명하시오.",
            SIGNAL_LINE_ID,
        ),
        (
            "스마트 MCC 지능형 전동기 제어반 진단에 대하여 설명하시오.",
            SMART_MCC_ID,
        ),
    ]
    for question, expected_owner in cases:
        route = route_question_topics(question)
        assert route["primary_topic_id"] == expected_owner, (question, route)
        assert TOPIC_ID not in route["topic_ids"], (question, route)


def test_zero_ontology_alias_collisions() -> None:
    ont_idx = _ontology_anchor_alias_index()
    concepts = json.loads((ROOT / "grading_ontology/engineering_concepts.json").read_text())
    all_ont = {
        normalize_text(str(alias))
        for row in concepts.get("concepts", [])
        for alias in row.get("aliases", [])
    }
    fa = json.loads((ROOT / "rubrics/topic_packs" / TOPIC_ID / "fact_anchor.json").read_text())
    for anchor in fa["anchors"]:
        for field in ("keywords", "core_terms"):
            for term in anchor.get(field, []):
                key = normalize_text(term)
                assert key not in ont_idx, (anchor["anchor_id"], field, term)
                assert key not in all_ont, (anchor["anchor_id"], field, term)


def test_strong_and_shallow_synthetic_answers() -> None:
    strong_answer = (
        "1. 전압 변동, 역조류, 플리커 및 주파수 변동\n"
        "태양광 일사량 급변(구름 이동)과 풍력 풍속·타워섀도·스위칭 변동으로 출력이 간헐적으로 변한다. "
        "R/X 비가 큰 배전선로에 역조류가 유입되면 ΔV≈(PR+QX)/V 관계로 정상상태 전압 상승·변동과 순시 전압강하/상승(Sag/Swell), "
        "플리커(Pst, Plt)가 발생한다.\n"
        "인버터 기반 신재생에너지(IBR) 비중 증가로 계통 등가 회전관성이 저하되면 수급 불균형 시 주파수 변화율(RoCoF)과 편차가 확대된다. "
        "상용 AC 계통은 그리드 코드에 따라 60±0.2 Hz 수준의 매우 좁은 범위로 주파수를 유지한다.\n"
        "2. 고조파, 직류분 유입, 전압 불평형 및 보호 요건\n"
        "계통연계 PCS/인버터의 PWM 스위칭과 데드타임으로 5·7·11·13차 등 고조파와 상호고조파 및 직류분 전류 유입이 발생하며, "
        "LCL 필터·진상 콘덴서·계통 임피던스와 결합해 병렬/직렬 공진, 변압기 직류편자·과열 및 계전기 오동작을 유발한다.\n"
        "단상 태양광의 특정 상 편중으로 3상 전압 불평형(V2/V1)이 생긴다. "
        "정전 시 안전을 위한 단독운전 방지(IEC 62116) 보호, 전압강하 시 무효전력 지원과 연계를 유지하는 FRT/LVRT 및 Volt-VAR 역률 제어가 필수적이다.\n"
        "3. 전력품질 감시 계측 항목 및 표준 측정 방법\n"
        "PCC에서 전압·전류 True RMS(반주기 Urms(1/2)), 주파수, 전압 THD(현재 기본파 기준)와 전류 TDD(최대수요부하전류 IL 기준), "
        "플리커(Pst, Plt), 전압 불평형률(V2/V1), 유효전력(P)·무효전력(Q)·역률(PF)·직류분 유입을 계측한다.\n"
        "광대역 PT/CT·로고스키 코일·홀센서와 안티앨리어싱 필터, PLL 또는 GPS/PTP 시간동기화 동시 고속 ADC 샘플링을 구성하고, "
        "IEC 61000-4-30 Class A(10/12주기·10분·2시간 집계), IEC 61000-4-7(200 ms DFT/FFT), IEC 61000-4-15 디지털 플리커미터 규격으로 분석한다.\n"
        "4. 계통 임피던스 평가 및 환류 대책\n"
        "60 Hz 전력계통은 고주파 전송선로의 반사계수 정합이 아니라 단락용량/SCR, 선로 임피던스(R/X 비), PCC 전압 변동 및 고조파 임피던스 공진으로 평가한다. "
        "계측 결과는 Volt-VAR/Volt-Watt 제어, LCL·AHF 필터, STATCOM/SVC/ESS 협조 및 IEEE 519·IEEE 1547 기준 검증으로 환류한다."
    )
    strong = grade_deterministically(
        question_text=MAIN_QUESTION,
        answer_text=strong_answer,
        qualitative_de_mode="off",
    )
    assert strong["topic_id"] == TOPIC_ID
    statuses = _status_map(strong)
    assert ALL_SEVEN_ANCHORS <= set(statuses)
    assert all(statuses[a] == "SATISFIED" for a in ALL_SEVEN_ANCHORS), statuses
    assert sum(1 for v in statuses.values() if v == "WRONG") == 0
    assert strong["verdict"] in {"PASS", "PRACTICAL_TARGET", "HIGH_SCORE"}

    shallow = grade_deterministically(
        question_text=MAIN_QUESTION,
        answer_text="신재생 발전은 친환경적이고 전력품질 관리가 중요하다.",
        qualitative_de_mode="off",
    )
    assert shallow["topic_id"] == TOPIC_ID
    assert shallow["verdict"] == "FAIL"
    assert shallow["total_score"] < 10.0


@pytest.mark.parametrize(
    "wrong_sentence,target_error_req,expected_code",
    [
        (
            "상용 AC 전력계통은 정상 운전에서 60Hz±10%를 유지하고 있다.",
            "rgpq_err_grid_frequency_tolerance_overwide",
            "RGPQ_GRID_FREQUENCY_TOLERANCE_OVERWIDE",
        ),
        (
            "반사 계수 = (Z_L - Z_0) / (Z_L + Z_0)이므로 선로의 특성 임피던스와 발전소 특성 임피던스를 같도록 유지해야 한다.",
            "rgpq_err_power_grid_rf_impedance_reflection_conflation",
            "RGPQ_POWER_GRID_RF_IMPEDANCE_REFLECTION_CONFLATION",
        ),
        (
            "TDD는 현재 기본파 전류를 분모로 하고 THD는 최대수요부하전류를 분모로 계산한다.",
            "rgpq_err_tdd_thd_denominator_inverted",
            "RGPQ_TDD_THD_DENOMINATOR_INVERTED",
        ),
        (
            "정전 시 태양광 발전기가 단독운전 방지 보호 없이 계속 공급해도 안전하다.",
            "rgpq_err_no_grid_code_or_anti_islanding",
            "RGPQ_NO_GRID_CODE_OR_ANTI_ISLANDING",
        ),
    ],
)
def test_misconceptions_trigger_separated_wrong_and_invariant_finding(
    wrong_sentence: str,
    target_error_req: str,
    expected_code: str,
) -> None:
    bad = grade_deterministically(
        question_text=MAIN_QUESTION,
        answer_text=wrong_sentence,
        qualitative_de_mode="off",
    )
    bad_rows = {row["requirement_id"]: row for row in bad["requirements"]}
    assert target_error_req in bad_rows
    assert bad_rows[target_error_req]["status"] == "WRONG"
    assert bad_rows[target_error_req].get("evidence_text")
    assert isinstance(bad_rows[target_error_req].get("source_span"), dict)
    finding_codes = {
        row["invariant_code"]
        for row in bad["logic_check_evaluation"]["findings"]
    }
    assert expected_code in finding_codes

    safe = grade_deterministically(
        question_text=MAIN_QUESTION,
        answer_text=f"오해 예시: '{wrong_sentence}' 라고 볼 수 없다.",
        qualitative_de_mode="off",
    )
    assert target_error_req not in _status_map(safe)
    safe_codes = {
        row["invariant_code"]
        for row in safe["logic_check_evaluation"]["findings"]
    }
    assert expected_code not in safe_codes


def test_contrast_guard_prevents_rf_reflection_false_positive() -> None:
    contrast_answer = (
        "60Hz 전력계통 연계는 반사계수 (Z_L-Z_0)/(Z_L+Z_0) 정합이 아니라 "
        "단락용량(SCR)과 R/X 비 및 고조파 임피던스로 평가한다."
    )
    grade = grade_deterministically(
        question_text=MAIN_QUESTION,
        answer_text=contrast_answer,
        qualitative_de_mode="off",
    )
    assert "rgpq_err_power_grid_rf_impedance_reflection_conflation" not in _status_map(grade)
    assert grade["logic_check_evaluation"]["findings"] == []


def test_mixed_answer_preserves_positive_credit_and_applies_ceiling() -> None:
    mixed_answer = (
        "1. 발생 문제\n"
        "AC 전력 계통은 60Hz±10%를 유지하고 있으며 태양광과 풍력 출력 간헐성으로 주파수가 흔들린다.\n"
        "선로의 특성 임피던스와 발전소 특성 임피던스가 일치하지 않으면 반사가 발생한다.\n"
        "2. 계측 항목 및 방법\n"
        "Fourier Transform으로 고조파 차수를 확인하고 전압 True RMS와 THD, 전류 TDD를 IEEE 519 기준으로 비교한다.\n"
        "유효전력과 무효전력 및 역률을 감시하고 조상기와 ESS를 활용한다."
    )
    grade = grade_deterministically(
        question_text=MAIN_QUESTION,
        answer_text=mixed_answer,
        qualitative_de_mode="off",
    )
    statuses = _status_map(grade)
    assert grade["topic_id"] == TOPIC_ID
    assert statuses["rgpq_err_grid_frequency_tolerance_overwide"] == "WRONG"
    assert statuses["rgpq_err_power_grid_rf_impedance_reflection_conflation"] == "WRONG"
    assert statuses["rgpq_05_pq_monitoring_parameters_rms_thd_tdd_flicker_unbalance_power"] in {"PARTIAL", "SATISFIED"}
    assert grade["deterministic_score"]["applied_ceiling"] is not None
    assert grade["deterministic_score"]["applied_ceiling"] <= 15.0
    assert grade["total_score"] <= 15.0
