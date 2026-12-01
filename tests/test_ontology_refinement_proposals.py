import hashlib
import json
import re
from collections import Counter
from functools import lru_cache
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports/ontology_refinement"
BASELINE = "a4dccee12f185254bb9286c73a1f88c38d69daa2"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def baseline_bytes(path):
    relative = path.relative_to(ROOT).as_posix()
    return subprocess.check_output(
        ["git", "show", f"{BASELINE}:{relative}"], cwd=ROOT
    )


def baseline_json(path):
    return json.loads(baseline_bytes(path).decode("utf-8"))


def blob_sha(path):
    data = baseline_bytes(path)
    return hashlib.sha1(f"blob {len(data)}".encode() + bytes([0]) + data).hexdigest()


def anchor_rows(path):
    return {(a.get("anchor_id") or a.get("id")):
            next((a[k] for k in ("statement", "claim", "description")
                  if isinstance(a.get(k), str) and a[k].strip()), "")
            for a in baseline_json(path)["anchors"]}


def test_screening_inventory_and_historical_reconciliation():
    summary = load(REPORTS / "stage1_screening_summary.json")
    topic_count = baseline_json(ROOT / "rubrics/generated/topic_pack_manifest.generated.json")["topic_count"]
    assert summary["expected_topics"] == summary["topics_read"] == topic_count
    current = {}
    for path in sorted(REPORTS.glob("screening_batch_*.json")):
        report = load(path)
        assert report["score_effect"] == "none"
        for topic in report["topics"]:
            if topic.get("error"):
                continue
            source = ROOT / "rubrics/topic_packs" / topic["topic"] / "fact_anchor.json"
            assert topic["sha"] == blob_sha(source)
            assert len(topic["rows"]) == topic["count"]
            assert {r["id"] for r in topic["rows"]} == set(anchor_rows(source))
            for r in topic["rows"]:
                key = (topic["topic"], r["id"])
                assert key not in current
                current[key] = topic["sha"]
    assert len(current) == summary["anchor_count"] == summary["unique_anchor_ids"]
    historical = load(REPORTS / "stage1_historical_identity_reconciliation.json")
    assert historical["score_effect"] == "none"
    keys = [(r["topic_id"], r["anchor_id"]) for r in historical["rows"]]
    assert len(set(keys)) == historical["unique_history_ids"] == historical["history_rows"]
    for r, key in zip(historical["rows"], keys):
        assert r["current_blob_sha"] == current.get(key)
        status = ("NOT_FOUND" if key not in current else
                  "SAME_SOURCE_BLOB" if current[key] == r["prior_blob_sha"] else
                  "SOURCE_BLOB_CHANGED_RECHECK_TEXT")
        assert r["identity_status"] == status


def test_proposals_preserve_source_identity_and_non_scoring_status():
    paths = [REPORTS / "stage2_3_pilot_wording_proposals.json",
             *sorted(REPORTS.glob("stage2_3_wording_batch_*.json"))]
    seen = set()
    for path in paths:
        proposal = load(path)
        assert proposal["score_effect"] == "none"
        assert len(proposal["rows"]) == sum(proposal["counts"].values())
        for row in proposal["rows"]:
            source = ROOT / row["source_path"]
            key = (row["topic_id"], row["anchor_id"])
            assert key not in seen
            seen.add(key)
            assert blob_sha(source) == row["source_blob_sha"]
            assert anchor_rows(source)[row["anchor_id"]] == row["before"]
            assert row["proposed"].strip()
            assert row["review_status"] == "PROPOSED_NOT_APPLIED"
            assert row["score_effect"] == "none"
    for filename, source_file, key in (
        ("stage4_concept_review.json", "engineering_concepts.json", "concepts"),
        ("stage4_predicate_review.json", "canonical_predicates.json", "predicates"),
    ):
        report = load(REPORTS / filename)
        source = ROOT / "grading_ontology" / source_file
        assert report["source_blob_sha"] == blob_sha(source)
        expected = {x["id"]: x["aliases"] for x in baseline_json(source)[key]}
        assert {r["id"]: r["existing_aliases"] for r in report["rows"]} == expected
        assert len(report["rows"]) == len(expected)
        assert report["score_effect"] == "none"
        assert all(r["status"] == "PROPOSED_NOT_APPLIED" and r["definition"].strip()
                   for r in report["rows"])


def test_quantity_dimension_proposals_are_reference_consistent():
    report = load(REPORTS / "stage5_quantity_relation_proposals.json")
    assert report["score_effect"] == "none"
    assert report["review_status"] == "PROPOSED_NOT_APPLIED"
    for stem in ("quantities", "dimensions"):
        assert report["source_blob_shas"][stem] == blob_sha(
            ROOT / "grading_ontology" / (stem + ".json"))
    dims = report["existing_dimension_ids"] + [r["id"] for r in report["dimension_candidates"]]
    assert len(dims) == len(set(dims))
    quantities = report["existing_quantity_ids"] + [r["id"] for r in report["quantity_candidates"]]
    assert len(quantities) == len(set(quantities))
    assert all(r["dimension"] in dims for r in report["quantity_candidates"])
    for relation in report["formula_candidates"]:
        path = ROOT / "rubrics/topic_packs" / relation["owner_topic"] / "fact_anchor.json"
        assert relation["anchor_ref"] in anchor_rows(path)
        assert relation["conditions"]


def test_first_pass_covers_all_source_anchors_without_approval():
    summary = load(REPORTS / "stage2_first_pass_summary.json")
    assert summary["score_effect"] == "none"
    assert summary["review_status"] == "FIRST_PASS_COMPLETE_NOT_APPROVED"
    assert summary["canonical_changes"] == 0
    inventory = load(REPORTS / "stage1_screening_summary.json")
    source_topics = {t["topic_id"]: t for t in inventory["topics"]}
    seen = set()
    manual = set()
    manual_paths = [REPORTS / "stage2_3_pilot_wording_proposals.json",
                    *sorted(REPORTS.glob("stage2_3_wording_batch_0[2-5].json"))]
    for path in manual_paths:
        proposal = load(path)
        for row in proposal["rows"]:
            key = (row["topic_id"], row["anchor_id"])
            assert key not in seen
            seen.add(key)
            manual.add(key)
    changed = 0
    for path in sorted(REPORTS.glob("lexical_draft_batch_*.json")):
        proposal = load(path)
        assert proposal["baseline"] == summary["baseline"]
        assert proposal["score_effect"] == "none"
        assert proposal["scope"] == "lexical_only_not_semantic_review"
        glossary = proposal["glossary"]
        pattern = re.compile(r"(?<![A-Za-z0-9_./-])(" +
                             "|".join(re.escape(k) for k in sorted(glossary, key=len, reverse=True))
                             + r")(?![A-Za-z0-9_./-])")
        for topic in proposal["topics"]:
            topic_id = topic["topic_id"]
            source = ROOT / "rubrics/topic_packs" / topic_id / "fact_anchor.json"
            assert blob_sha(source) == topic["source_blob_sha"]
            assert topic["source_blob_sha"] == source_topics[topic_id]["source_blob_sha"]
            rows = anchor_rows(source)
            assert len(topic["rows"]) == len(rows)
            for row in topic["rows"]:
                key = (topic_id, row["anchor_id"])
                assert key not in seen
                seen.add(key)
                assert row["status"] == "AUTO_CANDIDATE_UNREVIEWED"
                before = rows[row["anchor_id"]]
                parts = re.split(r"(`[^`]*`|https?://\S+|\([^)]*\))", before)
                after = ("".join(part if i % 2 else pattern.sub(
                    lambda m: glossary[m.group(0)], part)
                    for i, part in enumerate(parts))
                    if re.search(r"[가-힣]", before) else before)
                assert row["changed"] == (before != after)
                if row["changed"]:
                    changed += 1
                    assert row["before"] == before
                    assert row["proposed"] == after
                else:
                    assert "proposed" not in row
    all_source_keys = {(topic, anchor) for topic in source_topics
                       for anchor in anchor_rows(ROOT / "rubrics/topic_packs" / topic / "fact_anchor.json")}
    assert seen == all_source_keys
    assert len(seen) == summary["anchors_total"] == inventory["anchor_count"]
    assert len(manual) == summary["individual_candidates"]
    assert len(seen - manual) == summary["automatic_rows"]
    assert changed == summary["automatic_changed"]
    assert len(seen - manual) - changed == summary["automatic_unchanged"]


def test_complete_individual_proposal_inventory():
    report = load(REPORTS / "stage2_individual_review_progress.json")
    inventory = load(REPORTS / "stage1_screening_summary.json")
    assert report["baseline"] == BASELINE
    assert report["review_status"] == "INDIVIDUAL_PROPOSALS_COMPLETE_NOT_APPROVED"
    assert report["score_effect"] == "none"
    assert report["canonical_changes"] == 0
    assert report["remaining_topics"] == report["remaining_anchors"] == 0
    assert report["pending_topics"] == []
    assert report["full_regression"] == "DEFERRED_FINAL_READY_PR"
    names = ["stage2_3_pilot_wording_proposals.json",
             *[p.name for p in sorted(REPORTS.glob("stage2_3_wording_batch_*.json"))]]
    assert len(names) == len(set(names))
    assert set(names) == set(report["individual_files"])
    actual = set()
    counts = Counter()
    topic_counts = Counter()
    for name in names:
        batch = load(REPORTS / name)
        assert batch["baseline"] == BASELINE
        assert batch["score_effect"] == "none"
        batch_counts = Counter()
        for row in batch["rows"]:
            topic, anchor = row["topic_id"], row["anchor_id"]
            assert (topic, anchor) not in actual
            actual.add((topic, anchor))
            source = ROOT / "rubrics/topic_packs" / topic / "fact_anchor.json"
            assert row["source_path"] == source.relative_to(ROOT).as_posix()
            assert row["source_blob_sha"] == blob_sha(source)
            assert row["before"] == anchor_rows(source)[anchor]
            assert row["proposed"].strip()
            assert row["review_status"] == "PROPOSED_NOT_APPLIED"
            assert row["score_effect"] == "none"
            batch_counts[row["disposition"]] += 1
            topic_counts[topic] += 1
        assert dict(batch_counts) == batch["counts"]
        counts.update(batch_counts)
    expected = {(t["topic_id"], anchor)
                for t in inventory["topics"]
                for anchor in anchor_rows(ROOT / "rubrics/topic_packs" /
                                          t["topic_id"] / "fact_anchor.json")}
    assert actual == expected
    assert len(actual) == report["anchors_total"] == report["individual_candidates"]
    assert len(topic_counts) == report["topics_total"] == report["individual_topics"]
    assert dict(counts) == report["individual_dispositions"]
    assert dict(topic_counts) == {t["topic_id"]: t["rows"] for t in report["reviewed_topics"]}
    assert all(t["source_blob_sha"] == blob_sha(ROOT / "rubrics/topic_packs" /
                                                t["topic_id"] / "fact_anchor.json")
               for t in report["reviewed_topics"])
