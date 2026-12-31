"""Guards for topic-pack empty-alias warning scoping and CI pytest-xdist."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

from scripts.validate_topic_pack_quality import _validate_logic_check

ROOT = Path(__file__).resolve().parents[1]


def test_validate_topic_pack_quality_has_zero_warnings_across_all_packs() -> None:
    proc = subprocess.run(
        [sys.executable, "-B", "scripts/validate_topic_pack_quality.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    assert "errors: 0" in proc.stdout
    assert "warnings: 0" in proc.stdout, proc.stdout


def test_validate_logic_check_alias_warning_respects_enabled_flag(tmp_path: Path) -> None:
    pack_disabled = tmp_path / "sample_disabled"
    pack_disabled.mkdir()
    (pack_disabled / "logic_check.json").write_text(
        json.dumps(
            {
                "topic_id": "sample_disabled",
                "deterministic_checks": {"enabled": False, "topic_aliases": []},
            }
        ),
        encoding="utf-8",
    )
    errors_d: list[str] = []
    warnings_d: list[str] = []
    _validate_logic_check(pack_disabled, errors_d, warnings_d, require_logic=True)
    assert errors_d == []
    assert warnings_d == []

    pack_enabled = tmp_path / "sample_enabled"
    pack_enabled.mkdir()
    (pack_enabled / "logic_check.json").write_text(
        json.dumps(
            {
                "topic_id": "sample_enabled",
                "deterministic_checks": {"enabled": True, "topic_aliases": []},
            }
        ),
        encoding="utf-8",
    )
    errors_e: list[str] = []
    warnings_e: list[str] = []
    _validate_logic_check(pack_enabled, errors_e, warnings_e, require_logic=True)
    assert errors_e == []
    assert warnings_e == ["sample_enabled: logic_check deterministic_checks.topic_aliases empty"]


def test_validation_workflow_installs_pytest_xdist() -> None:
    wf = (ROOT / ".github" / "workflows" / "validation.yml").read_text(encoding="utf-8")
    assert "pytest-xdist" in wf
