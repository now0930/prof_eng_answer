"""Automated contradiction guards across all managed Topic Packs."""

from __future__ import annotations

import json
from pathlib import Path
import re

import pytest

from grading.routing.deterministic_topic_router import route_question_topics

ROOT = Path(__file__).resolve().parents[1]
PACKS_DIR = ROOT / "rubrics" / "topic_packs"

WIRELESS_ALLOWED_SUBSTRINGS = ("wireless", "wired", "network", "iiot", "fieldbus")
WIRELESS_POLLUTION_MARKERS = (
    "WirelessHART",
    "ISA100.11a",
    "IEC 62591",
    "산업용 무선 계측은 배선 곤란 구역",
)

REPAIRED_14_DOMAIN_QUESTIONS = [
    (
        "camera_lidar_radar_perception_sensor_fusion_autonomous",
        "자율주행 인지 시스템에서 카메라, 라이다, 레이더의 특성 비교와 시공간 정합 및 센서 융합 구조를 설명하시오.",
    ),
    (
        "energy_harvesting_transduction_methods_power_management",
        "압전, 열전, 광전 에너지 하베스팅 변환 방식과 전력 관리(PMIC, MPPT)를 비교 설명하시오.",
    ),
    (
        "psd_position_sensitive_detector_principle_applications",
        "PSD 위치감응검출기의 측면 광전효과 원리와 응용을 설명하시오.",
    ),
    (
        "ram_memory_architecture_timing_reliability_design",
        "RAM 메모리 구조(SRAM/DRAM), 타이밍 파라미터 및 ECC 신뢰성 설계를 설명하시오.",
    ),
    (
        "robot_manipulator_degrees_of_freedom_kinematics_workspace",
        "로봇 매니퓰레이터 자유도와 D-H 기구학, 야코비안, 작업공간을 설명하시오.",
    ),
    (
        "smart_mcc_intelligent_motor_control_center_diagnostics",
        "스마트 MCC 지능형 전동기 제어반의 구성과 예방진단 기능을 설명하시오.",
    ),
    (
        "gpib_scpi_instrumentation_communication",
        "GPIB(IEEE-488)와 SCPI 계측 장비 통신의 구조와 계층 차이를 설명하시오.",
    ),
    (
        "induction_motor_dq_reference_frame_equivalent_circuit",
        "유도전동기의 d-q 좌표변환과 회전좌표계 등가회로에 대하여 설명하시오.",
    ),
    (
        "photodiode_light_sensor_operation_modes",
        "포토다이오드 광센서의 광전지 모드와 광전도 동작 모드를 설명하시오.",
    ),
    (
        "thermopile_noncontact_ir_temperature_sensor",
        "써모파일 비접촉 적외선 온도센서의 원리와 방사율 오차 요인을 설명하시오.",
    ),
    (
        "measurement_repeatability_reproducibility",
        "계측 반복성과 재현성의 차이 및 Gage R&R 평가 방법에 대하여 설명하시오.",
    ),
    (
        "mems_comb_drive_electrostatic_actuator",
        "MEMS 빗살 구동 정전 구동기의 원리와 Pull-in, Stiction을 설명하시오.",
    ),
    (
        "sensor_linearization_transfer_function_approximation",
        "센서 선형화와 전달함수 근사 방법(최소자승, LUT, 스플라인)을 설명하시오.",
    ),
    (
        "sensor_static_dynamic_performance_characteristics",
        "센서 정적 및 동적 성능 특성과 선정 기준에 대하여 설명하시오.",
    ),
]


def _all_pack_ids() -> list[str]:
    return sorted(
        p.name for p in PACKS_DIR.iterdir()
        if p.is_dir() and (p / "fact_anchor.json").is_file()
    )


def _load_json(tid: str, name: str) -> dict:
    return json.loads((PACKS_DIR / tid / name).read_text(encoding="utf-8"))


def test_no_wirelesshart_copy_paste_contamination_in_non_wireless_packs() -> None:
    contaminated: list[str] = []
    for tid in _all_pack_ids():
        if any(token in tid for token in WIRELESS_ALLOWED_SUBSTRINGS):
            continue
        for fname in ("fact_anchor.json", "model_answer.json", "logic_check.json", "topic_importance.json"):
            text = (PACKS_DIR / tid / fname).read_text(encoding="utf-8")
            for marker in WIRELESS_POLLUTION_MARKERS:
                if marker in text:
                    contaminated.append(f"{tid}/{fname}: contains {marker!r}")
    assert not contaminated, "\n".join(contaminated)


def test_no_intra_pack_duplicate_anchor_statements() -> None:
    duplicates: list[str] = []
    for tid in _all_pack_ids():
        fa = _load_json(tid, "fact_anchor.json")
        stmts = [
            (a.get("statement") or "").strip()
            for a in (fa.get("anchors") or [])
            if (a.get("statement") or "").strip()
        ]
        if len(stmts) != len(set(stmts)):
            duplicates.append(f"{tid}: {len(stmts)} statements, only {len(set(stmts))} unique")
    assert not duplicates, "\n".join(duplicates)


def test_question_type_consistent_across_pack_files() -> None:
    mismatches: list[str] = []
    for tid in _all_pack_ids():
        ma = _load_json(tid, "model_answer.json")
        ti = _load_json(tid, "topic_importance.json")
        lc = _load_json(tid, "logic_check.json")
        dc = lc.get("deterministic_checks") or {}
        values = {
            "model_answer": ma.get("question_type"),
            "topic_importance": ti.get("question_type"),
            "logic_check.dc": dc.get("question_type") if isinstance(dc, dict) else None,
        }
        present = {v for v in values.values() if v}
        if len(present) > 1:
            mismatches.append(f"{tid}: {values}")
    assert not mismatches, "\n".join(mismatches)


# Stage-2 byte-pinned in scripts/stage_ontology_refinement.py (verified_source_history).
# Do not modify these files until an authorized #54 source transition updates the ledger.
LEGACY_STAGE2_PINNED_DIFFICULTY_TOPICS = {
    "plc_dcs_scada_remote_io_architecture_redundancy_availability_reliability",
}


def test_difficulty_consistent_between_topic_importance_and_logic_check() -> None:
    mismatches: list[str] = []
    for tid in _all_pack_ids():
        if tid in LEGACY_STAGE2_PINNED_DIFFICULTY_TOPICS:
            continue
        ti = _load_json(tid, "topic_importance.json")
        lc = _load_json(tid, "logic_check.json")
        dc = lc.get("deterministic_checks") or {}
        ti_diff = ti.get("difficulty")
        dc_diff = dc.get("difficulty_profile") if isinstance(dc, dict) else None
        if ti_diff and dc_diff and ti_diff != dc_diff:
            mismatches.append(f"{tid}: ti.difficulty={ti_diff} != dc.difficulty_profile={dc_diff}")
    assert not mismatches, "\n".join(mismatches)


# Stage-2 byte-pinned in scripts/stage_ontology_refinement.py (verified_source_history).
# Do not modify pid_controller_tuning_sequence_gain_effects/logic_check.json until
# an authorized #54 source transition updates the ledger.
LEGACY_STAGE2_PINNED_FATAL_RULES = {
    ("pid_controller_tuning_sequence_gain_effects", "integral_increases_damping"),
    ("pid_controller_tuning_sequence_gain_effects", "derivative_removes_steady_state_error"),
}


def test_fatal_check_regexes_do_not_match_own_pack_fact_anchor_statements() -> None:
    hits: list[str] = []
    for tid in _all_pack_ids():
        fa = _load_json(tid, "fact_anchor.json")
        lc = _load_json(tid, "logic_check.json")
        dc = lc.get("deterministic_checks") or {}
        if not isinstance(dc, dict):
            continue
        statements = [
            (a.get("anchor_id") or a.get("id"), str(a.get("statement") or ""))
            for a in (fa.get("anchors") or [])
        ]
        for ch in (dc.get("fatal_checks") or []):
            if not isinstance(ch, dict):
                continue
            cid = ch.get("id") or ch.get("check_id") or "?"
            if (tid, cid) in LEGACY_STAGE2_PINNED_FATAL_RULES:
                continue
            raw_pats: list[str] = []
            for key in ("patterns", "wrong_patterns", "regex", "pattern"):
                val = ch.get(key)
                if isinstance(val, str) and val.strip():
                    raw_pats.append(val)
                elif isinstance(val, list):
                    raw_pats.extend(s for s in val if isinstance(s, str) and s.strip())
            for pat in raw_pats:
                rx = re.compile(pat, re.IGNORECASE)
                for aid, stmt in statements:
                    if rx.search(stmt):
                        hits.append(f"{tid}:{cid} {pat!r} matched own {aid}: {stmt[:80]!r}")
    assert not hits, "\n".join(hits)


@pytest.mark.parametrize("expected_topic_id,question", REPAIRED_14_DOMAIN_QUESTIONS)
def test_repaired_14_packs_route_domain_questions_without_wirelesshart_pollution(
    expected_topic_id: str,
    question: str,
) -> None:
    routed = route_question_topics(question)
    assert routed["status"] == "ROUTED", f"{expected_topic_id}: got {routed}"
    assert routed["primary_topic_id"] == expected_topic_id, (
        f"{expected_topic_id}: routed to {routed['primary_topic_id']} ({routed})"
    )
    fa = _load_json(expected_topic_id, "fact_anchor.json")
    assert all(
        "WirelessHART" not in (a.get("statement") or "")
        for a in fa["anchors"]
    )


def test_fieldbus_fatal_rule_catches_conflation_without_false_positive_on_negations() -> None:
    fb_lc = _load_json("fieldbus_serial_reliability_diagnostics", "logic_check.json")
    fb_ch = next(
        c for c in fb_lc["deterministic_checks"]["fatal_checks"]
        if c["id"] == "fb_fatal_can_rs485_conflation"
    )
    fb_rx = [re.compile(p, re.IGNORECASE) for p in fb_ch["patterns"]]
    assert any(rx.search("CAN은 RS-485 기반의 하위 프로토콜이다.") for rx in fb_rx)
    assert not any(rx.search("CAN은 RS-485 기반이 아니다.") for rx in fb_rx)
    assert not any(rx.search("CAN은 RS-485 기반 규격이 아닌 독립 규격이다.") for rx in fb_rx)


@pytest.mark.xfail(
    strict=True,
    reason="Stage-2 byte-pinned in scripts/stage_ontology_refinement.py; pending #54 authorized source transition",
)
def test_pid_fatal_rules_avoid_greedy_false_positives_on_correct_statements() -> None:
    pid_lc = _load_json("pid_controller_tuning_sequence_gain_effects", "logic_check.json")
    by_id = {c["id"]: c for c in pid_lc["deterministic_checks"]["fatal_checks"]}
    i_rx = [re.compile(p, re.IGNORECASE) for p in by_id["integral_increases_damping"]["wrong_patterns"]]
    d_rx = [re.compile(p, re.IGNORECASE) for p in by_id["derivative_removes_steady_state_error"]["wrong_patterns"]]

    assert any(rx.search("I 동작은 진동을 억제하고 overshoot를 줄인다.") for rx in i_rx)
    assert any(rx.search("I 게인을 키우면 damping ratio가 증가한다.") for rx in i_rx)
    assert not any(
        rx.search("P로 기본 응답성을 확보하고, I로 정상상태 오차를 제거한 뒤, D는 감쇠와 overshoot 저감 목적으로 추가한다.")
        for rx in i_rx
    )

    assert any(rx.search("D 제어는 offset을 제거한다.") for rx in d_rx)
    assert any(rx.search("D 동작으로 정상상태 오차를 제거한다.") for rx in d_rx)
    assert not any(
        rx.search("PD 제어기는 존재하며, 정상상태 오차 제거보다 빠른 응답과 감쇠가 중요한 위치 제어에 사용한다.")
        for rx in d_rx
    )
    assert not any(
        rx.search("P로 기본 응답성을 확보하고, I로 정상상태 오차를 제거한 뒤, D는 감쇠와 overshoot 저감 목적으로 추가한다.")
        for rx in d_rx
    )


@pytest.mark.xfail(
    strict=True,
    reason="Stage-2 byte-pinned in scripts/stage_ontology_refinement.py; pending #54 authorized source transition",
)
def test_plc_dcs_scada_difficulty_matches_logic_check_profile() -> None:
    tid = "plc_dcs_scada_remote_io_architecture_redundancy_availability_reliability"
    ti = _load_json(tid, "topic_importance.json")
    lc = _load_json(tid, "logic_check.json")
    assert ti["difficulty"] == lc["deterministic_checks"]["difficulty_profile"]


def _anchor_statement(tid: str, anchor_id: str) -> str:
    fa = _load_json(tid, "fact_anchor.json")
    for anchor in fa["anchors"]:
        if (anchor.get("anchor_id") or anchor.get("id")) == anchor_id:
            return str(anchor.get("statement") or "")
    raise KeyError(f"{tid}:{anchor_id} not found")


def test_engineering_formula_and_terminology_precision_guards() -> None:
    bad_linear_v2 = re.compile(r"선형\s*정전기력\s*\(\s*F\s*[∝=]")
    bad_hits: list[str] = []
    for tid in _all_pack_ids():
        fa = _load_json(tid, "fact_anchor.json")
        for anchor in fa.get("anchors") or []:
            stmt = str(anchor.get("statement") or "")
            if bad_linear_v2.search(stmt):
                aid = anchor.get("anchor_id") or anchor.get("id")
                bad_hits.append(f"{tid}:{aid}: {stmt[:100]!r}")
    assert not bad_hits, "\n".join(bad_hits)

    mems_a03 = _anchor_statement(
        "mems_comb_drive_electrostatic_actuator",
        "mems_comb_drive_electrostatic_actuator_a03",
    )
    assert "2N·ε·h/g" in mems_a03
    assert "F = N·ε·(h/g)·V²" in mems_a03
    assert "일정 정전기력" in mems_a03
    assert "선형 정전기력" not in mems_a03

    im_a05 = _anchor_statement(
        "induction_motor_dq_reference_frame_equivalent_circuit",
        "induction_motor_dq_reference_frame_equivalent_circuit_a05",
    )
    assert "극쌍수" in im_a05
    assert "L_m/L_r" in im_a05

    tp_a02 = _anchor_statement(
        "thermopile_noncontact_ir_temperature_sensor",
        "thermopile_noncontact_ir_temperature_sensor_a02",
    )
    assert "절대온도 K" in tp_a02
    assert "∝" in tp_a02
    assert "E = ε·σ·" not in tp_a02

    mrr_a04 = _anchor_statement(
        "measurement_repeatability_reproducibility",
        "measurement_repeatability_reproducibility_a04",
    )
    assert "%SV" in mrr_a04
    assert "%Tol" in mrr_a04
    assert "INT" in mrr_a04

    ssdc_a03 = _anchor_statement(
        "sensor_static_dynamic_performance_characteristics",
        "sensor_static_dynamic_performance_characteristics_a03",
    )
    assert "영점 복귀성" in ssdc_a03
    assert "Repeatability와 구별" in ssdc_a03

    pd_a03 = _anchor_statement(
        "photodiode_light_sensor_operation_modes",
        "photodiode_light_sensor_operation_modes_a03",
    )
    assert "열잡음" in pd_a03
    assert "생성-재결합" in pd_a03


def test_repaired_14_topic_sheets_sync_with_fact_anchor_statements() -> None:
    missing: list[str] = []
    for tid, _ in REPAIRED_14_DOMAIN_QUESTIONS:
        sheet = ROOT / "docs" / "topic_sheets" / f"{tid}.md"
        if not sheet.is_file():
            missing.append(f"{tid}: missing {sheet.relative_to(ROOT)}")
            continue
        sheet_text = sheet.read_text(encoding="utf-8")
        fa = _load_json(tid, "fact_anchor.json")
        for anchor in fa.get("anchors") or []:
            stmt = (anchor.get("statement") or "").strip()
            aid = anchor.get("anchor_id") or anchor.get("id")
            if stmt and stmt not in sheet_text:
                missing.append(f"{tid}:{aid}: statement missing from docs/topic_sheets/{tid}.md")
    assert not missing, "\n".join(missing)
