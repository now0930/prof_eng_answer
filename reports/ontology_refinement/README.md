# Ontology refinement: audit and review candidates

Baseline: `a4dccee12f185254bb9286c73a1f88c38d69daa2` (main). This branch is non-scoring review work; no approval or canonical application is asserted.

| Stage | Current result | Remaining |
| --- | --- | --- |
| 0 | Branch and plan | None for scope setup |
| 1 | Mechanical screening: 89 topics / 2,096 unique topic+anchor identities; 1,214 flagged, 882 unflagged. All 457 historic candidate IDs located; 234 identical source blobs, 223 changed blobs. | Independent review of prose and current source text; changed blob does not prove changed statement. |
| 2 | 79 source-pinned wording candidates for 6 complete topics; 53 STYLE_ONLY candidates. | Remaining 83 topics / 2,017 anchors not individually rewritten; review equivalence and source mirrors before any canonical application. |
| 3 | Combined batches: 19 SPLIT_PROPOSAL, 6 TECHNICAL_REVIEW, 1 DUPLICATE_CANDIDATE. | Evidence and scoring-group review, remaining topics and original fact IDs. |
| 4 | All 180 concept definitions/types and 38 predicate definitions/direction proposals; 15 concept alias and 11 predicate alias collisions; 19 composite/placeholder concepts flagged. | Review definitions, contract usage, migration and regression before runtime modifications. |
| 5 | 21 dimension, 35 quantity, 6 formula relation candidates. | Engineering source review, domain semantics, expression parser and runtime tests. |
| 6 | Additive offline tests for inventory, provenance and proposal reference integrity; PR #52 converted to draft. | Full regression at final review-ready PR; no claim of full semantic/accuracy validation. |

No modified files in canonical Topic Packs, generated banks, Registry, grading ontology runtime, scoring engine or protected tests at this checkpoint. All proposals explicitly have score_effect=none and status PROPOSED_NOT_APPLIED. The screening heuristics identify review cues, not defects. An unflagged row is not an approval.

Run in a local repository checkout:
```bash
git fetch origin
git switch develop/ontology-refinement
python3 scripts/audit_ontology_refinement.py --output /tmp/ontology_refinement_audit.json
python3 -m pytest -q tests/test_ontology_refinement_screening.py tests/test_ontology_refinement_proposals.py
python3 -B scripts/release_candidate.py validate
```

Use the existing content-update approval/source-hash/validation workflow for changes to canonical data. This work does not replace existing approval or release gates. In this chat environment the public Git clone failed DNS resolution and the GitHub connector was used in bounded batches instead; runtime tests were not executed locally. No automatic merging or deployment.

## Wording review batch 02

14 thermocouple, 14 thermistor and 5 force-balance pressure transmitter anchors. Source-pinned review candidates only; all 33 rows are non-scoring. Automated checks were extended to discover subsequent batch files. No full regression was requested in this batch; GitHub may still start a draft-event workflow, whose draft guard defers the full validation steps.
