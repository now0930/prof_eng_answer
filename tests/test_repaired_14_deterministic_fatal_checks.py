"""Regression tests for 28 bounded deterministic fatal rules across 14 repaired packs."""

from __future__ import annotations

import json
from pathlib import Path
import re

import pytest

from grading.evidence.logic_check_evaluator import evaluate_logic_checks

ROOT = Path(__file__).resolve().parents[1]
PACKS_DIR = ROOT / "rubrics" / "topic_packs"

RULE_THREE_WAY_CASES = [
    ('camera_lidar_radar_perception_sensor_fusion_autonomous', 'clr_e001_lidar_weather_immune', 'LiDAR는 안개와 폭우에서도 감쇠 없이 레이더와 동일하게 투과한다.', 'LiDAR는 안개와 폭우에서도 감쇠 없이 레이더와 동일하게 투과하지 않는다.', 'LiDAR는 안개·폭우에서 미 산란 감쇠에 취약하므로 악천후에 강한 77 GHz 레이더와 융합한다.'),
    ('camera_lidar_radar_perception_sensor_fusion_autonomous', 'clr_e002_no_sync_fusion', '캘리브레이션과 시간 동기화 없이도 융합 정합이 자동으로 보장된다.', '캘리브레이션과 시간 동기화 없이도 융합 정합이 자동으로 보장되지 않는다.', '다중 센서 융합 전에는 외부 캘리브레이션과 PTP/PPS 시간 동기화, Deskewing이 필수이다.'),
    ('energy_harvesting_transduction_methods_power_management', 'eh_e001_teg_no_deltat', '열전 하베스터는 온도차 없이도 절대 온도만으로 연속 발전한다.', '열전 하베스터는 온도차 없이 절대 온도만으로 연속 발전할 수 없다.', 'TEG는 열원과 히트싱크 사이의 충분한 온도차(ΔT)와 열저항 정합으로 직류 전압을 생성한다.'),
    ('energy_harvesting_transduction_methods_power_management', 'eh_e002_energy_perpetual_deficit', '수확 전력이 부족해도 저장소자만 키우면 영구 자급 운전이 가능하다.', '수확 전력이 부족하면 저장소자만 키우면 영구 자급 운전이 가능하지 않다.', '듀티 사이클링으로 평균 소비전력을 평균 수확 전력 이하로 유지해야 자급 운전이 성립한다.'),
    ('psd_position_sensitive_detector_principle_applications', 'psd_e001_multi_spot_separation', 'PSD는 여러 광스폿을 개별 좌표로 분리 출력한다.', 'PSD는 여러 광스폿을 개별 좌표로 분리 출력할 수 없다.', 'PSD는 단일 광점의 무게중심을 고속 출력하며 다중 스폿 분리는 CCD/CMOS가 적합하다.'),
    ('psd_position_sensitive_detector_principle_applications', 'psd_e002_immune_to_background_light', '비균일 배경광이나 암전류가 유입돼도 위치 오차가 0이다.', '비균일 배경광이나 암전류가 유입돼도 위치 오차가 0이라고 볼 수 없다.', '외란광·암전류 오프셋 저감을 위해 광학 대역통과 필터와 변조 동기 검파를 병행한다.'),
    ('ram_memory_architecture_timing_reliability_design', 'ram_e001_dram_no_refresh', 'DRAM은 리프레시 없이도 데이터를 영구 유지한다.', 'DRAM은 리프레시 없이 데이터를 영구 유지할 수 없다.', 'DRAM은 커패시터 누설 보상용 리프레시(tREFI/tRFC)와 파괴적 읽기 후 재기록이 필수이다.'),
    ('ram_memory_architecture_timing_reliability_design', 'ram_e002_parity_corrects_bit', '단순 1비트 패리티 코드만으로 오류를 자동 교정한다.', '단순 1비트 패리티 코드만으로 오류를 자동 교정할 수 없다.', '패리티는 1비트 오류 검출 전용이며 단일 비트 교정에는 SECDED ECC를 사용한다.'),
    ('robot_manipulator_degrees_of_freedom_kinematics_workspace', 'rob_e001_torque_inverse_jacobian', '정적 말단 힘과 관절 토크 관계는 τ = J⁻¹·F이다.', 'τ = J⁻¹·F가 아니라 가상일 원리에 따라 τ = Jᵀ·F이다.', '야코비안 전치행렬을 사용하여 정적 관절 토크는 τ = Jᵀ·F로 계산한다.'),
    ('robot_manipulator_degrees_of_freedom_kinematics_workspace', 'rob_e002_ik_always_unique', '6축 매니퓰레이터 역기구학은 항상 유일해를 갖는다.', '6축 매니퓰레이터 역기구학은 항상 유일해를 갖지 않는다.', '역기구학은 복수 해가 존재할 수 있어 최적 해 선택 기준이 필요하다.'),
    ('smart_mcc_intelligent_motor_control_center_diagnostics', 'mcc_e001_esd_single_non_safety_bus', '비상정지(ESD)는 일반 통신 버스에 단독 의존해도 안전하다.', '비상정지(ESD)는 일반 통신 버스에 단독 의존해도 안전하지 않다.', '비상정지(ESD)와 안전 인터록(SIS/SIL)은 독립 하드와이어드 회로로 분리한다.'),
    ('smart_mcc_intelligent_motor_control_center_diagnostics', 'mcc_e002_bypass_loto_arc_flash', 'LOTO와 아크플래시 보호구 없이도 활선 점검이 안전하다.', 'LOTO와 아크플래시 보호구 없이도 활선 점검이 안전하지 않다.', '폐문 상태 인출(Racking), 아크 검출 계전기, LOTO 절차를 통해 전기 안전을 확보한다.'),
    ('gpib_scpi_instrumentation_communication', 'gpib_e001_scpi_only_gpib', 'SCPI 명령어는 GPIB에서만 동작한다.', 'SCPI 명령어는 GPIB에서만 동작하는 것이 아니라 USB/LAN에서도 사용된다.', 'SCPI는 응용 계층 표준으로 VISA를 통해 GPIB, USB, LAN에서 공통으로 사용할 수 있다.'),
    ('gpib_scpi_instrumentation_communication', 'gpib_e002_multiple_talkers', '여러 Talker가 동시에 데이터를 송신해도 충돌하지 않는다.', '여러 Talker가 동시에 데이터를 송신해도 충돌하지 않는다는 주장은 틀리다.', 'GPIB 버스에서는 동시에 Talker 1대만 활성 송신하며 Listener는 다수 연결 가능하다.'),
    ('induction_motor_dq_reference_frame_equivalent_circuit', 'imdq_e001_no_speed_emf', '회전좌표계에서 속도기전력 교차 결합항은 항상 0이다.', '회전좌표계에서 속도기전력 교차 결합항은 항상 0이 아니다.', '회전좌표계 전압방정식에는 −ω·λ_q, +ω·λ_d 속도기전력 교차 결합항이 포함된다.'),
    ('induction_motor_dq_reference_frame_equivalent_circuit', 'imdq_e002_loss_vanishes', 'd-q 좌표변환을 하면 실제 동손·철손이 0으로 사라진다.', 'd-q 좌표변환을 해도 실제 동손·철손이 사라지지 않는다.', 'd-q 변환은 3상 교류 방정식을 직교 2축으로 변환해 해석과 벡터제어를 단순화한다.'),
    ('photodiode_light_sensor_operation_modes', 'pd_e001_reverse_bias_lowers_dark_current', '역바이어스를 높이면 암전류가 광전지 모드보다 작아진다.', '역바이어스를 높이면 암전류가 줄어드는 것이 아니라 오히려 증가한다.', '광전도 모드는 역바이어스로 C_j를 낮춰 고속 응답에 유리하나 암전류가 증가한다.'),
    ('photodiode_light_sensor_operation_modes', 'pd_e002_sub_bandgap_equal', '밴드갭보다 낮은 에너지의 광자도 동일한 효율로 EHP를 생성한다.', '밴드갭보다 낮은 광자는 동일한 효율로 EHP를 생성하지 않는다.', '밴드갭 이상의 에너지를 갖는 광자가 입사할 때 공핍층에서 전자-정공 쌍이 생성된다.'),
    ('thermopile_noncontact_ir_temperature_sensor', 'tp_e001_ignore_emissivity', '광택 금속과 흑체는 방사율 보정 없이도 동일 IR 출력을 낸다.', '광택 금속과 흑체는 방사율 보정 없이 동일 IR 출력을 내지 않는다.', '대상 재질의 방사율(ε) 보정과 적절한 파장 필터 설정이 비접촉 IR 온도 측정 정확도를 좌우한다.'),
    ('thermopile_noncontact_ir_temperature_sensor', 'tp_e002_ignore_tsen', '써모파일 출력은 T_sen과 무관하게 대상 온도에만 선형 비례한다.', '써모파일 출력은 T_sen과 무관하게 대상 온도에만 선형 비례하지 않는다.', '써모파일은 절대온도 4제곱 차에 의존하므로 내장 기준온도(T_sen) 보상과 흑체 교정을 병행한다.'),
    ('measurement_repeatability_reproducibility', 'mrr_e001_swapped_def', '반복성은 서로 다른 작업자 간 변동이고 재현성은 동일 조건 내 산포이다.', '반복성은 작업자 간 변동이 아니라 동일 조건 내 장비 변동(EV)이다.', '반복성(EV)은 동일 조건 내 반복 측정 일치도이고 재현성(AV)은 작업자·조건 간 평균 일관성이다.'),
    ('measurement_repeatability_reproducibility', 'mrr_e002_precision_equals_accuracy', '반복성과 재현성만 좋으면 정확도가 자동으로 보장된다.', '반복성만 좋으면 정확도가 자동으로 보장되지 않는다.', '정밀도가 높아도 계통 편향(Bias)이 존재하면 정확도는 낮을 수 있다.'),
    ('mems_comb_drive_electrostatic_actuator', 'mems_e001_polarity_repulsion', '정전 구동기는 전압 극성만 반전하면 인력이 척력으로 바뀐다.', '정전 구동기는 전압 극성만 반전하면 인력이 척력으로 바뀌지 않는다.', '정전기력은 V²에 비례하므로 극성과 무관하게 에너지 증가 방향의 인력으로 작용한다.'),
    ('mems_comb_drive_electrostatic_actuator', 'mems_e002_no_pull_in', '평행판 구동기는 Pull-in 없이 초기 간극의 100% 끝까지 안정 제어된다.', '평행판 구동기는 Pull-in 없이 초기 간극의 100% 끝까지 안정 제어되지 않는다.', '평행판 구동기는 초기 간극의 약 1/3 지점에서 Pull-in 현상이 발생하므로 긴 스트로크에는 Comb-drive를 쓴다.'),
    ('sensor_linearization_transfer_function_approximation', 'lin_e001_high_order_extrapolation', '다항식 차수를 높이면 외삽 오차도 항상 0으로 수렴한다.', '다항식 차수를 높여도 외삽 오차가 항상 0으로 수렴하지 않는다.', '고차 다항식은 과적합과 교정 범위 밖 외삽 발산 위험을 함께 검토해야 한다.'),
    ('sensor_linearization_transfer_function_approximation', 'lin_e002_global_linear_always_exact', '최소자승 1차 선형근사만으로 모든 비선형 오차가 항상 0이 된다.', '1차 선형근사만으로 비선형 오차가 항상 0이 되지 않는다.', '광범위 비선형 센서는 구간별 선형화(PWL), LUT 보간, Steinhart-Hart 물리식 등을 적용한다.'),
    ('sensor_static_dynamic_performance_characteristics', 'ssdc_e001_res_equals_accuracy', '분해능이 높으면 편향이 있어도 정확도가 항상 높다.', '분해능이 높으면 정확도가 항상 높은 것은 아니다.', '분해능과 감도, 정확도는 서로 다른 지표이므로 교정 편향과 직선성을 별도로 확인해야 한다.'),
    ('sensor_static_dynamic_performance_characteristics', 'ssdc_e002_static_only_fast_control', '정특성 정확도만 높으면 시정수가 길어도 고속 제어에서 왜곡이 없다.', '정특성 정확도만 높으면 시정수가 길어도 고속 제어에서 왜곡이 없다고 볼 수 없다.', '고속 제어 루프에서는 정특성뿐 아니라 시정수, 불감시간, −3 dB 대역폭을 함께 검토한다.'),
]

REPAIRED_14_TOPIC_IDS = sorted({tid for tid, *_ in RULE_THREE_WAY_CASES})


def _load_rule_map(tid: str) -> tuple[dict, dict[str, dict]]:
    lc = json.loads((PACKS_DIR / tid / "logic_check.json").read_text(encoding="utf-8"))
    dc = lc["deterministic_checks"]
    return dc, {ch["id"]: ch for ch in (dc.get("fatal_checks") or [])}


def test_all_14_repaired_packs_enable_deterministic_fatal_checks() -> None:
    assert len(REPAIRED_14_TOPIC_IDS) == 14
    total_rules = 0
    for tid in REPAIRED_14_TOPIC_IDS:
        dc, by_id = _load_rule_map(tid)
        assert dc.get("enabled") is True, f"{tid}: deterministic_checks.enabled must be True"
        assert len(by_id) >= 2, f"{tid}: expected >=2 deterministic fatal rules"
        total_rules += len(by_id)
    assert total_rules == 28


def test_no_deterministic_fatal_regex_matches_own_pack_anchors_or_model_answer() -> None:
    hits: list[str] = []
    for tid in REPAIRED_14_TOPIC_IDS:
        _, by_id = _load_rule_map(tid)
        fa = json.loads((PACKS_DIR / tid / "fact_anchor.json").read_text(encoding="utf-8"))
        ma_text = (PACKS_DIR / tid / "model_answer.json").read_text(encoding="utf-8")
        for rid, ch in by_id.items():
            for pat in ch.get("wrong_patterns") or []:
                rx = re.compile(pat, re.IGNORECASE)
                for anchor in fa.get("anchors") or []:
                    stmt = str(anchor.get("statement") or "")
                    if rx.search(stmt):
                        aid = anchor.get("anchor_id") or anchor.get("id")
                        hits.append(f"{tid}:{rid} matched anchor {aid}")
                if rx.search(ma_text):
                    hits.append(f"{tid}:{rid} matched model_answer.json")
    assert not hits, "\n".join(hits)


@pytest.mark.parametrize("tid,rule_id,wrong_text,negation_text,correct_text", RULE_THREE_WAY_CASES)
def test_repaired_14_fatal_rule_three_way_precision(
    tid: str,
    rule_id: str,
    wrong_text: str,
    negation_text: str,
    correct_text: str,
) -> None:
    _, by_id = _load_rule_map(tid)
    assert rule_id in by_id
    patterns = by_id[rule_id]["wrong_patterns"]
    compiled = [re.compile(p, re.IGNORECASE) for p in patterns]
    assert any(rx.search(wrong_text) for rx in compiled), f"MISS wrong: {tid}:{rule_id}"
    assert not any(rx.search(negation_text) for rx in compiled), f"FP negation: {tid}:{rule_id}"
    assert not any(rx.search(correct_text) for rx in compiled), f"FP correct: {tid}:{rule_id}"


@pytest.mark.parametrize(
    "tid,rule_id,wrong_text,negation_text,correct_text",
    [
        (
            "energy_harvesting_transduction_methods_power_management",
            "eh_e001_teg_no_deltat",
            "열전 하베스터는 온도차 없이도 절대 온도만으로 연속 발전한다.",
            "열전 하베스터는 온도차 없이 절대 온도만으로 연속 발전할 수 없다.",
            "TEG는 열원과 히트싱크 사이의 충분한 온도차(ΔT)와 열저항 정합으로 직류 전압을 생성한다.",
        ),
        (
            "ram_memory_architecture_timing_reliability_design",
            "ram_e001_dram_no_refresh",
            "DRAM은 리프레시 없이도 데이터를 영구 유지한다.",
            "DRAM은 리프레시 없이 데이터를 영구 유지할 수 없다.",
            "DRAM은 커패시터 누설 보상용 리프레시(tREFI/tRFC)와 파괴적 읽기 후 재기록이 필수이다.",
        ),
        (
            "ram_memory_architecture_timing_reliability_design",
            "ram_e002_parity_corrects_bit",
            "단순 1비트 패리티 코드만으로 비트를 자동 교정한다.",
            "단순 1비트 패리티 코드만으로 비트를 자동 교정할 수 없다.",
            "패리티는 1비트 검출 전용이며 단일 비트 교정에는 SECDED ECC를 사용한다.",
        ),
        (
            "robot_manipulator_degrees_of_freedom_kinematics_workspace",
            "rob_e001_torque_inverse_jacobian",
            "정적 말단 힘과 관절 토크 관계는 τ = J⁻¹·F이다.",
            "τ = J⁻¹·F가 아니라 가상일 원리에 따라 τ = Jᵀ·F이다.",
            "야코비안 전치행렬을 사용하여 정적 관절 토크는 τ = Jᵀ·F로 계산한다.",
        ),
    ],
)
def test_evaluate_logic_checks_end_to_end_smoke(
    tid: str,
    rule_id: str,
    wrong_text: str,
    negation_text: str,
    correct_text: str,
) -> None:
    bad = evaluate_logic_checks(wrong_text, grade={"logic_check_topic_id": tid})
    bad_ids = {f.get("id") for f in (bad.get("findings") or [])}
    assert rule_id in bad_ids, f"Expected {rule_id} in {bad}"
    ceiling = (bad.get("score_policy") or {}).get("recommended_ceiling")
    assert ceiling is not None and ceiling <= 12.0

    neg = evaluate_logic_checks(negation_text, grade={"logic_check_topic_id": tid})
    assert rule_id not in {f.get("id") for f in (neg.get("findings") or [])}

    good = evaluate_logic_checks(correct_text, grade={"logic_check_topic_id": tid})
    assert rule_id not in {f.get("id") for f in (good.get("findings") or [])}
