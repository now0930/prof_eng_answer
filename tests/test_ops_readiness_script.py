"""Unit tests for the read-only operational readiness checker script."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "check_ops_readiness.py"


def test_check_ops_readiness_json_contract_passes() -> None:
    proc = subprocess.run(
        [sys.executable, "-B", str(SCRIPT), "--json"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr or proc.stdout
    payload = json.loads(proc.stdout)

    assert payload["status"] == "PASS"
    assert payload["failures"] == []

    inv = payload["inventory"]
    assert inv["parity_ok"] is True
    assert inv["topic_pack_count"] == inv["master_pack_count"] == inv["generated_pack_count"] == 123

    det = payload["deterministic_checks"]
    assert det["greedy_dotstar_count"] == 0
    assert det["duplicate_display_name_count"] == 0
    assert det["enabled_packs"] >= 43

    mod = payload["modules"]
    assert mod["submodule_imports_ok"] is True
    assert len(mod["extracted_submodules"]) == 6

    assert payload["private_paths_clean"] is True
