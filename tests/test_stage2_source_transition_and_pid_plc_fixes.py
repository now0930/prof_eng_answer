"""Verify #54 Stage-2/Stage-6 managed source transition and PID/PLC fixes."""

from __future__ import annotations

import json
from pathlib import Path
import re

import pytest

from scripts.stage_ontology_refinement import (
    PreviewError,
    ROOT,
    build,
    reconcile_live_sources,
    serialized,
)


def test_stage2_preview_records_post_stage6_managed_transitions_without_breaking_provenance() -> None:
    manifest, _ = build(ROOT)
    assert manifest["post_stage6_transition_policy"] == "managed_topic_pack_workflow"
    assert manifest["live_draft_applied_anchors"] == 0
    transitions = manifest["post_stage6_source_transitions"]
    assert manifest["post_stage6_source_transition_count"] == len(transitions)

    by_path = {row["path"]: row for row in transitions}
    for rel in (
        "rubrics/topic_packs/pid_controller_tuning_sequence_gain_effects/logic_check.json",
        "rubrics/topic_packs/plc_dcs_scada_remote_io_architecture_redundancy_availability_reliability/logic_check.json",
    ):
        assert rel in by_path, f"expected transition record for {rel}"
        assert by_path[rel]["frozen_blob_sha"] != by_path[rel]["live_blob_sha"]


def test_reconcile_live_sources_fails_closed_on_topic_mismatch_or_duplicate_anchor_id(
    tmp_path: Path,
) -> None:
    rel = "rubrics/topic_packs/sample_topic/fact_anchor.json"
    target = tmp_path / rel
    target.parent.mkdir(parents=True)

    frozen_payload = {
        "topic_id": "sample_topic",
        "anchors": [{"anchor_id": "a1", "statement": "원본 문장"}],
    }
    frozen_raw = serialized(frozen_payload)
    frozen = {rel: frozen_raw}

    # Valid managed edit updates statement and is audited with changed_anchor_ids.
    valid_live = {
        "topic_id": "sample_topic",
        "anchors": [{"anchor_id": "a1", "statement": "수정 문장"}],
    }
    target.write_bytes(serialized(valid_live))
    live, transitions = reconcile_live_sources(tmp_path, frozen)
    assert json.loads(live[rel]) == valid_live
    assert len(transitions) == 1
    assert transitions[0]["changed_anchor_ids"] == ["a1"]
    assert transitions[0]["frozen_blob_sha"] != transitions[0]["live_blob_sha"]

    # Topic identity mismatch fails closed.
    target.write_bytes(serialized({"topic_id": "wrong_topic", "anchors": valid_live["anchors"]}))
    with pytest.raises(PreviewError, match="live topic identity mismatch"):
        reconcile_live_sources(tmp_path, frozen)

    # Duplicate anchor_id fails closed.
    target.write_bytes(
        serialized(
            {
                "topic_id": "sample_topic",
                "anchors": [
                    {"anchor_id": "a1", "statement": "중복 1"},
                    {"anchor_id": "a1", "statement": "중복 2"},
                ],
            }
        )
    )
    with pytest.raises(PreviewError, match="duplicate anchor ID"):
        reconcile_live_sources(tmp_path, frozen)


def test_pid_fatal_rules_consistent_and_avoid_greedy_self_triggers() -> None:
    base = ROOT / "rubrics" / "topic_packs" / "pid_controller_tuning_sequence_gain_effects"
    lc = json.loads((base / "logic_check.json").read_text(encoding="utf-8"))
    fa = json.loads((base / "fact_anchor.json").read_text(encoding="utf-8"))

    top_by_id = {c["id"]: c for c in lc["fatal_checks"]}
    dc_by_id = {c["id"]: c for c in lc["deterministic_checks"]["fatal_checks"]}
    for cid in ("integral_increases_damping", "derivative_removes_steady_state_error"):
        assert top_by_id[cid]["wrong_patterns"] == dc_by_id[cid]["wrong_patterns"]

    statements = [
        (a.get("anchor_id") or a.get("id"), str(a.get("statement") or ""))
        for a in fa["anchors"]
    ]
    hits: list[str] = []
    for ch in lc["deterministic_checks"]["fatal_checks"]:
        for pat in ch.get("wrong_patterns") or []:
            rx = re.compile(pat, re.IGNORECASE)
            for aid, stmt in statements:
                if rx.search(stmt):
                    hits.append(f"{ch['id']} {pat!r} matched {aid}: {stmt[:80]!r}")
    assert not hits, "\n".join(hits)

    i_rx = [re.compile(p, re.IGNORECASE) for p in dc_by_id["integral_increases_damping"]["wrong_patterns"]]
    d_rx = [re.compile(p, re.IGNORECASE) for p in dc_by_id["derivative_removes_steady_state_error"]["wrong_patterns"]]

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


def test_plc_dcs_scada_difficulty_aligned_across_importance_and_logic_check() -> None:
    base = ROOT / "rubrics" / "topic_packs" / "plc_dcs_scada_remote_io_architecture_redundancy_availability_reliability"
    ti = json.loads((base / "topic_importance.json").read_text(encoding="utf-8"))
    lc = json.loads((base / "logic_check.json").read_text(encoding="utf-8"))
    assert ti["difficulty"] == "THEORY_CORE"
    assert lc["deterministic_checks"]["difficulty_profile"] == "THEORY_CORE"
    assert lc["llm_profile"]["difficulty"] == "THEORY_CORE"
