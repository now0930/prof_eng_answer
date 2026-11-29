#!/usr/bin/env python3
"""Read-only screening of anchor prose and ontology contract integrity.

Screening flags are review candidates, not verdicts, source approval or score
admission. Run on a checkout; use --output outside the tracked runtime banks.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCOPE_CUE = re.compile(r"하며|하고|이며|이고|이면서|하는 동시에|반면|뿐만 아니라|다만|그러나")
INSTRUCTION = re.compile(r"설명한다|제시한다|구분해야|평가한다|다룬다|언급한다|답안|채점|Topic\s*\d", re.I)
MIXED = re.compile(r"[A-Za-z]{4,}(?:\s+[A-Za-z]{3,})+")
SENTENCE = re.compile(r"(?<=[.!?。])\s+(?=[가-힣A-Z])|\n+")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def norm(text):
    return " ".join(unicodedata.normalize("NFKC", text).split())


def statement(anchor):
    return next((anchor[k] for k in ("statement", "claim", "description")
                 if isinstance(anchor.get(k), str) and anchor[k].strip()), "")


def prose_flags(anchor):
    text = statement(anchor)
    flags = []
    if not text:
        flags.append("MISSING_STATEMENT")
    if len([s for s in SENTENCE.split(text) if s.strip()]) > 1:
        flags.append("MULTI_SENTENCE")
    if SCOPE_CUE.search(text):
        flags.append("COMPOUND_OR_SCOPE_CUE")
    if len(text) >= 150:
        flags.append("LONG_STATEMENT")
    if INSTRUCTION.search(text):
        flags.append("INSTRUCTION_OR_BOUNDARY_CUE")
    if MIXED.search(text) and re.search(r"[가-힣]", text):
        flags.append("MIXED_LANGUAGE_CUE")
    mirrors = {norm(anchor[k]) for k in ("statement", "claim", "description")
               if isinstance(anchor.get(k), str) and anchor[k].strip()}
    if len(mirrors) > 1:
        flags.append("MIRROR_DIFFERENCE")
    return flags


def audit(root):
    root = Path(root)
    ontology = root / "grading_ontology"
    concepts = read_json(ontology / "engineering_concepts.json")["concepts"]
    predicates = read_json(ontology / "canonical_predicates.json")["predicates"]
    quantities = read_json(ontology / "quantities.json")["quantities"]
    concept_ids = {x["id"] for x in concepts}
    quantity_ids = {x["id"] for x in quantities}
    predicate_ids = {x["id"] for x in predicates}
    history = defaultdict(list)
    for path in sorted((root / "reports/fact_atomicity_triage").glob("batch_*.json")):
        for row in read_json(path)["entries"]:
            history[(row["topic_id"], row["anchor_id"])].append(row)
    rows, topics, relation_issues = [], [], []
    seen = set()
    duplicates = defaultdict(list)
    pack_root = root / "rubrics/topic_packs"
    for path in sorted(pack_root.glob("*/fact_anchor.json")):
        topic = path.parent.name
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        payload = read_json(path)
        anchors = payload["anchors"]
        logic = read_json(path.parent / "logic_check.json")
        contract = logic.get("machine_contract")
        facts = contract.get("facts", []) if isinstance(contract, dict) else []
        topics.append({"topic_id": topic, "anchor_count": len(anchors),
                       "machine_contract_present": isinstance(contract, dict),
                       "canonical_fact_count": len(facts), "source_sha256": digest})
        for index, anchor in enumerate(anchors):
            aid = anchor.get("anchor_id") or anchor.get("id")
            key = (topic, aid)
            text = statement(anchor)
            flags = prose_flags(anchor)
            if not aid or key in seen:
                flags.append("IDENTITY_REVIEW")
            seen.add(key)
            old = history.get(key, [])
            state = ("MATCH_TEXT" if any(x.get("statement") == text for x in old)
                     else "CHANGED_TEXT" if old else "NOT_IN_HISTORICAL_QUEUE")
            if old:
                flags.append("HISTORICAL_CANDIDATE")
            if state == "CHANGED_TEXT":
                flags.append("HISTORICAL_RECHECK")
            row = {"topic_id": topic, "anchor_id": aid, "source_index": index,
                   "source_sha256": digest, "statement": text, "flags": flags,
                   "historical": state, "review_status": "UNREVIEWED",
                   "score_effect": "none"}
            rows.append(row)
            if text:
                duplicates[norm(text)].append(row)
        for fact in facts:
            missing = []
            if fact.get("predicate") not in predicate_ids:
                missing.append("predicate")
            for field in ("subject", "object"):
                if fact.get(field) not in concept_ids | quantity_ids:
                    missing.append(field)
            for value in fact.get("conditions", []):
                if value not in concept_ids | quantity_ids:
                    missing.append("condition:" + value)
            if missing:
                relation_issues.append({"topic_id": topic, "fact_id": fact.get("fact_id"),
                                        "unresolved_global_refs": missing})
    for group in duplicates.values():
        if len(group) > 1:
            for row in group:
                row["flags"].append("EXACT_TEXT_DUPLICATE_CANDIDATE")
    alias_owners = defaultdict(set)
    for row in predicates:
        for alias in row.get("aliases", []):
            alias_owners[norm(alias).casefold()].add(row["id"])
    collisions = [{"alias": alias, "predicate_ids": sorted(ids)}
                  for alias, ids in sorted(alias_owners.items()) if len(ids) > 1]
    counts = Counter(flag for row in rows for flag in row["flags"])
    manifest = read_json(root / "rubrics/generated/topic_pack_manifest.generated.json")
    return {"schema_version": "ontology_refinement_screening.v1",
            "review_status": "UNREVIEWED", "score_effect": "none",
            "summary": {"manifest_topics": manifest["topic_count"],
                        "topic_files": len(topics), "anchors": len(rows),
                        "unique_anchor_identities": len(seen),
                        "machine_contract_topics": sum(t["machine_contract_present"] for t in topics),
                        "canonical_facts": sum(t["canonical_fact_count"] for t in topics),
                        "historical_rows": sum(map(len, history.values())),
                        "historical_unique_ids": len(history),
                        "historical_matched": sum(r["historical"] == "MATCH_TEXT" for r in rows),
                        "historical_changed": sum(r["historical"] == "CHANGED_TEXT" for r in rows),
                        "historical_missing_ids": len(set(history) - seen),
                        "flagged_anchors": sum(bool(r["flags"]) for r in rows),
                        "flags": dict(sorted(counts.items())),
                        "unresolved_global_ref_candidates": len(relation_issues),
                        "predicate_alias_collision_candidates": len(collisions)},
            "topics": topics, "rows": rows, "relation_review_candidates": relation_issues,
            "predicate_alias_collision_candidates": collisions}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = audit(args.root)
    if args.output:
        output = args.output.resolve()
        runtime_roots = (args.root / "rubrics", args.root / "grading_ontology",
                         args.root / "master_topic_packs", args.root / "grading")
        if any(output.is_relative_to(p.resolve()) for p in runtime_roots):
            parser.error("output cannot overwrite runtime data")
        if output.exists():
            parser.error("refusing to overwrite an existing file")
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report["summary"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
