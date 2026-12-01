#!/usr/bin/env python3
"""Reconcile existing review ledgers; never approve or alter scoring sources."""
import argparse
from collections import Counter
import json
from pathlib import Path

if __package__:
    from .stage_ontology_refinement import (
        BASELINE, RESTORATION_HEAD, anchor_index, git, git_blobs, source_path, verified_approval_restoration,
    )
else:
    from stage_ontology_refinement import (
        BASELINE, RESTORATION_HEAD, anchor_index, git, git_blobs, source_path, verified_approval_restoration,
    )

ROOT = Path(__file__).resolve().parents[1]
REPORTS = Path("reports/ontology_refinement")
SUPPORT = {"SUPPORTED_WITH_SCOPE", "PARTIALLY_SUPPORTED", "DERIVED_WITH_SCOPE", "UNVERIFIED"}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def identity(row):
    return row["path"], row["anchor_id"]


def reconcile(root=ROOT):
    reports = root / REPORTS
    recorded_restoration = verified_approval_restoration(root)
    queue = load(reports / "source_revalidation_queue_1644.json")
    queued = [row for batch in queue["batches"] for row in batch["rows"]]
    expected = {identity(row) for row in queued}
    if len(expected) != len(queued) or len(queued) != queue["total"]:
        raise ValueError("queue identities/count mismatch")
    seen, counts, files = set(), Counter(), []
    sources = {}
    historical_sources = {}
    restored_sources = {}
    current_counts = Counter()
    revalidation = []
    for path in sorted(reports.glob("batch_*_revalidation_part*.json")):
        ledger = load(path)
        rows = ledger["rows"]
        actual = Counter(row["source_support"] for row in rows)
        if len(rows) != ledger["total"] or dict(actual) != ledger["counts"]:
            raise ValueError(f"ledger counts mismatch: {path.name}")
        if ledger["score_effect"] != "none":
            raise ValueError(f"scoring ledger: {path.name}")
        history_verified = False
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
                sources[relative] = anchor_index(load(source_path(root, relative.as_posix())))
            current = sources[relative].get(row["anchor_id"], {}).get("statement")
            if current is None:
                raise ValueError(f"missing current anchor: {key}")
            source_ref = row.get("source_urls") or ledger.get("source", {}).get("drive_id")
            if not row["reason"].strip() or (row["source_support"] != "UNVERIFIED" and
                    (not source_ref or not (row["source_locator"] or "").strip())):
                raise ValueError(f"missing evidence locator: {key}")
            if current == row["statement"]:
                current_counts[row["source_support"]] += 1
            else:
                name = relative.as_posix()
                if not history_verified:
                    ledger_name = path.relative_to(root).as_posix()
                    if ledger != json.loads(git(root, "show", f"{RESTORATION_HEAD}:{ledger_name}")):
                        raise ValueError(f"unrecorded review history: {path.name}")
                    history_verified = True
                if name not in historical_sources:
                    commits = git(root, "log", "--first-parent", "--format=%H",
                                  f"{BASELINE}..{RESTORATION_HEAD}", "--", name).decode().split()
                    snapshots = git_blobs(root, [f"{commit}:{name}" for commit in [*commits, BASELINE]])
                    historical_sources[name] = [anchor_index(json.loads(raw)) for raw in snapshots.values()]
                if name not in restored_sources:
                    restored = recorded_restoration.get(name)
                    if restored is None:
                        restored = git(root, "show", f"{RESTORATION_HEAD}:{name}")
                    restored_sources[name] = anchor_index(json.loads(restored))
                reviewed = row["statement"]
                recorded = any(anchors.get(row["anchor_id"], {}).get("statement") == reviewed
                               for anchors in historical_sources[name])
                if not recorded or restored_sources[name].get(row["anchor_id"], {}).get("statement") != current:
                    raise ValueError(f"statement drift: {key}")
                revalidation.append({
                    "path": row["path"], "anchor_id": row["anchor_id"], "ledger": path.name,
                    "reviewed_statement": reviewed, "current_statement": current,
                    "status": "SOURCE_REVIEW_REQUIRED",
                })
            seen.add(key)
        counts.update(actual)
        files.append(path.name)
    return {
        "status": "RECONCILED_NOT_APPROVED", "score_effect": "none",
        "scope": "Existing 1644-item queue and all batch revalidation ledgers; initial historical reviews excluded.",
        "queued": len(expected), "recorded_judgments": len(seen),
        "pending_judgments": len(expected - seen), "support_counts": dict(sorted(counts.items())),
        "current_support_counts": dict(sorted(current_counts.items())),
        "revalidation_required": len(revalidation), "revalidation": revalidation,
        "limitations": "Support counts preserve recorded judgments. Current support counts include exact text matches only. URLs are evidence locators. Scoring admission requires separate approval.",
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
