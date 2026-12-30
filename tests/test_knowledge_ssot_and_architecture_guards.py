"""Guards for Knowledge SSOT alignment and architectural debt freeze."""

from __future__ import annotations

import json
from pathlib import Path

from scripts.sync_topic_sheets import (
    BEGIN_MARKER,
    END_MARKER,
    active_topic_ids,
    check_topic_sheets,
    sync_sheet_text,
)

ROOT = Path(__file__).resolve().parents[1]

# Existing legacy per-topic policy/checker modules in grading/evidence/.
# Consolidating or removing these files is encouraged; adding new per-topic
# Python policy/checker modules is blocked so new rules converge into
# declarative rubrics/topic_packs/<topic_id>/logic_check.json.
FROZEN_LEGACY_EVIDENCE_POLICY_FILES = frozenset(
    {
        "bathtub_curve_maintenance_anchor_policy.py",
        "cavitation_flashing_anchor_policy.py",
        "control_dynamics_misconception_policy.py",
        "control_valve_formula_checker.py",
        "cv_kv_sizing_anchor_policy.py",
        "dcs_plc_anchor_policy.py",
        "dp_transmitter_calibration_anchor_policy.py",
        "electromechanical_analogy_anchor_policy.py",
        "fact_anchor_domain_policies.py",
        "fieldbus_misconception_policy.py",
        "fmea_fta_failure_analysis_anchor_policy.py",
        "hazop_lopa_sis_anchor_policy.py",
        "iiot_smart_factory_anchor_policy.py",
        "inverter_motor_harmonics_emi_anchor_policy.py",
        "logic_check_score_policy.py",
        "magnetostrictive_anchor_policy.py",
        "orifice_dp_flowmeter_anchor_policy.py",
        "pid_tuning_anchor_policy.py",
        "pneumatic_signal_actuator_anchor_policy.py",
        "power_electronics_topic_packs_anchor_policy.py",
        "process_control_loop_anchor_policy.py",
        "process_dead_time_anchor_policy.py",
        "rbd_importance_redundancy_anchor_policy.py",
        "tbm_cbm_maintenance_priority_anchor_policy.py",
        "temperature_measurement_error_anchor_policy.py",
        "thermocouple_cjc_anchor_policy.py",
    }
)


def test_master_topic_packs_title_ko_matches_canonical_topic_packs() -> None:
    issues: list[str] = []
    for tid in active_topic_ids(ROOT):
        master_path = ROOT / "master_topic_packs" / f"{tid}.json"
        if not master_path.is_file():
            issues.append(f"{tid}: missing master_topic_packs/{tid}.json")
            continue
        master = json.loads(master_path.read_text(encoding="utf-8"))
        master_title = str(master.get("title_ko") or "").strip()
        if not master_title or master_title == tid:
            issues.append(f"{tid}: invalid master title_ko={master_title!r}")
            continue
        ma_path = ROOT / "rubrics" / "topic_packs" / tid / "model_answer.json"
        if ma_path.is_file():
            ma = json.loads(ma_path.read_text(encoding="utf-8"))
            ma_title = str(ma.get("title_ko") or "").strip()
            if ma_title and master_title != ma_title:
                issues.append(f"{tid}: master.title_ko={master_title!r} != model_answer.title_ko={ma_title!r}")
    assert not issues, "\n".join(issues)


def test_all_123_topic_sheets_are_synced_with_canonical_fact_anchors() -> None:
    checked, drifted = check_topic_sheets(ROOT)
    assert checked == 123
    assert not drifted, f"Run python3 -B scripts/sync_topic_sheets.py --write; drifted: {drifted}"

    missing: list[str] = []
    for tid in active_topic_ids(ROOT):
        sheet_text = (ROOT / "docs" / "topic_sheets" / f"{tid}.md").read_text(encoding="utf-8")
        fa = json.loads(
            (ROOT / "rubrics" / "topic_packs" / tid / "fact_anchor.json").read_text(encoding="utf-8")
        )
        for anchor in fa.get("anchors") or []:
            stmt = str(anchor.get("statement") or "").strip()
            if stmt and stmt not in sheet_text:
                aid = anchor.get("anchor_id") or anchor.get("id")
                missing.append(f"{tid}:{aid}: missing verbatim statement in docs/topic_sheets/{tid}.md")
    assert not missing, "\n".join(missing)


def test_sync_topic_sheets_is_idempotent_and_preserves_hand_authored_content() -> None:
    block_v1 = f"{BEGIN_MARKER}\n- `a1`: v1\n{END_MARKER}"
    block_v2 = f"{BEGIN_MARKER}\n- `a1`: v2\n{END_MARKER}"

    hand_authored = "# Sample Topic Sheet\n\n## Hand Notes\nKeep me verbatim.\n"
    first = sync_sheet_text(hand_authored, block_v1, title_ko="Sample", topic_id="sample")
    assert first.startswith(hand_authored.rstrip())
    assert block_v1 in first

    # Updating an existing marker block preserves text before AND after it.
    with_trailing = first + "\n## Trailing Notes\nAlso keep me.\n"
    updated = sync_sheet_text(with_trailing, block_v2, title_ko="Sample", topic_id="sample")
    assert "## Hand Notes\nKeep me verbatim." in updated
    assert "## Trailing Notes\nAlso keep me." in updated
    assert block_v2 in updated
    assert block_v1 not in updated

    # Strict idempotency on second pass.
    assert sync_sheet_text(updated, block_v2, title_ko="Sample", topic_id="sample") == updated


def test_no_new_per_topic_python_policy_files_in_grading_evidence() -> None:
    evidence_dir = ROOT / "grading" / "evidence"
    actual = {
        p.name
        for p in evidence_dir.glob("*.py")
        if any(token in p.name for token in ("policy", "policies", "checker"))
    }
    added = sorted(actual - FROZEN_LEGACY_EVIDENCE_POLICY_FILES)
    assert not added, (
        "New per-topic Python policy/checker module(s) are frozen in grading/evidence/; "
        "express new rules declaratively in rubrics/topic_packs/<topic_id>/logic_check.json instead: "
        f"{added}"
    )
