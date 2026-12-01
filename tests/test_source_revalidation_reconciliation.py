import json
from pathlib import Path

import pytest

from scripts.reconcile_source_revalidation import REPORTS, reconcile


def fixture(tmp_path):
    reports = tmp_path / REPORTS
    reports.mkdir(parents=True)
    path = "rubrics/topic_packs/synthetic/fact_anchor.json"
    source = tmp_path / path
    source.parent.mkdir(parents=True)
    source.write_text(json.dumps({"anchors": [{"id": "a", "statement": "bounded claim"}]}))
    row = {"path": path, "anchor_id": "a", "statement": "bounded claim",
           "source_support": "PARTIALLY_SUPPORTED", "approval": "NOT_APPROVED",
           "source_urls": ["https://example.org/source"], "source_locator": "section 1",
           "reason": "Only part of the bounded claim is supported."}
    (reports / "source_revalidation_queue_1644.json").write_text(json.dumps({
        "total": 1, "batches": [{"rows": [row]}]}))
    ledger = {"total": 1, "counts": {"PARTIALLY_SUPPORTED": 1},
              "score_effect": "none", "rows": [row]}
    file = reports / "batch_06_revalidation_part01.json"
    file.write_text(json.dumps(ledger))
    return file, ledger, source


def test_existing_ledgers_reconcile_without_approval():
    result = reconcile()
    assert result["queued"] == result["recorded_judgments"] + result["pending_judgments"]
    assert sum(result["support_counts"].values()) == result["recorded_judgments"]
    assert len(result["pending"]) == result["pending_judgments"]
    assert result["status"] == "RECONCILED_NOT_APPROVED"
    assert result["score_effect"] == "none"
    assert sum(result["current_support_counts"].values()) + result["revalidation_required"] == result["recorded_judgments"]
    assert len(result["revalidation"]) == result["revalidation_required"]
    assert any(row["anchor_id"] == "chl_dfm_dfa" for row in result["revalidation"])
    for row in result["revalidation"]:
        assert row["reviewed_statement"] != row["current_statement"]
        assert row["status"] == "SOURCE_REVIEW_REQUIRED"


@pytest.mark.parametrize("defect", ["duplicate", "counts", "text", "approval", "evidence", "unknown"])
def test_reconciliation_rejects_invalid_evidence(tmp_path, defect):
    file, ledger, source = fixture(tmp_path)
    assert reconcile(tmp_path)["recorded_judgments"] == 1
    if defect == "duplicate":
        file.with_name("batch_06_revalidation_part02.json").write_text(json.dumps(ledger))
    elif defect == "counts":
        ledger["total"] = 2
    elif defect == "text":
        source.write_text(json.dumps({"anchors": [{"id": "a", "statement": "changed claim"}]}))
    elif defect == "approval":
        ledger["rows"][0]["approval"] = "APPROVED"
    elif defect == "evidence":
        ledger["rows"][0]["source_urls"] = []
    else:
        ledger["rows"][0]["anchor_id"] = "unknown"
    file.write_text(json.dumps(ledger))
    with pytest.raises(ValueError):
        reconcile(tmp_path)
