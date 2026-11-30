#!/usr/bin/env python3
"""Reconcile existing review ledgers; never approve or alter scoring sources."""
import argparse
from collections import Counter
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = Path("reports/ontology_refinement")
SUPPORT = {"SUPPORTED_WITH_SCOPE", "PARTIALLY_SUPPORTED", "DERIVED_WITH_SCOPE", "UNVERIFIED"}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def identity(row):
    return row["path"], row["anchor_id"]


def reconcile(root=ROOT):
    reports = root / REPORTS
    queue = load(reports / "source_revalidation_queue_1644.json")
    queued = [row for batch in queue["batches"] for row in batch["rows"]]
    expected = {identity(row) for row in queued}
    if len(expected) != len(queued) or len(queued) != queue["total"]:
        raise ValueError("queue identities/count mismatch")
    seen, counts, files = set(), Counter(), []
    sources = {}
    for path in sorted(reports.glob("batch_*_revalidation_part*.json")):
        ledger = load(path)
        rows = ledger["rows"]
        actual = Counter(row["source_support"] for row in rows)
        if len(rows) != ledger["total"] or dict(actual) != ledger["counts"]:
            raise ValueError(f"ledger counts mismatch: {path.name}")
        if ledger["score_effect"] != "none":
            raise ValueError(f"scoring ledger: {path.name}")
        for row in rows:
            key = identity(row)
            if key not in expected or key in seen:
                raise ValueError(f"unknown/duplicate identity: {key}")
            if row["source_support"] not in SUPPORT or row["approval"] != "NOT_APPROVED":
                raise ValueError(f"invalid support/approval: {key}")
            relative = Path(row["path"])
            if relative.is_absolute() or ".." in relative.parts or not relative.as_posix().startswith("rubrics/topic_packs/"):
                raise ValueError(f"invalid source path: {relative}")
            if relative not in sources:
                anchors = load(root / relative)["anchors"]
                sources[relative] = {(a.get("anchor_id") or a.get("id")): a["statement"] for a in anchors}
            if sources[relative].get(row["anchor_id"]) != row["statement"]:
                raise ValueError(f"statement drift: {key}")
            source_ref = row.get("source_urls") or ledger.get("source", {}).get("drive_id")
            if not row["reason"].strip() or (row["source_support"] != "UNVERIFIED" and
                    (not source_ref or not (row["source_locator"] or "").strip())):
                raise ValueError(f"missing evidence locator: {key}")
            seen.add(key)
        counts.update(actual)
        files.append(path.name)
    return {
        "status": "RECONCILED_NOT_APPROVED", "score_effect": "none",
        "scope": "Existing 1644-item queue and all batch revalidation ledgers; initial historical reviews excluded.",
        "queued": len(expected), "recorded_judgments": len(seen),
        "pending_judgments": len(expected - seen), "support_counts": dict(sorted(counts.items())),
        "limitations": "Identity, exact current text and ledger counts checked. URLs are locators, not independently verified evidence. Recorded judgments do not imply technical completion or scoring admission.",
        "ledgers": files,
        "pending": [{"path": p, "anchor_id": a} for p, a in sorted(expected - seen)],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = reconcile()
    content = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(content, encoding="utf-8")
    else:
        print(content, end="")


if __name__ == "__main__":
    main()
