"""Preview migration without modifying canonical or generated grading inputs."""
from __future__ import annotations

import copy
import json
import subprocess
from pathlib import Path

import pytest

from scripts import stage_ontology_refinement as preview
from scripts.stage_ontology_refinement import (
    ROOT, BASELINE, PreviewError, blob_sha, build, build_topic_candidate, digest,
    anchor_index, export, serialized, statement_field, walk_exact,
)


def fixture():
    source = {"topic_id": "sample", "title": "sample", "anchors": [
        {"anchor_id": "a", "statement": "원문 A", "weight": 2, "required": True,
         "keywords": ["A"], "expected": "same expected"},
        {"anchor_id": "b", "statement": "원문 B", "weight": 1},
        {"anchor_id": "c", "statement": "원문 C", "weight": 3},
    ]}
    raw = serialized(source)
    rows = [
        {"topic_id": "sample", "anchor_id": a["anchor_id"], "before": a["statement"],
         "proposed": "후보 " + a["anchor_id"], "source_blob_sha": blob_sha(raw),
         "disposition": d, "review_status": "PROPOSED_NOT_APPLIED", "score_effect": "none"}
        for a, d in zip(source["anchors"], ["STYLE_ONLY", "TECHNICAL_REVIEW", "KEEP"])
    ]
    return source, raw, rows


def test_preview_edits_only_style_statement():
    source, raw, rows = fixture()
    candidate, entries = build_topic_candidate(raw, rows, "sample")
    expected = copy.deepcopy(source)
    expected["anchors"][0]["statement"] = rows[0]["proposed"]
    assert candidate == expected
    assert [e["state"] for e in entries] == [
        "EQUIVALENCE_REVIEW_REQUIRED", "ADJUDICATION_REQUIRED", "KEEP_CURRENT"]
    assert [e["materialized_in_preview"] for e in entries] == [True, False, False]
    assert all(e["score_effect"] == "none" for e in entries)
    assert json.loads(raw) == source


@pytest.mark.parametrize("mutation", ["stale", "before", "duplicate", "missing", "approved", "score", "wrong_topic"])
def test_preview_fails_closed(mutation):
    _, raw, rows = fixture()
    if mutation == "stale":
        rows[0]["source_blob_sha"] = "0" * 40
    elif mutation == "before":
        rows[0]["before"] = "mismatch"
    elif mutation == "duplicate":
        rows[1] = copy.deepcopy(rows[0])
    elif mutation == "missing":
        rows.pop()
    elif mutation == "approved":
        rows[0]["review_status"] = "approved"
    elif mutation == "score":
        rows[0]["score_effect"] = "changed"
    elif mutation == "wrong_topic":
        rows[0]["topic_id"] = "other"
    with pytest.raises(PreviewError):
        build_topic_candidate(raw, rows, "sample")


def test_exact_mirror_pointer():
    value = {"a/b": ["exact", {"~": "exact"}], "no": "exact extra"}
    assert list(walk_exact(value, "exact")) == ["/a~1b/0", "/a~1b/1/~0"]


def test_full_preview_has_complete_coverage_without_scoring_changes(tmp_path):
    manifest, outputs = build(ROOT)
    assert manifest["topics"] == 89
    assert manifest["anchors"] == 2096
    assert manifest["canonical_changes"] == 0
    assert manifest["score_effect"] == "none"
    assert manifest["status"] == "PREVIEW_ONLY_NOT_APPLIED"
    assert manifest["dispositions"] == {
        "STYLE_ONLY": 1702, "TECHNICAL_REVIEW": 139, "SPLIT_PROPOSAL": 77,
        "DUPLICATE_CANDIDATE": 5, "RELATION_REVIEW": 111, "KEEP": 62}
    assert len(manifest["topic_manifests"]) == 89
    assert len(outputs) == 91
    assert manifest["output_sha256"] == {k: digest(v) for k, v in sorted(outputs.items())}
    queue = json.loads(outputs["review_queue.json"])
    assert len(queue["rows"]) == 2096
    assert len({(e["topic_id"], e["anchor_id"]) for e in queue["rows"]}) == 2096
    assert sum(e["state"] == "ADJUDICATION_REQUIRED" for e in queue["rows"]) == 332
    assert sum(e["state"] == "EQUIVALENCE_REVIEW_REQUIRED" for e in queue["rows"]) == 1702
    assert sum(e["state"] == "KEEP_CURRENT" for e in queue["rows"]) == 62
    for topic in manifest["topic_manifests"]:
        raw = subprocess.check_output(["git", "show", f"{BASELINE}:{topic['source_path']}"], cwd=ROOT)
        assert digest(raw) == topic["source_sha256"]
        assert blob_sha(raw) == topic["source_blob_sha"]
        assert digest(outputs[topic["preview_path"]]) == topic["preview_sha256"]
    ledgers = [json.loads(p.read_text(encoding="utf-8"))
               for p in sorted((ROOT / "reports/ontology_refinement").glob("applied_style_batch_*.json"))]
    applied_keys = {(ledger["topic_id"], aid) for ledger in ledgers
                    for aid in ledger["applied_anchor_ids"]}
    assert len(applied_keys) == sum(len(ledger["applied_anchor_ids"]) for ledger in ledgers)
    assert manifest["historically_applied_anchors"] == len(applied_keys)
    assert {(e["topic_id"], e["anchor_id"]) for e in queue["rows"]
            if e["historically_applied_on_draft_branch"]} == applied_keys
    live = {
        topic["topic_id"]: anchor_index(json.loads((ROOT / topic["source_path"]).read_bytes()))
        for topic in manifest["topic_manifests"]
    }
    current_keys = set()
    for entry in queue["rows"]:
        key = entry["topic_id"], entry["anchor_id"]
        anchor = live[key[0]][key[1]]
        if key in applied_keys and anchor[statement_field(anchor)] == entry["proposed"]:
            current_keys.add(key)
    assert current_keys == set()
    assert manifest["live_draft_applied_anchors"] == len(current_keys)
    assert {(e["topic_id"], e["anchor_id"]) for e in queue["rows"]
            if e["applied_on_draft_branch"]} == current_keys
    ontology = json.loads(outputs["ontology_candidates.json"])
    assert {change["id"] for change in ontology["predicate_alias_changes_since_review"]} == {
        "derived_by_ratio", "does_not_guarantee",
    }
    assert manifest["registry_linked_rows"] > 0
    assert 0 <= manifest["preview_text_changes"] <= 1702
    # Avoid rebuilding the full preview a second time; path checks fail before build.
    with pytest.raises(PreviewError):
        export(ROOT, ROOT / "candidate")
    with pytest.raises(PreviewError):
        export(ROOT, tmp_path)


def test_approval_restoration_rejects_unrecorded_anchor_changes(tmp_path, monkeypatch):
    ledger = json.loads((ROOT / preview.APPROVAL_RESTORE_LEDGER).read_bytes())
    changed = next(row for row in ledger["paths"] if row.get("changed_anchor_ids"))
    changed["changed_anchor_ids"].pop()
    tampered = tmp_path / "restoration.json"
    tampered.write_bytes(serialized(ledger))
    monkeypatch.setattr(preview, "APPROVAL_RESTORE_LEDGER", tampered)
    with pytest.raises(PreviewError, match="ledger does not match recorded blobs and anchor IDs"):
        preview.verified_approval_restoration(ROOT)
