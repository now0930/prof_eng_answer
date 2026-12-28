"""Synthetic regression tests for the 6 repaired/added power electronics Topic Packs."""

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

PSW_ID = "power_semiconductor_switching_device_characteristics"
RSC_ID = "rectifier_source_inductance_commutation_overlap"
PEWF_ID = "power_electronics_waveform_rms_fourier_foundations"
DCDC_ID = "nonisolated_dc_dc_converter_buck_boost_cuk_design"
VSI_ID = "voltage_source_inverter_half_bridge_three_phase_pwm"
REP_ID = "renewable_energy_power_conversion_wind_pv_mppt_fuel_cell_ess"

ALL_SIX_TOPICS = (PSW_ID, RSC_ID, PEWF_ID, DCDC_ID, VSI_ID, REP_ID)
EXISTING_PE_ID = "power_electronics_converters_motor_drive_control"


def _status_map(grade: dict) -> dict[str, str]:
    return {row["requirement_id"]: row["status"] for row in grade["requirements"]}


@pytest.mark.parametrize(
    "topic_id,question,expected_anchors,strong_answer,shallow_answer",
    [
        (
            PSW_ID,
            "전력반도체 스위칭 소자의 특성과 선정 기준에 대하여 설명하시오.",
            {f"{PSW_ID}_a0{i}" for i in range(1, 6)},
            (
                "이상적 스위치는 ON 시 V=0, OFF 시 I=0으로 무손실이나 실제 소자는 도통손실(Irms²·RDS(on), Von·Iavg)과 "
                "스위칭손실((Eon+Eoff)·fs)이 발생하며 주파수 상승 시 필터 크기가 줄어드는 트레이드오프가 있다. "
                "PN 다이오드는 소수 캐리어 저장전하 때문에 역회복 전류가 흐르며 trr, IRRM, 적분 면적 Qrr을 함께 확인하고 쇼트키는 역회복이 매우 작다. "
                "다이오드는 비제어, SCR과 TRIAC은 유지전류 이하 소호가 필요한 반제어, GTO(역게이트 전류)와 BJT(전류제어)·MOSFET/IGBT(전압제어 절연게이트)는 완전제어다. "
                "MOSFET은 고주파·저중전압에 유리하고 IGBT는 고전압·대전류에 유리하나 턴오프 꼬리전류가 있다. "
                "SOA(안전 동작 영역)는 정전력선·펄스 폭·열폭주·2차 항복을 반영하므로 600 V와 50 A를 동시에 인가할 수 없다."
            ),
            "전력반도체 스위칭 소자는 정류와 변환에 쓰인다.",
        ),
        (
            RSC_ID,
            "정류기 전원 인덕턴스와 커뮤테이션 중첩에 대하여 설명하시오.",
            {f"{RSC_ID}_a0{i}" for i in range(1, 6)},
            (
                "전원 및 변압기 누설 인덕턴스(Ls) 때문에 v=L·di/dt로 전류가 순간 반전되지 못하여 전류 연속성에 의해 커뮤테이션 중첩이 발생한다. "
                "기존 경로와 새 경로가 중복각 μ 동안 동시 도통하며, 점호 지연각 α·R-L 소호각 β·중복각 μ는 서로 다르다. "
                "중첩 구간에 출력전압 노치가 생겨 평균 직류 출력전압이 감소하며, 일정 Io 단상 브리지에서는 Vo=(2Vm/π)(1-IoXs/Vm)이고 3상 브리지 식과 혼용하지 않는다. "
                "중복각이 커지면 입력전류 왜곡·고조파·역률 저하와 소자 전류 스트레스·스위칭 손실·발열이 증가한다. "
                "배선 인덕턴스 최소화, 스너버·소자 정격 검토 및 오실로스코프·전류 프로브로 전압·전류 파형을 동시 측정해 해석한다."
            ),
            "정류기에 인덕턴스가 있으면 파형이 바뀐다.",
        ),
        (
            PEWF_ID,
            "전력전자공학에서 평균값과 실효값(RMS)의 물리적 의미 차이와 저항 발열 평가에 RMS가 필수적인 이유, 그리고 비정현파 푸리에급수 해석을 설명하시오.",
            {
                "pewf_02_average_value_vs_rms_definition_and_physical_meaning",
                "pewf_03_rms_thermal_power_and_current_rating_significance",
                "pewf_04_nonsinusoidal_fourier_series_dc_fundamental_harmonics",
                "pewf_05_fourier_analysis_power_loss_and_filter_design_application",
            },
            (
                "평균값(Xavg)은 직류 성분을, 실효값(RMS)은 저항에 동일 평균 열효과를 만드는 등가 직류값을 의미하며 대칭 교류는 평균이 0이어도 실효값은 0이 아니다. "
                "저항 평균전력은 P=Irms²·R이므로 발열과 도체 전류 용량 평가에는 실효전류가 필수이고 평균전류는 전하 전달량 평가에 상호 보완적으로 쓴다. "
                "비정현파는 푸리에급수로 직류·기본파·고조파로 분해되며 짝수·홀수 고조파 유무는 파형 대칭성에 따라 달라진다. "
                "필터 설계와 스펙트럼 분석의 기초지만 고조파 전력·손실 계산에는 전압·전류 위상관계와 부하 주파수 특성을 함께 고려해야 한다."
            ),
            "RMS와 푸리에급수는 전력전자 파형을 분석하는 도구다.",
        ),
        (
            DCDC_ID,
            "비절연형 DC-DC 컨버터(Buck, Boost, Buck-Boost, Cuk)의 Volt-Second 평형 기반 CCM/DCM 전압이득 유도와 강압형 인덕터·커패시터 설계 절차를 설명하시오.",
            {
                "dcdc_01_topology_classification_and_steady_state_assumptions",
                "dcdc_02_inductor_capacitor_volt_second_and_current_second_balance",
                "dcdc_03_buck_converter_ccm_and_dcm_voltage_gain",
                "dcdc_04_boost_converter_ccm_and_dcm_voltage_gain",
                "dcdc_05_buck_boost_and_cuk_converter_polarity_and_gain",
                "dcdc_06_buck_inductor_ripple_ratio_and_ccm_bcm_design",
                "dcdc_07_output_capacitor_ripple_and_component_ratings",
            },
            (
                "비절연형 Buck(강압)·Boost(승압)·Buck-Boost·Cuk은 이상적 소자와 주기적 정상상태 CCM 가정에서 유도하며 DCM 휴지 구간은 별도로 반영한다. "
                "한 주기 Volt-Second 평형(인덕터 평균전압 0)과 Current-Second 평형(커패시터 평균전류 0)을 적용한다. "
                "Buck은 CCM에서 Vo/Vi=D, DCM에서 Vo/Vi=D/Da이다. "
                "Boost는 CCM에서 Vo/Vi=1/(1-D), DCM에서 Vo/Vi=Da/(Da-D)이며 실제 손실 때문에 무한 승압이 불가능하다. "
                "기본 Buck-Boost와 Cuk(중간 커패시터 C1 에너지 전달)은 출력이 반전되며 Vo/Vi=-D/(1-D)(D<0.5 강압, D>0.5 승압)이다. "
                "강압형 설계에서는 리플률 r=ΔIL/IL(CCM r<2, BCM r=2)로 Imax, Imin과 L을 구하고 L>LBCM=R(1-D)/(2fsw)을 검증한다. "
                "출력 커패시터 리플 ΔvC=ΔIL/(8·C·fsw) 외에 실제 ESR 추가 리플, 인덕터 포화전류 및 IL,rms 발열과 차단전압 정격을 검토한다."
            ),
            "DC-DC 컨버터는 직류 전압을 변환한다.",
        ),
        (
            VSI_ID,
            "단상 하프 브리지 전압원 인버터의 RL 부하 응답, 구형파 제어와 SPWM·과변조 특성 및 3상 전압원 인버터(6-스텝·SVPWM·SHE) 변조 기법을 설명하시오.",
            {
                "vsi_01_vsi_csi_dc_link_and_half_bridge_operation",
                "vsi_02_rl_load_response_and_time_constant",
                "vsi_03_square_wave_vs_spwm_modulation_and_overmodulation",
                "vsi_04_three_phase_six_step_conduction_and_voltage_relations",
                "vsi_05_space_vector_pwm_svpwm_synthesis",
                "vsi_06_selective_harmonic_elimination_she_and_triplen_boundary",
                "vsi_07_vsi_current_control_methods",
            },
            (
                "VSI는 DC 링크 커패시터로 일정 전압을, CSI는 인덕터로 일정 전류를 유지하며 하프 브리지는 ±Vdc/2 출력 시 암 단락 방지 데드타임·역병렬 다이오드·중점 균형을 고려한다. "
                "RL 부하(v=Ri+L·di/dt)는 시정수 τ=L/R로 지수 응답(36.8%)하며 전압 반전 시 전류는 불연속이 아니므로 구간별 초기 전류로 해석한다. "
                "구형파(THD 약 48.3%) 대비 SPWM은 변조비 ma, mf로 제어하며 선형 영역(ma≤1) 이후 과변조(ma>1)에서는 비선형과 저차 고조파가 증가한다. "
                "3상 6-스텝(180° 도통)에서 극전압 RMS는 Vdc/2, 선간전압 RMS는 √(2/3)·Vdc, 기본파 RMS는 (√6/π)·Vdc이며 대칭 Y부하에서 Van=Vao-Vno이다. "
                "SVPWM은 정지 αβ 평면에서 인접 유효 벡터 두 개와 영벡터(000, 111) 시간을 Ts=Tx+Ty+Tz로 배분한다. "
                "SHE(선택적 고조파 소거)는 독립 스위칭각 K개로 기본파와 K-1개 고조파를 소거하며 대칭 3상 선간전압의 3배수는 상쇄되지만 극전압 Vao의 3배수는 남을 수 있다. "
                "VSI 전류제어에는 히스테리시스, 삼각파 비교, 예측 전류제어가 있다."
            ),
            "인버터는 직류를 교류로 바꾼다.",
        ),
        (
            REP_ID,
            "신재생에너지 전력변환 시스템에서 풍력(베츠 한계·PMSG), 태양광 MPPT(P&O·IncCond·듀티비), 연료전지 6종, ESS(BMS·PCS·PMS·양방향 컨버터)를 설명하시오.",
            {
                "rep_01_wind_power_betz_limit_tsr_and_pitch_control",
                "rep_02_wind_generator_pmsg_dfig_and_power_conversion",
                "rep_03_pv_characteristics_and_mppt_po_inccond",
                "rep_04_mppt_converter_stage_and_duty_ratio_control",
                "rep_05_fuel_cell_electrochemistry_types_and_power_conditioning",
                "rep_06_ess_bms_pcs_pms_hierarchy_and_roles",
                "rep_07_ess_bidirectional_dc_dc_and_grid_tie_inverter_integration",
            },
            (
                "바람 동력은 P=½ρAv³이며 베츠 한계는 Cp≤16/27≈59.3%이고 가변속 터빈은 주속비(TSR) 유지와 정격 이상 피치 제어로 출력을 조절한다. "
                "PMSG(영구자석 동기발전기)는 여자 전원이 불필요하며 다극 저속 구성 시 기어박스를 생략·단축할 수 있으나 크기·무게·자석 비용과 비교해야 하고, DFIG와 구분되며 정류·DC-DC·계통측 인버터를 거친다. "
                "태양전지는 일사량·온도·부분 음영(다중 국소 최대점)에 영향을 받으며, MPPT 중 P&O는 전압 섭동(진동 오차 주의), IncCond는 I/V+dI/dV=0 부호로 판정한다. "
                "실제 조작 인자는 DC-DC 컨버터 단계 듀티비(또는 Vref) 지령이며 토폴로지에 따라 PV 전압 증감 방향이 달라진다. "
                "연료전지는 2H₂+O₂→2H₂O 단방향 발전으로 AFC, PAFC, MCFC, SOFC, PEMFC, DMFC 6종으로 나뉘며 승압 DC-DC(인터리브드 가능)와 인버터로 연계한다. "
                "배터리 ESS는 BMS(전압·전류·온도·SOC/SOH 추정·셀 밸런싱·과충전/과방전/열 보호), PCS(양방향 AC↔DC 변환), PMS(상위 충·방전 스케줄러·지령자)의 계층 구조로 동작한다. "
                "양방향 DC-DC는 비절연 인터리브드(리플 저감)와 절연형 DAB(듀얼 액티브 브리지) 중 선정하며 계통연계 인버터는 동기화와 보호 조건을 만족해야 한다."
            ),
            "풍력과 태양광과 ESS는 신재생에너지 시스템이다.",
        ),
    ],
)
def test_power_electronics_packs_route_and_grade(
    topic_id: str,
    question: str,
    expected_anchors: set[str],
    strong_answer: str,
    shallow_answer: str,
) -> None:
    route = route_question_topics(question)
    assert route["status"] == "ROUTED"
    assert route["primary_topic_id"] == topic_id

    strong = grade_deterministically(
        question_text=question,
        answer_text=strong_answer,
        qualitative_de_mode="off",
    )
    assert strong["topic_id"] == topic_id
    statuses = _status_map(strong)
    assert expected_anchors <= set(statuses)
    assert all(statuses[a] == "SATISFIED" for a in expected_anchors), statuses
    assert sum(1 for v in statuses.values() if v == "WRONG") == 0
    assert strong["verdict"] in {"PASS", "PRACTICAL_TARGET", "HIGH_SCORE"}

    shallow = grade_deterministically(
        question_text=question,
        answer_text=shallow_answer,
        qualitative_de_mode="off",
    )
    assert shallow["topic_id"] == topic_id
    assert shallow["verdict"] == "FAIL"
    assert shallow["total_score"] < 10.0


@pytest.mark.parametrize(
    "question,wrong_sentence,target_anchor",
    [
        # PSW-E001..E004
        (
            "전력반도체 스위칭 소자의 특성과 선정 기준에 대하여 설명하시오.",
            "600 V, 50 A 정격 MOSFET은 600 V와 50 A를 동시에 인가해서 사용할 수 있다.",
            f"{PSW_ID}_a05",
        ),
        (
            "전력반도체 스위칭 소자의 특성과 선정 기준에 대하여 설명하시오.",
            "일반 SCR은 게이트 신호만 제거하면 즉시 턴오프할 수 있다.",
            f"{PSW_ID}_a03",
        ),
        (
            "전력반도체 스위칭 소자의 특성과 선정 기준에 대하여 설명하시오.",
            "Qrr이 작으려면 IRRM과 trr이 둘 다 반드시 작아야 한다.",
            f"{PSW_ID}_a02",
        ),
        (
            "전력용 반도체 스위치의 SOA(안전 동작 영역), 다이오드 역회복(Qrr), MOSFET 바디 다이오드 및 SiC/GaN 소자 특성을 설명하시오.",
            "MOSFET 바디 다이오드는 역회복이 전혀 없다.",
            f"{PSW_ID}_a06",
        ),
        # RSC-E001..E004
        (
            "정류기 전원 인덕턴스와 커뮤테이션 중첩에 대하여 설명하시오.",
            "중복각 μ는 점호각 α와 동일한 값이다.",
            f"{RSC_ID}_a02",
        ),
        (
            "정류기 전원 인덕턴스와 커뮤테이션 중첩에 대하여 설명하시오.",
            "커뮤테이션 중첩이 발생하면 평균 직류 출력전압이 이상 정류기보다 증가한다.",
            f"{RSC_ID}_a03",
        ),
        (
            "단상 반파·전파 정류기의 R, R-L, 커패시터 필터, 큰 L 부하별 파형과 SCR 위상제어 브리지 및 AC-AC 컨버터(AC 전압제어기·사이클로컨버터)를 비교 설명하시오.",
            "커패시터 필터를 붙이면 다이오드 전류가 펄스 없는 매끈한 정현파가 된다.",
            f"{RSC_ID}_a06",
        ),
        (
            "단상 반파·전파 정류기의 R, R-L, 커패시터 필터, 큰 L 부하별 파형과 SCR 위상제어 브리지 및 AC-AC 컨버터(AC 전압제어기·사이클로컨버터)를 비교 설명하시오.",
            "AC 전압제어기는 출력 주파수를 자유롭게 변환할 수 있다.",
            f"{RSC_ID}_a07",
        ),
        # PEWF-E001..E003
        (
            "전력전자공학에서 평균값과 실효값(RMS)의 물리적 의미 차이와 저항 발열 평가에 RMS가 필수적인 이유, 그리고 비정현파 푸리에급수 해석을 설명하시오.",
            "대칭 교류는 평균값이 0이므로 실효값과 발열도 0이다.",
            "pewf_02_average_value_vs_rms_definition_and_physical_meaning",
        ),
        (
            "전력전자공학에서 평균값과 실효값(RMS)의 물리적 의미 차이와 저항 발열 평가에 RMS가 필수적인 이유, 그리고 비정현파 푸리에급수 해석을 설명하시오.",
            "모든 비정현파는 대칭과 무관하게 홀수차 고조파만 존재한다.",
            "pewf_04_nonsinusoidal_fourier_series_dc_fundamental_harmonics",
        ),
        (
            "전력전자공학에서 평균값과 실효값(RMS)의 물리적 의미 차이와 저항 발열 평가에 RMS가 필수적인 이유, 그리고 비정현파 푸리에급수 해석을 설명하시오.",
            "전압·전류 위상관계는 무시하고 고조파 크기만으로 모든 전력과 손실을 계산한다.",
            "pewf_05_fourier_analysis_power_loss_and_filter_design_application",
        ),
        # DCDC-E001..E004
        (
            "Buck 및 Boost 컨버터의 CCM과 DCM 동작 원리, 전압이득 비교 및 실제 승압 한계를 설명하시오.",
            "Buck의 CCM 전압이득은 1/(1-D)이다.",
            "dcdc_03_buck_converter_ccm_and_dcm_voltage_gain",
        ),
        (
            "Buck 및 Boost 컨버터의 CCM과 DCM 동작 원리, 전압이득 비교 및 실제 승압 한계를 설명하시오.",
            "DCM에서도 CCM 전압이득 식이 그대로 정확히 성립한다.",
            "dcdc_01_topology_classification_and_steady_state_assumptions",
        ),
        (
            "비절연형 DC-DC 컨버터(Buck, Boost, Buck-Boost, Cuk)의 Volt-Second 평형 기반 CCM/DCM 전압이득 유도와 강압형 인덕터·커패시터 설계 절차를 설명하시오.",
            "기본 Buck-Boost 컨버터는 출력 극성이 비반전이다.",
            "dcdc_05_buck_boost_and_cuk_converter_polarity_and_gain",
        ),
        (
            "비절연형 DC-DC 컨버터(Buck, Boost, Buck-Boost, Cuk)의 Volt-Second 평형 기반 CCM/DCM 전압이득 유도와 강압형 인덕터·커패시터 설계 절차를 설명하시오.",
            "실제 Boost 컨버터는 무한대 출력전압을 얻을 수 있다.",
            "dcdc_04_boost_converter_ccm_and_dcm_voltage_gain",
        ),
        # VSI-E001..E004
        (
            "단상 하프 브리지 VSI의 데드타임·커패시터 중점 균형, RL 부하 시정수(τ=L/R) 응답 및 SPWM 선형 영역과 과변조 왜곡을 설명하시오.",
            "VSI는 DC 링크 인덕터로 일정 전류를 유지한다.",
            "vsi_01_vsi_csi_dc_link_and_half_bridge_operation",
        ),
        (
            "단상 하프 브리지 VSI의 데드타임·커패시터 중점 균형, RL 부하 시정수(τ=L/R) 응답 및 SPWM 선형 영역과 과변조 왜곡을 설명하시오.",
            "데드타임 없이 상하단 스위치를 동시 턴온해도 안전하다.",
            "vsi_01_vsi_csi_dc_link_and_half_bridge_operation",
        ),
        (
            "단상 하프 브리지 VSI의 데드타임·커패시터 중점 균형, RL 부하 시정수(τ=L/R) 응답 및 SPWM 선형 영역과 과변조 왜곡을 설명하시오.",
            "SPWM 과변조 영역에서도 선형 비례하며 저차 고조파가 항상 감소한다.",
            "vsi_03_square_wave_vs_spwm_modulation_and_overmodulation",
        ),
        (
            "3상 전압원 인버터의 6-스텝 극전압·선간전압 실효값 관계, 공간벡터 PWM(SVPWM)과 선택적 고조파 소거(SHE)의 차이 및 전류제어 방식을 설명하시오.",
            "대칭 3상에서 극전압의 3배수 고조파도 항상 사라진다.",
            "vsi_06_selective_harmonic_elimination_she_and_triplen_boundary",
        ),
        # REP-E001..E004
        (
            "풍력 발전의 베츠 한계와 PMSG 구조 및 태양광 MPPT(P&O·IncCond)의 듀티비 제어 원리를 설명하시오.",
            "풍력 터빈은 베츠 한계를 초과해 바람 에너지를 추출할 수 있다.",
            "rep_01_wind_power_betz_limit_tsr_and_pitch_control",
        ),
        (
            "배터리 ESS의 BMS, PCS, PMS 계층 역할과 양방향 DC-DC 컨버터(인터리브드·DAB) 및 계통 연계 인버터 통합을 설명하시오.",
            "ESS 상위 제어기는 PMC이다.",
            "rep_06_ess_bms_pcs_pms_hierarchy_and_roles",
        ),
        (
            "배터리 ESS의 BMS, PCS, PMS 계층 역할과 양방향 DC-DC 컨버터(인터리브드·DAB) 및 계통 연계 인버터 통합을 설명하시오.",
            "BMS는 셀 전압만 감시한다.",
            "rep_06_ess_bms_pcs_pms_hierarchy_and_roles",
        ),
        (
            "풍력 발전의 베츠 한계와 PMSG 구조 및 태양광 MPPT(P&O·IncCond)의 듀티비 제어 원리를 설명하시오.",
            "모든 PMSG는 예외 없이 항상 기어리스 구조다.",
            "rep_02_wind_generator_pmsg_dfig_and_power_conversion",
        ),
    ],
)
def test_misconceptions_flagged_wrong_unless_quoted_or_negated(
    question: str,
    wrong_sentence: str,
    target_anchor: str,
) -> None:
    bad = grade_deterministically(
        question_text=question,
        answer_text=wrong_sentence,
        qualitative_de_mode="off",
    )
    assert _status_map(bad)[target_anchor] == "WRONG"

    safe = grade_deterministically(
        question_text=question,
        answer_text=f"오해 예시: '{wrong_sentence}' 라고 볼 수 없다.",
        qualitative_de_mode="off",
    )
    assert _status_map(safe)[target_anchor] != "WRONG"


@pytest.mark.parametrize(
    "question",
    [
        "정류기와 인버터의 변환 방향을 비교하시오.",
        "전력변환기의 AC-DC, DC-DC, DC-AC 및 AC-AC 변환 원리와 적용을 설명하시오.",
        "다이오드, SCR, IGBT 및 MOSFET의 제어 특성과 전력변환기 내 역할을 비교하시오.",
        "정류기의 위상제어와 PWM DC-DC 변환의 출력제어 원리 및 파형·손실 특성을 설명하시오.",
        "전압원 인버터와 전류원 인버터의 차이, PWM의 기능 및 주요 설계 고려사항을 설명하시오.",
        "유도전동기의 가변속 구동에서 V/f 제어와 자속기준 벡터제어의 목적·원리·적용상 차이를 설명하시오.",
        "전력변환기 및 전동기 구동설비의 고조파, 효율, 열, EMC·보호와 시운전 고려사항을 설명하시오.",
    ],
)
def test_existing_power_electronics_exclusive_contracts_preserved(question: str) -> None:
    route = route_question_topics(question)
    assert route["primary_topic_id"] == EXISTING_PE_ID
    assert route["source"] == "exclusive_question_contract"


def test_nearby_existing_owners_preserved() -> None:
    cases = [
        (
            "유도전동기의 d-q 좌표변환과 회전좌표계 등가회로에 대하여 설명하시오.",
            "induction_motor_dq_reference_frame_equivalent_circuit",
        ),
        (
            "산업용 무선 통신(WirelessHART, ISA100.11a)의 신뢰성 확보 원리(TDMA, 채널 호핑, 메쉬)와 두 표준의 차이를 설명하시오.",
            "industrial_wireless_hart_isa100",
        ),
        (
            "전동기 회전속도 센서의 encoder 선정과 계측오차를 설명하시오.",
            "speed_rotation_measurement_encoder_proximity_tachometer_selection_error",
        ),
    ]
    for question, expected_owner in cases:
        route = route_question_topics(question)
        assert route["primary_topic_id"] == expected_owner
        assert route["primary_topic_id"] not in ALL_SIX_TOPICS


def test_zero_ontology_collisions_and_zero_wireless_residue() -> None:
    ont_idx = _ontology_anchor_alias_index()
    concepts = json.loads((ROOT / "grading_ontology/engineering_concepts.json").read_text())
    all_ont = {
        normalize_text(str(alias))
        for row in concepts.get("concepts", [])
        for alias in row.get("aliases", [])
    }

    for tid in ALL_SIX_TOPICS:
        pdir = ROOT / "rubrics/topic_packs" / tid
        fa = json.loads((pdir / "fact_anchor.json").read_text())
        for anchor in fa["anchors"]:
            for field in ("keywords", "core_terms"):
                for term in anchor.get(field, []):
                    key = normalize_text(term)
                    assert key not in ont_idx, (tid, anchor["anchor_id"], field, term)
                    assert key not in all_ont, (tid, anchor["anchor_id"], field, term)

        if tid in (PSW_ID, RSC_ID):
            for fn in (
                "README.md",
                "fact_anchor.json",
                "logic_check.json",
                "model_answer.json",
                "topic_importance.json",
            ):
                low = (pdir / fn).read_text(encoding="utf-8").casefold()
                for forbidden in ("wirelesshart", "isa100", "tdma", "사이트 서베이", "채널 호핑", "블랙리스팅"):
                    assert forbidden not in low, (tid, fn, forbidden)
