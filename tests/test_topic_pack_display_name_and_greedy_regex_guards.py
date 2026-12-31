"""Guards against copy-pasted llm_profile.display_name, greedy .* regexes, and unmatched examples."""

from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

from grading.evidence.logic_check_evaluator import (
    SAFE_CORRECTION_HINT_TOPIC_IDS,
    _find_wrong_pattern,
)

ROOT = Path(__file__).resolve().parents[1]
TOPIC_PACKS = ROOT / "rubrics" / "topic_packs"
MASTER_PACKS = ROOT / "master_topic_packs"

HARDENED_5_PACKS = (
    "industrial_ethernet_opcua_interoperability",
    "industrial_wireless_hart_isa100",
    "pid_controller_tuning_sequence_gain_effects",
    "second_order_lag_response_by_damping_ratio",
    "temperature_measurement_error_heat_transfer",
)


def test_no_duplicate_llm_profile_display_name_across_topic_packs() -> None:
    by_name: dict[str, list[str]] = defaultdict(list)
    for pack_dir in sorted(TOPIC_PACKS.iterdir()):
        lc_path = pack_dir / "logic_check.json"
        if not lc_path.exists():
            continue
        lc = json.loads(lc_path.read_text(encoding="utf-8"))
        dn = str((lc.get("llm_profile") or {}).get("display_name") or "").strip()
        if dn:
            by_name[dn].append(pack_dir.name)
    dupes = {dn: tids for dn, tids in by_name.items() if len(tids) > 1}
    assert not dupes, f"Duplicate llm_profile.display_name found: {dupes}"


def test_bode_and_plc_display_name_and_topic_name_match_master_title() -> None:
    for tid in (
        "bode_frequency_response_stability_margin_bandwidth",
        "plc_dcs_scada_remote_io_architecture_redundancy_availability_reliability",
    ):
        lc = json.loads((TOPIC_PACKS / tid / "logic_check.json").read_text(encoding="utf-8"))
        title_ko = json.loads((MASTER_PACKS / f"{tid}.json").read_text(encoding="utf-8"))["title_ko"]
        assert lc["llm_profile"]["display_name"] == title_ko, tid
        assert lc["deterministic_checks"]["topic_name"] == title_ko, tid


def test_zero_greedy_dotstar_and_all_examples_match_across_enabled_packs() -> None:
    greedy: list[str] = []
    unmatched: list[str] = []
    for pack_dir in sorted(TOPIC_PACKS.iterdir()):
        lc_path = pack_dir / "logic_check.json"
        if not lc_path.exists():
            continue
        lc = json.loads(lc_path.read_text(encoding="utf-8"))
        dc = lc.get("deterministic_checks") or {}
        if dc.get("enabled") is False:
            continue
        use_safe = pack_dir.name in SAFE_CORRECTION_HINT_TOPIC_IDS
        for check in dc.get("fatal_checks") or []:
            cid = str(check.get("id") or "")
            pats = check.get("wrong_patterns") or check.get("patterns") or []
            for pat in pats:
                if ".*" in pat:
                    greedy.append(f"{pack_dir.name}:{cid} -> {pat}")
            for ex in check.get("examples_or_patterns") or []:
                if not any(
                    _find_wrong_pattern(ex, pat, use_safe_correction_hints=use_safe)[0]
                    for pat in pats
                ):
                    unmatched.append(f"{pack_dir.name}:{cid} -> {ex!r}")
    assert not greedy, "\n".join(greedy)
    assert not unmatched, "\n".join(unmatched)


def test_hardened_5_packs_have_zero_own_fact_anchor_regex_hits() -> None:
    hits: list[str] = []
    for tid in HARDENED_5_PACKS:
        lc = json.loads((TOPIC_PACKS / tid / "logic_check.json").read_text(encoding="utf-8"))
        fa = json.loads((TOPIC_PACKS / tid / "fact_anchor.json").read_text(encoding="utf-8"))
        checks = (lc.get("deterministic_checks") or {}).get("fatal_checks") or []
        for anchor in fa.get("anchors") or []:
            stmt = str(anchor.get("statement") or "")
            aid = str(anchor.get("anchor_id") or "")
            for check in checks:
                for pat in check.get("wrong_patterns") or check.get("patterns") or []:
                    if re.search(pat, stmt, re.IGNORECASE):
                        hits.append(f"{tid}:{check.get('id')} matched {aid}: {stmt[:80]!r}")
    assert not hits, "\n".join(hits)
