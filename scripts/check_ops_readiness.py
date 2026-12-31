#!/usr/bin/env python3
"""Read-only offline operational readiness check for prof_eng_answer."""

from __future__ import annotations

import argparse
import importlib
import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
TOPIC_PACKS_DIR = ROOT / "rubrics" / "topic_packs"
MASTER_PACKS_DIR = ROOT / "master_topic_packs"
GENERATED_MANIFEST = ROOT / "rubrics" / "generated" / "topic_pack_manifest.generated.json"
APPROVED_FACT_REGISTRY = ROOT / "grading" / "evidence" / "approved_fact_registry.json"
GRADING_AGENTS_PATH = ROOT / "grading_agents.py"

EXTRACTED_SUBMODULES = (
    "grading.scoring.originality_pipeline",
    "grading.scoring.question_type_feedback_pipeline",
    "grading.routing.model_answer_pipeline",
    "grading.scoring.rater_weighted_pipeline",
    "grading.scoring.semantic_guard_pipeline",
    "grading.scoring.fact_anchor_pipeline",
)


def _check_inventory() -> dict[str, Any]:
    topic_ids = sorted(
        p.parent.name
        for p in TOPIC_PACKS_DIR.glob("*/logic_check.json")
        if p.is_file()
    )
    master_ids = sorted(p.stem for p in MASTER_PACKS_DIR.glob("*.json") if p.is_file())
    generated_payload = (
        json.loads(GENERATED_MANIFEST.read_text(encoding="utf-8"))
        if GENERATED_MANIFEST.exists()
        else {}
    )
    raw_topics = generated_payload.get("topics") or []
    generated_ids = sorted(
        str(item.get("topic_id") if isinstance(item, dict) else item)
        for item in raw_topics
    )
    parity_ok = topic_ids == master_ids == generated_ids and len(topic_ids) > 0
    return {
        "topic_pack_count": len(topic_ids),
        "master_pack_count": len(master_ids),
        "generated_pack_count": len(generated_ids),
        "parity_ok": parity_ok,
    }


def _check_deterministic_rules() -> dict[str, Any]:
    enabled_packs = 0
    total_rules = 0
    core_total = 0
    core_enabled = 0
    greedy_dotstar_count = 0
    by_display_name: dict[str, list[str]] = defaultdict(list)

    for lc_path in sorted(TOPIC_PACKS_DIR.glob("*/logic_check.json")):
        pack_dir = lc_path.parent
        lc = json.loads(lc_path.read_text(encoding="utf-8"))
        ti_path = pack_dir / "topic_importance.json"
        ti_text = ti_path.read_text(encoding="utf-8") if ti_path.exists() else ""
        is_core = "CORE_MUST_PREPARE" in ti_text
        if is_core:
            core_total += 1

        dc = lc.get("deterministic_checks") or {}
        checks = dc.get("fatal_checks") or []
        if dc.get("enabled") is not False and checks:
            enabled_packs += 1
            total_rules += len(checks)
            if is_core:
                core_enabled += 1
            for check in checks:
                for pat in check.get("wrong_patterns") or check.get("patterns") or []:
                    if ".*" in str(pat):
                        greedy_dotstar_count += 1

        dn = str((lc.get("llm_profile") or {}).get("display_name") or "").strip()
        if dn:
            by_display_name[dn].append(pack_dir.name)

    duplicate_display_names = {
        dn: tids for dn, tids in by_display_name.items() if len(tids) > 1
    }
    return {
        "enabled_packs": enabled_packs,
        "total_rules": total_rules,
        "core_enabled": core_enabled,
        "core_total": core_total,
        "greedy_dotstar_count": greedy_dotstar_count,
        "duplicate_display_name_count": len(duplicate_display_names),
    }


def _check_fact_registry() -> dict[str, Any]:
    if not APPROVED_FACT_REGISTRY.exists():
        return {"covered_topics": 0, "entry_count": 0}
    payload = json.loads(APPROVED_FACT_REGISTRY.read_text(encoding="utf-8"))
    entries = (
        payload.get("facts")
        or payload.get("entries")
        or (payload if isinstance(payload, list) else [])
    )
    covered = {
        str(entry.get("topic_id"))
        for entry in entries
        if isinstance(entry, dict) and entry.get("topic_id")
    }
    return {
        "covered_topics": len(covered),
        "entry_count": len(entries),
    }


def _check_modules() -> dict[str, Any]:
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    import_errors: list[str] = []
    for mod_name in ("grading_agents", *EXTRACTED_SUBMODULES):
        try:
            importlib.import_module(mod_name)
        except Exception as exc:  # pragma: no cover - defensive report path
            import_errors.append(f"{mod_name}: {exc}")
    loc = len(GRADING_AGENTS_PATH.read_text(encoding="utf-8").splitlines())
    return {
        "grading_agents_loc": loc,
        "extracted_submodules": list(EXTRACTED_SUBMODULES),
        "submodule_imports_ok": not import_errors,
        "import_errors": import_errors,
    }


def _check_private_paths() -> bool:
    proc = subprocess.run(
        [sys.executable, "-B", str(ROOT / "scripts" / "check_private_paths.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    return proc.returncode == 0


def build_report() -> dict[str, Any]:
    inventory = _check_inventory()
    deterministic = _check_deterministic_rules()
    fact_registry = _check_fact_registry()
    modules = _check_modules()
    private_paths_clean = _check_private_paths()

    failures: list[str] = []
    if not inventory["parity_ok"]:
        failures.append("inventory parity mismatch across topic_packs, master_topic_packs, and generated manifest")
    if deterministic["greedy_dotstar_count"] != 0:
        failures.append(f"found {deterministic['greedy_dotstar_count']} greedy .* deterministic regex patterns")
    if deterministic["duplicate_display_name_count"] != 0:
        failures.append(f"found {deterministic['duplicate_display_name_count']} duplicate llm_profile.display_name values")
    if not modules["submodule_imports_ok"]:
        failures.append(f"module import failures: {modules['import_errors']}")
    if not private_paths_clean:
        failures.append("scripts/check_private_paths.py reported a failure")

    return {
        "status": "PASS" if not failures else "FAIL",
        "failures": failures,
        "inventory": inventory,
        "deterministic_checks": deterministic,
        "fact_registry": fact_registry,
        "modules": modules,
        "private_paths_clean": private_paths_clean,
    }


def _print_human(report: dict[str, Any]) -> None:
    inv = report["inventory"]
    det = report["deterministic_checks"]
    fr = report["fact_registry"]
    mod = report["modules"]
    print(f"OPS_READINESS={report['status']}")
    print(
        f"inventory: topic_packs={inv['topic_pack_count']} "
        f"master={inv['master_pack_count']} "
        f"generated={inv['generated_pack_count']} "
        f"parity_ok={inv['parity_ok']}"
    )
    print(
        f"deterministic_checks: enabled_packs={det['enabled_packs']}/{inv['topic_pack_count']} "
        f"rules={det['total_rules']} "
        f"core={det['core_enabled']}/{det['core_total']} "
        f"greedy_dotstar={det['greedy_dotstar_count']} "
        f"duplicate_display_name={det['duplicate_display_name_count']}"
    )
    print(
        f"fact_registry: covered_topics={fr['covered_topics']}/{inv['topic_pack_count']} "
        f"entries={fr['entry_count']}"
    )
    print(
        f"modules: grading_agents_loc={mod['grading_agents_loc']} "
        f"submodules={len(mod['extracted_submodules'])} "
        f"imports_ok={mod['submodule_imports_ok']}"
    )
    print(f"private_paths_clean={report['private_paths_clean']}")
    for failure in report["failures"]:
        print(f"FAILURE: {failure}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="emit JSON report")
    args = parser.parse_args(argv)
    report = build_report()
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        _print_human(report)
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
