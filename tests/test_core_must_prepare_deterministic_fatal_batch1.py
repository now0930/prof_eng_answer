"""Regression tests for 20 bounded deterministic fatal rules across 10 CORE_MUST_PREPARE packs."""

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
        "bode_frequency_response_stability_margin_bandwidth",
        "bode_e001_margins_from_closed_loop",
        "위상여유와 이득여유는 폐루프 전달함수 T(s)의 Bode 선도에서 직접 구한다.",
        "위상여유와 이득여유는 폐루프 전달함수 T(s)의 Bode 선도에서 직접 구하지 않는다.",
        "고전적 위상여유와 이득여유는 개루프 전달함수 L(s)의 Bode 선도에서 구한다.",
    ),
    (
        "bode_frequency_response_stability_margin_bandwidth",
        "bode_e002_crossover_freqs_identical",
        "이득교차주파수와 위상교차주파수는 항상 같은 주파수이다.",
        "이득교차주파수와 위상교차주파수는 항상 같지 않다.",
        "이득교차주파수와 위상교차주파수는 서로 다른 조건으로 정의된다.",
    ),
    (
        "nyquist_stability_criterion_gain_phase_margin",
        "nyquist_e001_gm_at_gain_crossover",
        "이득여유(Gain margin)는 |L(jω)|=1인 이득교차주파수에서 계산한다.",
        "이득여유(Gain margin)는 |L(jω)|=1인 이득교차주파수에서 계산하지 않는다.",
        "이득여유(GM)는 위상교차주파수(ω_pc)에서 1/|L(jω_pc)|로 계산한다.",
    ),
    (
        "nyquist_stability_criterion_gain_phase_margin",
        "nyquist_e002_pm_at_phase_crossover",
        "위상여유(Phase margin)는 ∠L(jω)=-180°인 위상교차주파수에서 계산한다.",
        "위상여유(Phase margin)는 ∠L(jω)=-180°인 위상교차주파수에서 계산하지 않는다.",
        "위상여유(PM)는 이득교차주파수(ω_gc)에서 180°+∠L(jω_gc)로 계산한다.",
    ),
    (
        "routh_hurwitz_stability_criterion_gain_range",
        "routh_e001_sign_changes_are_lhp",
        "Routh 표 첫 열의 부호 변화 횟수는 좌반평면 극점 수와 같다.",
        "Routh 표 첫 열의 부호 변화 횟수는 좌반평면 극점 수가 아니다.",
        "Routh 표 첫 열의 부호 변화 횟수는 우반평면(RHP) 근의 개수이다.",
    ),
    (
        "routh_hurwitz_stability_criterion_gain_range",
        "routh_e002_routh_entries_are_pole_locations",
        "Routh 배열의 원소는 실제 폐루프 극점 좌표를 나타낸다.",
        "Routh 배열의 원소는 실제 폐루프 극점 좌표가 아니다.",
        "Routh 배열은 특성근을 직접 구하지 않고 우반평면 근의 개수만 판별한다.",
    ),
    (
        "lead_lag_compensator_phase_margin_steady_state_error",
        "lead_lag_e001_lead_pole_closer_than_zero",
        "진상보상기의 극점은 영점보다 원점에 더 가깝다.",
        "진상보상기의 극점은 영점보다 원점에 더 가깝지 않다.",
        "진상보상기는 영점 -1/T가 극점 -1/(αT)보다 원점에 더 가깝다.",
    ),
    (
        "lead_lag_compensator_phase_margin_steady_state_error",
        "lead_lag_e002_lead_only_changes_phase",
        "진상보상기는 크기에는 전혀 영향 없이 위상만 증가시킨다.",
        "진상보상기는 크기에는 전혀 영향 없이 위상만 증가시키지 않는다.",
        "진상보상기는 양의 위상과 함께 고주파 크기도 증가시킨다.",
    ),
    (
        "control_valve_sizing_cv_kv_reynolds_liquid_selection",
        "cv_sizing_e001_cv_equals_opening_or_size",
        "Cv는 밸브 개도율 또는 배관 구경과 동일하다.",
        "Cv는 밸브 개도율 또는 배관 구경과 동일하지 않다.",
        "Cv는 기준 조건에서 통과 유량(US gpm)으로 정의되는 유량계수이다.",
    ),
    (
        "control_valve_sizing_cv_kv_reynolds_liquid_selection",
        "cv_sizing_e002_cv_kv_numerically_equal",
        "같은 밸브의 Cv와 Kv 숫자는 단위변환 없이 항상 동일하다.",
        "같은 밸브의 Cv와 Kv 숫자는 단위변환 없이 항상 동일하지 않다.",
        "Cv와 Kv는 단위계가 다르며 Cv ≈ 1.156·Kv 관계로 환산한다.",
    ),
    (
        "control_valve_deadband_stiction_response_time_positioner_dynamic_performance",
        "cv_dyn_e001_deadband_equals_deadtime",
        "Deadband와 dead time은 같은 개념이다.",
        "Deadband와 dead time은 같은 개념이 아니다.",
        "Deadband는 입력 폭 영역 특성이고 dead time은 시간 지연이다.",
    ),
    (
        "control_valve_deadband_stiction_response_time_positioner_dynamic_performance",
        "cv_dyn_e002_hysteresis_equals_deadband",
        "Hysteresis와 deadband는 완전히 같은 개념이다.",
        "Hysteresis와 deadband는 완전히 같은 개념이 아니다.",
        "Hysteresis는 상승·하강 경로의 출력 차이이며 deadband와 구분된다.",
    ),
    (
        "control_valve_types_globe_rotary_body_actuator_selection",
        "cv_type_e001_rotary_onoff_only",
        "Rotary valve는 on-off 용도로만 사용할 수 있다.",
        "Rotary valve는 on-off 용도로만 사용할 수 있는 것이 아니다.",
        "V-port ball 등 로터리 제어밸브는 연속 조절(throttling) 제어에도 사용된다.",
    ),
    (
        "control_valve_types_globe_rotary_body_actuator_selection",
        "cv_type_e002_double_port_tighter_shutoff",
        "Double-port 구조는 single-port보다 항상 더 우수한 tight shutoff를 제공한다.",
        "Double-port 구조는 single-port보다 항상 더 우수한 tight shutoff를 제공하지 않는다.",
        "Double-port는 두 시트 동시 밀착이 어려워 일반적으로 single-port보다 누설에 불리하다.",
    ),
    (
        "hazop_lopa_ipl_risk_reduction_sil_target_allocation",
        "hazop_lopa_e001_hazop_severity_assigns_sil",
        "HAZOP 위험등급이나 consequence severity만으로 목표 SIL을 자동 결정한다.",
        "HAZOP 위험등급이나 consequence severity만으로 목표 SIL을 자동 결정하지 않는다.",
        "목표 SIL은 초기사건 빈도, 허용 위험도, 독립 IPL credit을 포함한 LOPA로 결정한다.",
    ),
    (
        "hazop_lopa_ipl_risk_reduction_sil_target_allocation",
        "hazop_lopa_e002_dependent_ipl_multiplied",
        "동일 전원에 의존하는 보호기능의 PFD를 독립 IPL처럼 모두 곱한다.",
        "동일 전원에 의존하는 보호기능의 PFD를 독립 IPL처럼 모두 곱하지 않는다.",
        "종속 보호계층은 독립 IPL이 아니므로 PFD를 그대로 곱할 수 없다.",
    ),
    (
        "hipps_overpressure_protection_relief_system_2oo3_1oo2_architecture",
        "hipps_e001_hipps_equals_relief_valve",
        "HIPPS는 Relief Valve와 동일한 장치이다.",
        "HIPPS는 Relief Valve와 동일한 장치가 아니다.",
        "HIPPS는 유입 차단 예방 계장기능이고 Relief Valve는 유체 배출 완화장치이다.",
    ),
    (
        "hipps_overpressure_protection_relief_system_2oo3_1oo2_architecture",
        "hipps_e002_2oo3_auto_guarantees_sil",
        "Sensor를 2oo3로 구성하면 공통원인과 시험조건에 관계없이 높은 SIL이 자동 보장된다.",
        "Sensor를 2oo3로 구성해도 공통원인과 시험조건에 관계없이 높은 SIL이 자동 보장되지 않는다.",
        "달성 SIL은 CCF, 진단커버리지, Proof Test, 최종요소를 포함한 전체 SIF로 검증한다.",
    ),
    (
        "fluid_power_hydraulic_pneumatic_systems_circuit_principles_selection",
        "fluid_power_e001_hydraulic_uses_gas",
        "유압 시스템의 작동유체는 압축 공기 등 기체를 사용한다.",
        "유압 시스템의 작동유체는 압축 공기 등 기체를 사용하지 않는다.",
        "일반 유압 시스템은 액체 작동유를 사용하고 공압 시스템은 압축 공기 등 기체를 사용한다.",
    ),
    (
        "fluid_power_hydraulic_pneumatic_systems_circuit_principles_selection",
        "fluid_power_e002_pneumatic_uses_liquid",
        "공압 시스템의 작동유체는 액체 작동유를 사용한다.",
        "공압 시스템의 작동유체는 액체 작동유를 사용하지 않는다.",
        "공압 시스템은 공기 등 기체 작동유체를 사용하며 액체 작동유는 유압 시스템에 사용한다.",
    ),
]

BATCH_10_TOPIC_IDS = sorted({tid for tid, *_ in RULE_THREE_WAY_CASES})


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


def test_all_10_core_packs_enable_bounded_deterministic_fatal_checks() -> None:
    assert len(BATCH_10_TOPIC_IDS) == 10
    total_rules = 0
    for tid in BATCH_10_TOPIC_IDS:
        ti, dc, by_id = _load_pack(tid)
        assert dc.get("enabled") is True, f"{tid}: enabled must be True"
        assert dc.get("topic_name"), f"{tid}: topic_name must be populated"
        assert dc.get("difficulty_profile") == ti.get("difficulty"), f"{tid}: difficulty mismatch"
        assert dc.get("question_type") == ti.get("question_type"), f"{tid}: question_type mismatch"
        assert len(by_id) >= 2, f"{tid}: expected >=2 deterministic fatal checks"
        for rid, ch in by_id.items():
            for pat in ch.get("wrong_patterns") or []:
                assert ".*" not in pat, f"{tid}:{rid} contains greedy .*"
                re.compile(pat, re.IGNORECASE)
        total_rules += len(by_id)
    assert total_rules == 20


def test_no_batch10_fatal_rule_matches_own_pack_correct_statements() -> None:
    hits: list[str] = []
    for tid in BATCH_10_TOPIC_IDS:
        _, _, by_id = _load_pack(tid)
        fa = json.loads((PACKS_DIR / tid / "fact_anchor.json").read_text(encoding="utf-8"))
        ma = json.loads((PACKS_DIR / tid / "model_answer.json").read_text(encoding="utf-8"))
        anchor_stmts = [str(a.get("statement") or "") for a in (fa.get("anchors") or [])]
        ma_strings = _extract_ma_strings(ma)
        for rid, ch in by_id.items():
            for pat in ch.get("wrong_patterns") or []:
                for stmt in anchor_stmts:
                    if _find_wrong_pattern(stmt, pat)[0]:
                        hits.append(f"{tid}:{rid} matched fact_anchor statement: {stmt[:80]}")
                for text in ma_strings:
                    if _find_wrong_pattern(text, pat)[0]:
                        hits.append(f"{tid}:{rid} matched model_answer text: {text[:80]}")
    assert not hits, "\n".join(hits)


@pytest.mark.parametrize(
    "tid,rule_id,wrong_text,negation_text,correct_text",
    RULE_THREE_WAY_CASES,
)
def test_batch10_fatal_rule_three_way_precision(
    tid: str,
    rule_id: str,
    wrong_text: str,
    negation_text: str,
    correct_text: str,
) -> None:
    _, _, by_id = _load_pack(tid)
    assert rule_id in by_id
    patterns = by_id[rule_id]["wrong_patterns"]
    assert any(_find_wrong_pattern(wrong_text, p)[0] for p in patterns), (
        f"MISS wrong: {tid}:{rule_id}"
    )
    assert not any(_find_wrong_pattern(negation_text, p)[0] for p in patterns), (
        f"FP negation: {tid}:{rule_id}"
    )
    assert not any(_find_wrong_pattern(correct_text, p)[0] for p in patterns), (
        f"FP correct: {tid}:{rule_id}"
    )


@pytest.mark.parametrize(
    "tid,rule_id,wrong_text",
    [
        (
            "bode_frequency_response_stability_margin_bandwidth",
            "bode_e001_margins_from_closed_loop",
            "위상여유와 이득여유는 폐루프 전달함수 T(s)의 Bode 선도에서 직접 구한다.",
        ),
        (
            "control_valve_sizing_cv_kv_reynolds_liquid_selection",
            "cv_sizing_e001_cv_equals_opening_or_size",
            "Cv는 밸브 개도율 또는 배관 구경과 동일하다.",
        ),
        (
            "hipps_overpressure_protection_relief_system_2oo3_1oo2_architecture",
            "hipps_e001_hipps_equals_relief_valve",
            "HIPPS는 Relief Valve와 동일한 장치이다.",
        ),
    ],
)
def test_batch10_evaluate_logic_checks_e2e_smoke(
    tid: str,
    rule_id: str,
    wrong_text: str,
) -> None:
    result = evaluate_logic_checks(
        wrong_text,
        grade={"logic_check_topic_id": tid},
    )
    findings = result.get("findings") or []
    assert any(
        f.get("id") == rule_id and f.get("severity") == "fatal"
        for f in findings
    ), f"Expected fatal finding {tid}:{rule_id}, got: {findings}"
    assert result.get("fatal_error_detected") is True, (
        f"Expected fatal_error_detected=True for {tid}:{rule_id}, got: {result}"
    )
    assert result.get("mode") == "fatal", (
        f"Expected mode='fatal' for {tid}:{rule_id}, got: {result.get('mode')}"
    )
    score_policy = result.get("score_policy") or {}
    if score_policy.get("score_effect") != "diagnostic_only":
        ceiling = score_policy.get("recommended_ceiling")
        assert isinstance(ceiling, (int, float)) and ceiling <= 10.0, (
            f"Expected score_policy.recommended_ceiling <= 10.0 for {tid}:{rule_id}, got: {ceiling}"
        )
    else:
        assert score_policy.get("recommended_ceiling") is None
