"""Regression tests for 16 bounded deterministic fatal rules across 8 CORE_MUST_PREPARE Batch 2 packs."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from grading.evidence.logic_check_evaluator import (
    _find_wrong_pattern,
    evaluate_logic_checks,
)

ROOT = Path(__file__).resolve().parents[1]
PACKS_DIR = ROOT / "rubrics" / "topic_packs"

SKIP_MA_KEY_TOKENS = (
    "mistake",
    "trap",
    "wrong",
    "misconception",
    "fatal",
    "deduction",
    "pitfall",
    "error_example",
    "common_missing_points",
)

RULE_THREE_WAY_CASES = [
    (
        "control_valve_cavitation_flashing_choked_flow_damage_prevention",
        "cv_cav_e001_gauge_pressure_for_phase_change",
        "Gauge pressure를 그대로 P1, P2, Pv 계산에 사용한다.",
        "Gauge pressure를 그대로 P1, P2, Pv 계산에 사용하지 않는다.",
        "캐비테이션·플래싱 계산의 P1, P2, Pv, Pc는 절대압 기준으로 사용한다.",
    ),
    (
        "control_valve_cavitation_flashing_choked_flow_damage_prevention",
        "cv_cav_e002_vapor_pressure_temp_independent",
        "액체 증기압(Pv)은 온도와 무관하다.",
        "액체 증기압(Pv)은 온도와 무관하지 않다.",
        "액체 증기압(Pv)은 운전 온도에 따라 달라진다.",
    ),
    (
        "balanced_trim_unbalanced_trim_structure_sealing_applications",
        "cv_trim_e001_balanced_unbalanced_same_structure",
        "Balanced trim과 unbalanced trim은 압력 경로와 밀봉 구조가 동일하다.",
        "Balanced trim과 unbalanced trim은 압력 경로와 밀봉 구조가 동일하지 않다.",
        "Balanced trim은 밸런스 통로와 2차 시일을 갖추어 unbalanced trim과 구조가 다르다.",
    ),
    (
        "balanced_trim_unbalanced_trim_structure_sealing_applications",
        "cv_trim_e002_balanced_trim_zero_force_always",
        "Balanced trim은 모든 조건에서 불평형력이 정확히 0이다.",
        "Balanced trim은 모든 조건에서 불평형력이 정확히 0이 아니다.",
        "Balanced trim도 스템 면적 차이와 2차 시일 마찰로 잔여 불평형력이 남는다.",
    ),
    (
        "control_valve_fluid_forces_unbalance_friction_actuator_sizing_fail_safe",
        "cv_force_e001_unbalance_always_dp_times_port",
        "모든 밸브의 불평형력은 항상 (P1-P2)×포트면적이다.",
        "모든 밸브의 불평형력은 항상 (P1-P2)×포트면적이 아니다.",
        "불평형력은 트림 구조와 스템 면적 등에 따라 유효 면적이 달라진다.",
    ),
    (
        "control_valve_fluid_forces_unbalance_friction_actuator_sizing_fail_safe",
        "cv_force_e002_flow_up_always_fto",
        "아래에서 위로 흐르면 항상 FTO이고 반대 방향이면 항상 FTC이다.",
        "아래에서 위로 흐르면 항상 FTO인 것은 아니다.",
        "FTO와 FTC는 플러그 시트 기준 유체력의 방향과 fail-safe 구성을 함께 구분한다.",
    ),
    (
        "control_valve_gas_sizing_choked_flow_critical_pressure_ratio",
        "cv_gas_e001_pressure_ratio_uses_p2_denom",
        "압력강하비 x는 ΔP/P2이다.",
        "압력강하비 x는 ΔP/P2가 아니다.",
        "가스 사이징의 압력강하비 x는 입구 절대압 기준 ΔP/P1이다.",
    ),
    (
        "control_valve_gas_sizing_choked_flow_critical_pressure_ratio",
        "cv_gas_e002_std_actual_mass_identical",
        "Standard volume, actual volume와 mass flow는 조건과 단위에 관계없이 같은 값이다.",
        "Standard volume, actual volume와 mass flow는 조건과 단위에 관계없이 같은 값이 아니다.",
        "압축성 유체는 압력·온도·밀도 기준에 따라 각 유량을 환산해야 한다.",
    ),
    (
        "control_valve_noise_aerodynamic_hydrodynamic_low_noise_trim",
        "cv_noise_e001_power_equals_pressure_level",
        "Sound power level과 sound pressure level은 같은 물리량이며 항상 같은 숫자이다.",
        "Sound power level과 sound pressure level은 같은 물리량이 아니다.",
        "음향 파워 레벨(Lw)은 음원 에너지이고 음압 레벨(Lp)은 위치·환경 의존 물리량이다.",
    ),
    (
        "control_valve_noise_aerodynamic_hydrodynamic_low_noise_trim",
        "cv_noise_e002_db_arithmetic_sum",
        "독립 소음원의 dB 레벨을 산술합한다.",
        "독립 소음원의 dB 레벨을 산술합하지 않는다.",
        "독립 소음원은 10·log10[Σ10^(Li/10)] 에너지 합으로 계산한다.",
    ),
    (
        "control_valve_severe_service_high_low_flow_temperature_cryogenic_particles",
        "cv_sev_e001_single_threshold_defines_severe",
        "Severe service를 단일 임계값만으로 판정한다.",
        "Severe service를 단일 임계값만으로 판정하지 않는다.",
        "가혹 운전은 압력·온도·상변화·침식·부식 등 복합 조건으로 평가한다.",
    ),
    (
        "control_valve_severe_service_high_low_flow_temperature_cryogenic_particles",
        "cv_sev_e002_velocity_irrelevant_to_damage",
        "고유량 서비스에서 국소 유속과 하류 형상은 손상과 무관하다.",
        "고유량 서비스에서 국소 유속과 하류 형상은 손상과 무관하지 않다.",
        "고유량 서비스에서는 국소 유속과 하류 형상 변화를 함께 검토한다.",
    ),
    (
        "final_control_element_sil_sis_esd_valve_partial_stroke_test",
        "fce_sil_e001_esd_valve_alone_equals_sif",
        "ESD valve 패키지만 설치하면 센서와 로직 솔버 없이도 완전한 SIF가 된다.",
        "ESD valve 패키지만 설치하면 센서와 로직 솔버 없이도 완전한 SIF가 되지 않는다.",
        "SIF는 센서, 로직 솔버, 최종제어요소 전체 루프로 구성된다.",
    ),
    (
        "final_control_element_sil_sis_esd_valve_partial_stroke_test",
        "fce_sil_e002_fail_close_always_safe_state",
        "모든 공정에서 fail-close가 항상 safe state이다.",
        "모든 공정에서 fail-close가 항상 safe state가 아니다.",
        "안전상태는 공정별 HAZOP/SRS 위험성 평가 결과에 따라 FC/FO로 결정한다.",
    ),
    (
        "dp_transmitter_manifold_bleed_pressure_test_pulsation_isolation",
        "dp_man_e001_bleed_with_process_open",
        "H/L process block가 열린 상태에서 bleed를 열면 안전하게 zero energy가 된다.",
        "H/L process block가 열린 상태에서 bleed를 열면 안전하게 zero energy가 되지 않는다.",
        "H/L 차단밸브를 먼저 닫아 격리한 뒤 equalize 및 bleed로 잔류압을 해소한다.",
    ),
    (
        "dp_transmitter_manifold_bleed_pressure_test_pulsation_isolation",
        "dp_man_e002_equalizer_open_in_normal_op",
        "정상 DP 측정 중 equalizing valve를 열어 둔다.",
        "정상 DP 측정 중 equalizing valve를 열어 두지 않는다.",
        "정상 차압 측정 시에는 equalizing valve를 반드시 닫아 둔다.",
    ),
]

BATCH_8_TOPIC_IDS = sorted({tid for tid, *_ in RULE_THREE_WAY_CASES})


def _load_pack(tid: str) -> tuple[dict, dict, dict[str, dict]]:
    p = PACKS_DIR / tid
    ti = json.loads((p / "topic_importance.json").read_text(encoding="utf-8"))
    lc = json.loads((p / "logic_check.json").read_text(encoding="utf-8"))
    dc = lc["deterministic_checks"]
    by_id = {ch["id"]: ch for ch in (dc.get("fatal_checks") or [])}
    return ti, dc, by_id


def _extract_ma_strings(obj: object) -> list[str]:
    if isinstance(obj, str):
        return [obj]
    if isinstance(obj, list):
        out: list[str] = []
        for item in obj:
            out.extend(_extract_ma_strings(item))
        return out
    if isinstance(obj, dict):
        out = []
        for k, v in obj.items():
            kl = str(k).lower()
            if any(tok in kl for tok in SKIP_MA_KEY_TOKENS):
                continue
            out.extend(_extract_ma_strings(v))
        return out
    return []


def test_all_8_batch2_packs_enable_bounded_deterministic_fatal_checks() -> None:
    assert len(BATCH_8_TOPIC_IDS) == 8
    total_rules = 0
    for tid in BATCH_8_TOPIC_IDS:
        ti, dc, by_id = _load_pack(tid)
        assert dc.get("enabled") is True, tid
        assert dc.get("topic_aliases"), f"{tid}: topic_aliases must be non-empty"
        assert dc.get("difficulty_profile") == ti.get("difficulty"), tid
        assert dc.get("question_type") == ti.get("question_type"), tid
        assert len(by_id) >= 2, tid
        for rid, ch in by_id.items():
            for pat in ch.get("wrong_patterns") or []:
                assert ".*" not in pat, f"{tid}:{rid} contains greedy .*"
                re.compile(pat, re.IGNORECASE)
        total_rules += len(by_id)
    assert total_rules == 16


def test_no_batch2_fatal_rule_matches_own_pack_correct_statements() -> None:
    hits: list[str] = []
    for tid in BATCH_8_TOPIC_IDS:
        _, _, by_id = _load_pack(tid)
        fa = json.loads((PACKS_DIR / tid / "fact_anchor.json").read_text(encoding="utf-8"))
        ma = json.loads((PACKS_DIR / tid / "model_answer.json").read_text(encoding="utf-8"))
        anchor_stmts = [str(a.get("statement") or "") for a in (fa.get("anchors") or [])]
        ma_strings = _extract_ma_strings(ma)
        for rid, ch in by_id.items():
            for pat in ch.get("wrong_patterns") or []:
                for stmt in anchor_stmts:
                    if _find_wrong_pattern(stmt, pat)[0]:
                        hits.append(f"{tid}:{rid} matched fact_anchor: {stmt[:80]}")
                for text in ma_strings:
                    if _find_wrong_pattern(text, pat)[0]:
                        hits.append(f"{tid}:{rid} matched model_answer: {text[:80]}")
    assert not hits, "\n".join(hits)


@pytest.mark.parametrize(
    "tid,rule_id,wrong_text,negation_text,correct_text",
    RULE_THREE_WAY_CASES,
)
def test_batch2_fatal_rule_three_way_precision(
    tid: str,
    rule_id: str,
    wrong_text: str,
    negation_text: str,
    correct_text: str,
) -> None:
    _, _, by_id = _load_pack(tid)
    assert rule_id in by_id
    patterns = by_id[rule_id]["wrong_patterns"]
    assert any(_find_wrong_pattern(wrong_text, p)[0] for p in patterns), f"MISS wrong: {tid}:{rule_id}"
    assert not any(_find_wrong_pattern(negation_text, p)[0] for p in patterns), f"FP negation: {tid}:{rule_id}"
    assert not any(_find_wrong_pattern(correct_text, p)[0] for p in patterns), f"FP correct: {tid}:{rule_id}"


@pytest.mark.parametrize(
    "tid,rule_id,wrong_text",
    [
        (
            "control_valve_cavitation_flashing_choked_flow_damage_prevention",
            "cv_cav_e001_gauge_pressure_for_phase_change",
            "Gauge pressure를 그대로 P1, P2, Pv 계산에 사용한다.",
        ),
        (
            "control_valve_noise_aerodynamic_hydrodynamic_low_noise_trim",
            "cv_noise_e002_db_arithmetic_sum",
            "독립 소음원의 dB 레벨을 산술합한다.",
        ),
        (
            "dp_transmitter_manifold_bleed_pressure_test_pulsation_isolation",
            "dp_man_e002_equalizer_open_in_normal_op",
            "정상 DP 측정 중 equalizing valve를 열어 둔다.",
        ),
    ],
)
def test_batch2_evaluate_logic_checks_e2e_smoke(
    tid: str,
    rule_id: str,
    wrong_text: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        "grading.evidence.logic_check_evaluator._evaluate_topic_fatal_checks_with_llm",
        lambda *_args, **_kwargs: [],
    )
    result = evaluate_logic_checks(wrong_text, grade={"logic_check_topic_id": tid})
    assert result.get("fatal_error_detected") is True
    assert result.get("mode") == "fatal"
    findings = result.get("findings") or []
    assert any(f.get("id") == rule_id and f.get("severity") == "fatal" for f in findings)
