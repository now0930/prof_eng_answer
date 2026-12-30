#!/usr/bin/env python3
"""Build a reproducible, score-neutral ontology migration preview.

This is NOT an approval or canonical apply command. Only exact source-pinned
STYLE_ONLY proposals are materialized in isolated candidate payloads. They
still require semantic equivalence review and managed application. All other
dispositions remain in the review queue; no scoring artifacts are generated.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import copy
import hashlib
import json
from pathlib import Path
import subprocess
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REPORTS = Path("reports/ontology_refinement")
BASELINE = "a4dccee12f185254bb9286c73a1f88c38d69daa2"
STYLE_HEAD = "a210954eec6efa2ad3bb75177d39d1d3b953b099"
INTEGRATED_MAIN = "df499ba8643dc29225a91bd852b3561dc94f54b5"
RESTORATION_HEAD = "a4a8ba003a3b4f9f48e003bd554816af0daea54e"
APPROVAL_RESTORE_PARENT = "e0d18d0db09b5d962fd059081ba44a98c5409245"
APPROVAL_RESTORE_LEDGER = REPORTS / "stage6_approval_scope_source_restore.json"
POST_STAGE6_TRANSITION_POLICY = "managed_topic_pack_workflow"
SOURCE_FILES = ("fact_anchor.json", "logic_check.json", "model_answer.json", "topic_importance.json")
DISPOSITIONS = {
    "STYLE_ONLY", "KEEP", "SPLIT_PROPOSAL", "TECHNICAL_REVIEW",
    "RELATION_REVIEW", "DUPLICATE_CANDIDATE",
}


class PreviewError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise PreviewError(message)


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def blob_sha(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + bytes([0]) + raw).hexdigest()


def serialized(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def read_json(path: Path) -> Any:
    return json.loads(path.read_bytes())


def source_path(root: Path, relative: str) -> Path:
    path = (root / relative).resolve()
    require(path.is_relative_to(root.resolve()), f"unsafe source path: {relative}")
    return path


def anchor_index(payload: dict) -> dict[str, dict]:
    result = {}
    for anchor in payload["anchors"]:
        key = anchor.get("anchor_id") or anchor.get("id")
        require(isinstance(key, str) and bool(key) and key not in result,
                f"invalid or duplicate anchor ID: {key}")
        result[key] = anchor
    return result


def statement_field(anchor: dict) -> str:
    keys = [k for k in ("statement", "claim", "description")
            if isinstance(anchor.get(k), str) and anchor[k].strip()]
    require(bool(keys), "missing anchor statement")
    return keys[0]


def git(root: Path, *args: str) -> bytes:
    result = subprocess.run(["git", *args], cwd=root, capture_output=True)
    require(result.returncode == 0, f"Git provenance unavailable: {' '.join(args)}")
    return result.stdout


def git_blobs(root: Path, refs: list[str]) -> dict[str, bytes]:
    result = subprocess.run(
        ["git", "cat-file", "--batch"], cwd=root, capture_output=True,
        input="".join(f"{ref}\n" for ref in refs).encode("utf-8"),
    )
    require(result.returncode == 0, "cannot read Git provenance blobs")
    blobs, offset = {}, 0
    for ref in refs:
        header = result.stdout.index(b"\n", offset)
        fields = result.stdout[offset:header].split()
        require(len(fields) == 3 and fields[1] == b"blob", f"missing Git blob: {ref}")
        end = header + 1 + int(fields[2])
        raw = result.stdout[header + 1:end]
        require(blob_sha(raw).encode() == fields[0] and result.stdout[end:end + 1] == b"\n",
                f"invalid Git blob: {ref}")
        blobs[ref] = raw
        offset = end + 1
    require(offset == len(result.stdout), "unexpected Git blob output")
    return blobs


def approval_restoration_rows(root: Path) -> tuple[list[dict], dict[str, bytes]]:
    """Derive the exact generator input restoration from the two frozen trees."""
    paths = git(root, "diff", "--name-only", "-z", APPROVAL_RESTORE_PARENT, INTEGRATED_MAIN,
                "--", "rubrics/topic_packs").decode().split("\0")
    paths = sorted(path for path in paths if Path(path).name in SOURCE_FILES)
    blobs = git_blobs(root, [f"{ref}:{path}" for ref in (APPROVAL_RESTORE_PARENT, INTEGRATED_MAIN)
                            for path in paths])
    rows, restored = [], {}
    for path in paths:
        before = blobs[f"{APPROVAL_RESTORE_PARENT}:{path}"]
        after = blobs[f"{INTEGRATED_MAIN}:{path}"]
        topic = Path(path).parent.name
        old, new = json.loads(before), json.loads(after)
        require(old["topic_id"] == new["topic_id"] == topic, f"restoration topic mismatch: {path}")
        row = {"path": path, "topic_id": topic, "before_blob": blob_sha(before), "after_blob": blob_sha(after)}
        if Path(path).name == "fact_anchor.json":
            old_anchors, new_anchors = anchor_index(old), anchor_index(new)
            require(old_anchors.keys() == new_anchors.keys(), f"restoration anchor identity mismatch: {path}")
            row["changed_anchor_ids"] = sorted(aid for aid in old_anchors if old_anchors[aid] != new_anchors[aid])
        rows.append(row)
        restored[path] = after
    return rows, restored


def verified_approval_restoration(root: Path) -> dict[str, bytes]:
    path = root / APPROVAL_RESTORE_LEDGER
    if not path.exists():
        return {}
    require(not git(root, "rev-list", "-1", APPROVAL_RESTORE_PARENT, "--not", "HEAD"),
            "approval restoration parent is not integrated")
    require(not git(root, "diff", "--name-only", RESTORATION_HEAD, APPROVAL_RESTORE_PARENT,
                    "--", "rubrics/topic_packs"), "nonsequential approval restoration")
    rows, restored = approval_restoration_rows(root)
    require(read_json(path) == {
        "schema_version": "ontology_refinement.stage6.approval_scope_source_restore.v1",
        "before_commit": APPROVAL_RESTORE_PARENT,
        "restore_from": INTEGRATED_MAIN,
        "paths": rows,
    }, "approval restoration ledger does not match recorded blobs and anchor IDs")
    return restored


def reconcile_live_sources(root: Path, frozen: dict[str, bytes]) -> tuple[dict[str, bytes], list[dict]]:
    """Validate live topic pack sources after the frozen Stage-6 baseline and audit diffs."""
    live: dict[str, bytes] = {}
    transitions: list[dict] = []
    for relative, frozen_raw in sorted(frozen.items()):
        live_raw = source_path(root, relative).read_bytes()
        live_payload = json.loads(live_raw)
        topic = Path(relative).parent.name
        require(isinstance(live_payload, dict) and live_payload.get("topic_id") == topic,
                f"live topic identity mismatch: {relative}")
        if relative.endswith("/fact_anchor.json"):
            frozen_anchors = anchor_index(json.loads(frozen_raw))
            live_anchors = anchor_index(live_payload)
        if live_raw != frozen_raw:
            entry: dict[str, Any] = {
                "path": relative,
                "topic_id": topic,
                "frozen_blob_sha": blob_sha(frozen_raw),
                "live_blob_sha": blob_sha(live_raw),
            }
            if relative.endswith("/fact_anchor.json"):
                entry["changed_anchor_ids"] = sorted(
                    aid for aid in (set(frozen_anchors) | set(live_anchors))
                    if frozen_anchors.get(aid) != live_anchors.get(aid)
                )
            transitions.append(entry)
        live[relative] = live_raw
    return live, transitions


def verified_source_history(root: Path, originals: dict[str, bytes]) -> dict[str, bytes]:
    """Replay the recorded Stage 3 and 6 Git transitions in first-parent order."""
    current = originals.copy()
    require(not git(root, "rev-list", "-1", f"{RESTORATION_HEAD}", "--not", "HEAD"),
            "restoration history is not integrated")
    changes = git(root, "log", "--first-parent", "--diff-merges=first-parent", "--reverse",
                  "--format=", "--raw", "--no-abbrev", "--no-renames",
                  f"{STYLE_HEAD}..{RESTORATION_HEAD}", "--", "rubrics/topic_packs")
    transitions = []
    for line in changes.decode("utf-8").splitlines():
        if not line:
            continue
        metadata, relative = line.split("\t", 1)
        if relative in current:
            transitions.append((relative, *metadata[1:].split()))
    blobs = git_blobs(root, list(dict.fromkeys(change[4] for change in transitions)))
    for relative, old_mode, new_mode, old_blob, new_blob, status in transitions:
        previous = current[relative]
        require(status == "M" and old_mode == new_mode and blob_sha(previous) == old_blob,
                f"nonsequential source history: {relative}")
        updated = blobs[new_blob]
        if relative.endswith("/fact_anchor.json"):
            before, after = json.loads(previous), json.loads(updated)
            require(before["topic_id"] == after["topic_id"] == Path(relative).parent.name
                    and anchor_index(before).keys() == anchor_index(after).keys(),
                    f"historical anchor identity mismatch: {relative}")
        current[relative] = updated
    restored = verified_approval_restoration(root)
    require(restored.keys() <= current.keys(), "approval restoration path outside preview coverage")
    current.update(restored)
    return current


def build_topic_candidate(raw: bytes, rows: list[dict], expected_topic: str) -> tuple[dict, list[dict]]:
    """Pure transformation; every untouched field and ID must survive."""
    source = json.loads(raw)
    require(source.get("topic_id") == expected_topic, "topic identity mismatch")
    candidate = copy.deepcopy(source)
    before = anchor_index(source)
    after = anchor_index(candidate)
    row_ids = set()
    entries = []
    for row in rows:
        aid = row["anchor_id"]
        require(row["topic_id"] == expected_topic and aid in before and aid not in row_ids,
                f"invalid or duplicate proposal: {expected_topic}/{aid}")
        row_ids.add(aid)
        require(row["source_blob_sha"] == blob_sha(raw), f"stale source: {expected_topic}")
        field = statement_field(before[aid])
        require(before[aid][field] == row["before"], f"before mismatch: {aid}")
        disposition = row["disposition"]
        require(disposition in DISPOSITIONS, f"invalid disposition: {aid}")
        require(row["review_status"] == "PROPOSED_NOT_APPLIED" and row["score_effect"] == "none",
                f"invalid review authority: {aid}")
        require(isinstance(row["proposed"], str) and bool(row["proposed"].strip()),
                f"empty proposed statement: {aid}")
        changed = disposition == "STYLE_ONLY" and row["before"] != row["proposed"]
        if changed:
            after[aid][field] = row["proposed"]
        entries.append({
            "topic_id": expected_topic, "anchor_id": aid, "field": field,
            "disposition": disposition, "before": row["before"], "proposed": row["proposed"],
            "materialized_in_preview": changed,
            "state": ("EQUIVALENCE_REVIEW_REQUIRED" if disposition == "STYLE_ONLY"
                      else "KEEP_CURRENT" if disposition == "KEEP"
                      else "ADJUDICATION_REQUIRED"),
            "source_blob_sha": row["source_blob_sha"], "note": row.get("note", ""),
            "score_effect": "none",
        })
    require(row_ids == set(before), f"incomplete proposal coverage: {expected_topic}")
    # Reverse exactly the draft text edits; assert the original payload is recovered.
    reverted = copy.deepcopy(candidate)
    reverted_index = anchor_index(reverted)
    for entry in entries:
        if entry["materialized_in_preview"]:
            reverted_index[entry["anchor_id"]][entry["field"]] = entry["before"]
    require(reverted == source, f"non-statement field changed: {expected_topic}")
    return candidate, entries


def walk_exact(value: Any, sought: str, pointer: str = ""):
    """Find exact text mirrors, not substring matches or inferred semantics."""
    if isinstance(value, str):
        if value == sought:
            yield pointer or "/"
    elif isinstance(value, dict):
        for key, child in value.items():
            escaped = str(key).replace("~", "~0").replace("/", "~1")
            yield from walk_exact(child, sought, pointer + "/" + escaped)
    elif isinstance(value, list):
        for i, child in enumerate(value):
            yield from walk_exact(child, sought, pointer + "/" + str(i))


def verified_application_sources(root: Path, grouped: dict):
    """Check the Stage 2 ledgers at the application boundary and replay later edits."""
    originals = {}
    stage2 = {}
    applied = set()
    paths = [f"rubrics/topic_packs/{topic}/{name}" for topic in grouped for name in SOURCE_FILES]
    blobs = git_blobs(root, [f"{commit}:{path}" for commit in (BASELINE, STYLE_HEAD) for path in paths])
    for ledger_path in sorted((root / REPORTS).glob("applied_style_batch_*.json")):
        ledger = read_json(ledger_path)
        require(ledger["schema_version"] == "ontology_style_application.v1"
                and ledger["baseline"] == BASELINE
                and ledger["status"] == "CANONICAL_SOURCE_EDITED_ON_DRAFT_BRANCH",
                f"invalid application ledger: {ledger_path}")
        topic = ledger["topic_id"]
        require(topic in grouped, f"unknown application topic: {topic}")
        proposals = {row["anchor_id"]: row for row in grouped[topic]}
        ids = ledger["applied_anchor_ids"]
        require(len(set(ids)) == len(ids), "duplicate applied ID")
        require(all((topic, aid) not in applied for aid in ids), "duplicate applied anchor")
        require(all(proposals[aid]["disposition"] == "STYLE_ONLY" for aid in ids),
                "non-style proposal in application ledger")
        prefix = f"rubrics/topic_packs/{topic}/"
        permitted = {prefix + name for name in SOURCE_FILES}
        require(set(ledger["source_blobs"]) == permitted, "invalid application source set")
        require(not (set(ledger["source_blobs"]) & set(originals)),
                "multiple application ledgers for the same topic")
        records = defaultdict(list)
        for rec in ledger["replacements"]:
            aid, relative = rec["anchor_id"], rec["path"]
            require(aid in ids and relative in permitted, "invalid replacement identity")
            row = proposals[aid]
            require((rec["before"], rec["after"]) == (row["before"], row["proposed"])
                    and rec["before"] != rec["after"], "replacement differs from proposal")
            records[relative].append(rec)
        require({rec["anchor_id"] for rec in records[prefix + "fact_anchor.json"]} == set(ids),
                "application ledger does not cover every source statement")
        for relative, expected_blob in ledger["source_blobs"].items():
            raw = blobs[f"{BASELINE}:{relative}"]
            require(blob_sha(raw) == expected_blob, f"application baseline mismatch: {relative}")
            expected = raw
            for rec in records[relative]:
                old = json.dumps(rec["before"], ensure_ascii=False).encode("utf-8")
                new = json.dumps(rec["after"], ensure_ascii=False).encode("utf-8")
                # Some companion files embed the statement in a longer JSON string.
                if not relative.endswith("/fact_anchor.json") and expected.count(old) != rec["occurrences"]:
                    old, new = old[1:-1], new[1:-1]
                require(expected.count(old) == rec["occurrences"] > 0,
                        f"application replacement count mismatch: {relative}")
                expected = expected.replace(old, new)
            require(blobs[f"{STYLE_HEAD}:{relative}"] == expected,
                    f"unrecorded Stage 2 source change: {relative}")
            if relative.endswith("/fact_anchor.json"):
                before, after = anchor_index(json.loads(raw)), anchor_index(json.loads(expected))
                require(before.keys() == after.keys(), f"Stage 2 anchor identity mismatch: {relative}")
                for aid in ids:
                    require(after[aid][statement_field(after[aid])] == proposals[aid]["proposed"],
                            f"Stage 2 replacement targets the wrong anchor: {topic}/{aid}")
            originals[relative] = raw
            stage2[relative] = expected
        applied.update((topic, aid) for aid in ids)
    for relative in paths:
        if relative not in originals:
            originals[relative] = blobs[f"{BASELINE}:{relative}"]
            stage2[relative] = blobs[f"{STYLE_HEAD}:{relative}"]
            require(stage2[relative] == originals[relative],
                    f"unrecorded Stage 2 source change: {relative}")
    frozen = verified_source_history(root, stage2)
    live, post_stage6_transitions = reconcile_live_sources(root, frozen)
    current = set()
    for topic, rows in grouped.items():
        anchors = anchor_index(json.loads(live[f"rubrics/topic_packs/{topic}/fact_anchor.json"]))
        for row in rows:
            aid = row["anchor_id"]
            if (topic, aid) in applied and anchors[aid][statement_field(anchors[aid])] == row["proposed"]:
                current.add((topic, aid))
    return originals, applied, current, post_stage6_transitions


def build(root: Path) -> tuple[dict, dict[str, bytes]]:
    root = root.resolve()
    report_dir = root / REPORTS
    progress = read_json(report_dir / "stage2_individual_review_progress.json")
    require(progress["baseline"] == BASELINE, "unexpected baseline")
    require(progress["review_status"] == "INDIVIDUAL_PROPOSALS_COMPLETE_NOT_APPROVED",
            "incomplete or unexpected proposal status")
    names = ["stage2_3_pilot_wording_proposals.json",
             *[p.name for p in sorted(report_dir.glob("stage2_3_wording_batch_*.json"))]]
    require(set(names) == set(progress["individual_files"]), "batch inventory mismatch")
    grouped = defaultdict(list)
    counts = Counter()
    batch_hashes = {}
    for name in names:
        path = report_dir / name
        raw = path.read_bytes()
        payload = json.loads(raw)
        require(payload["baseline"] == BASELINE and payload["score_effect"] == "none",
                f"invalid proposal provenance: {name}")
        actual = Counter(row["disposition"] for row in payload["rows"])
        require(dict(actual) == payload["counts"], f"batch count mismatch: {name}")
        counts.update(actual)
        batch_hashes[name] = digest(raw)
        for row in payload["rows"]:
            grouped[row["topic_id"]].append(row)
    require(dict(counts) == progress["individual_dispositions"], "disposition mismatch")
    require(sum(counts.values()) == progress["anchors_total"] == 2096, "anchor count mismatch")
    require(len(grouped) == progress["topics_total"] == 89, "topic count mismatch")

    original_sources, historical, applied, post_stage6_transitions = verified_application_sources(root, grouped)
    registry_path = root / "grading/evidence/approved_fact_registry.json"
    registry_raw = registry_path.read_bytes()
    registry = defaultdict(list)
    for fact in json.loads(registry_raw)["facts"]:
        registry[(fact["topic_id"], fact.get("legacy_anchor_id"))].append(fact)
    outputs = {}
    manifest_topics = []
    all_entries = []
    for topic, rows in sorted(grouped.items()):
        relative = f"rubrics/topic_packs/{topic}/fact_anchor.json"
        require(all(row["source_path"] == relative for row in rows), f"source path mismatch: {topic}")
        source = source_path(root, relative)
        raw = original_sources[relative]
        # Reviewed live edits must match the explicit ledger; other source drift fails closed.
        candidate, entries = build_topic_candidate(raw, rows, topic)
        mirrors = {}
        for name in ("logic_check.json", "model_answer.json", "topic_importance.json"):
            path = source.parent / name
            if path.is_file():
                mirror_raw = original_sources[path.relative_to(root).as_posix()]
                mirrors[name] = (json.loads(mirror_raw), digest(mirror_raw))
        master = root / "master_topic_packs" / f"{topic}.json"
        master_hash = digest(master.read_bytes()) if master.is_file() else None
        for entry in entries:
            key = (topic, entry["anchor_id"])
            entry["applied_on_draft_branch"] = key in applied
            entry["historically_applied_on_draft_branch"] = key in historical
            entry["registry_refs"] = [
                {"fact_id": f["fact_id"], "review_status": f.get("review_status"),
                 "verification_status": f.get("verification_status"),
                 "verification_refs": f.get("verification_refs", [])}
                for f in registry[key]
            ]
            entry["exact_text_mirrors"] = [
                {"file": name, "pointer": pointer}
                for name, (payload, _) in mirrors.items()
                for pointer in walk_exact(payload, entry["before"])
            ]
            entry["mirror_scan_limit"] = "Exact text only; semantic mirrors and ID references require review."
        preview_path = f"topic_candidates/{topic}.json"
        preview_raw = serialized(candidate)
        outputs[preview_path] = preview_raw
        manifest_topics.append({
            "topic_id": topic, "source_path": relative,
            "source_blob_sha": blob_sha(raw), "source_sha256": digest(raw),
            "master_sha256": master_hash,
            "mirror_sha256": {k: h for k, (_, h) in mirrors.items()},
            "preview_path": preview_path, "preview_sha256": digest(preview_raw),
            "anchors": len(entries),
            "preview_text_changes": sum(e["materialized_in_preview"] for e in entries),
        })
        all_entries.extend(entries)

    # Ontology candidates stay separate from active extractor and dimension evaluator.
    concepts = read_json(report_dir / "stage4_concept_review.json")
    predicates = read_json(report_dir / "stage4_predicate_review.json")
    quantities = read_json(report_dir / "stage5_quantity_relation_proposals.json")
    for report, name, key in (
        (concepts, "engineering_concepts.json", "concepts"),
        (predicates, "canonical_predicates.json", "predicates"),
    ):
        relative = f"grading_ontology/{name}"
        current_raw = (root / relative).read_bytes()
        raw = git(root, "show", f"{BASELINE}:{relative}")
        require(report["source_blob_sha"] == blob_sha(raw), f"stale ontology: {name}")
        actual = {r["id"]: r["aliases"] for r in json.loads(raw)[key]}
        require(actual == {r["id"]: r["existing_aliases"] for r in report["rows"]},
                f"ontology identity/alias mismatch: {name}")
        integrated = git(root, "show", f"{INTEGRATED_MAIN}:{relative}")
        require(current_raw == integrated, f"unrecorded ontology change: {name}")
        current_aliases = {r["id"]: r["aliases"] for r in json.loads(integrated)[key]}
        require(current_aliases.keys() == actual.keys(), f"ontology IDs changed: {name}")
        if name == "canonical_predicates.json":
            predicate_alias_changes = [
                {"id": pid, "reviewed_aliases": aliases, "current_aliases": current_aliases[pid]}
                for pid, aliases in actual.items() if aliases != current_aliases[pid]
            ]
        else:
            require(current_raw == raw, f"stale ontology: {name}")
    for name in ("quantities", "dimensions"):
        raw = (root / "grading_ontology" / (name + ".json")).read_bytes()
        require(quantities["source_blob_shas"][name] == blob_sha(raw), f"stale ontology: {name}")
    outputs["ontology_candidates.json"] = serialized({
        "status": "UNAPPROVED_METADATA_AND_RELATION_CANDIDATES",
        "score_effect": "none", "concepts": concepts, "predicates": predicates,
        "predicate_alias_changes_since_review": predicate_alias_changes,
        "quantity_dimension_formula": quantities,
    })
    outputs["review_queue.json"] = serialized({
        "status": "UNAPPROVED", "score_effect": "none", "rows": all_entries,
    })
    manifest = {
        "schema_version": "ontology_refinement_preview.v1",
        "baseline": BASELINE, "status": "PREVIEW_ONLY_NOT_APPLIED",
        "score_effect": "none", "canonical_changes": 0,
        "topics": len(grouped), "anchors": len(all_entries),
        "live_draft_applied_anchors": len(applied),
        "historically_applied_anchors": len(historical),
        "post_stage6_transition_policy": POST_STAGE6_TRANSITION_POLICY,
        "post_stage6_source_transition_count": len(post_stage6_transitions),
        "post_stage6_source_transitions": post_stage6_transitions,
        "dispositions": dict(counts),
        "preview_text_changes": sum(e["materialized_in_preview"] for e in all_entries),
        "registry_linked_rows": sum(bool(e["registry_refs"]) for e in all_entries),
        "exact_mirror_rows": sum(bool(e["exact_text_mirrors"]) for e in all_entries),
        "registry_sha256": digest(registry_raw),
        "batch_sha256": batch_hashes, "topic_manifests": manifest_topics,
        "output_sha256": {k: digest(v) for k, v in sorted(outputs.items())},
        "limitations": [
            "Preview materialization is not technical equivalence, approval, or scoring eligibility.",
            "Existing registry evidence is provenance only; it does not independently verify new wording.",
            "This preview writes no canonical inputs; separately recorded draft edits are checked against the frozen source.",
            "Exact mirror scanning cannot establish semantic equivalence or all downstream dependencies.",
            "Use the existing managed approval, candidate and release workflow for actual application.",
        ],
    }
    return manifest, outputs


def export(root: Path, output: Path) -> dict:
    root, output = root.resolve(), output.resolve()
    require(not output.is_relative_to(root) and not root.is_relative_to(output),
            "output must be a new directory outside the repository")
    require(not output.exists(), "output directory already exists")
    manifest, outputs = build(root)
    output.mkdir(parents=True, exist_ok=False)
    for name, raw in outputs.items():
        dest = output / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
    (output / "manifest.json").write_bytes(serialized(manifest))
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="new directory outside repository; omit for read-only preflight")
    args = parser.parse_args()
    manifest = export(ROOT, args.output) if args.output else build(ROOT)[0]
    print(json.dumps({k: v for k, v in manifest.items()
                      if k not in ("topic_manifests", "batch_sha256", "output_sha256")},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
