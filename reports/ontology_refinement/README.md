# Ontology refinement: audit and review candidates

Latest continuation (2026-12-01): [source corrections, protected-source restoration and actual validation](stage3_continuation_checkpoint_20261201.md). Twenty-three reviewed source replacements remain applied; Topic release validation and 391 Registry tests pass. Direct-source review and final full regression are still in progress.

Latest status (2026-11-30): [Stage 3 execution and remaining exit gates](stage3_execution_20261130.md). All 216 split/technical candidates and five duplicates have review recommendations; 23 HOLDs remain, with no canonical application or Stage 3 exit approval. The historical sections below describe their own checkpoints.

Baseline: `a4dccee12f185254bb9286c73a1f88c38d69daa2` (main). This branch is non-scoring review work; no approval or canonical application is asserted.

| Stage | Current result | Remaining |
| --- | --- | --- |
| 0 | Branch and plan | None for scope setup |
| 1 | Mechanical screening: 89 topics / 2,096 unique topic+anchor identities; 1,214 flagged, 882 unflagged. All 457 historic candidate IDs located; 234 identical source blobs, 223 changed blobs. | Independent review of prose and current source text; changed blob does not prove changed statement. |
| 2 | Individual wording proposals complete: 89/89 topics, 2,096/2,096 anchors. | Review equivalence, technical evidence and source mirrors before canonical application. |
| 3 | Individual batches: 1,702 STYLE_ONLY, 77 SPLIT_PROPOSAL, 139 TECHNICAL_REVIEW, 5 DUPLICATE_CANDIDATE, 111 RELATION_REVIEW and 62 KEEP. | Technical adjudication, atomic decomposition, ownership and scoring-group preservation remain. |
| 4 | All 180 concept definitions/types and 38 predicate definitions/direction proposals; 15 concept alias and 11 predicate alias collisions; 19 composite/placeholder concepts flagged. | Review definitions, contract usage, migration and regression before runtime modifications. |
| 5 | 21 dimension, 35 quantity, 6 formula relation candidates. | Engineering source review, domain semantics, expression parser and runtime tests. |
| 6 | Additive offline tests include full individual coverage, exact source text and frozen-baseline blob checks; PR #52 is draft. | Run full regression at the final review-ready PR. No test execution or canonical approval asserted. |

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

## First-pass checkpoint (batches 03–05 and lexical drafts)

- Batch 03: 36 anchors, pressure sensors, manifolds and displacer level.
- Batch 04: 56 anchors, differential-pressure and radar level.
- Batch 05: 66 anchors, ultrasonic, temperature error, open-channel, passive sensor and LVDT/RVDT.
- Combined individual candidates: 237, all with original and proposed wording and source blob identity. No canonical application.
- Seven lexical draft batches: 1,859 remaining anchors; 313 candidate substitutions, 1,546 unchanged. A lexical substitution is not a technical equivalence verdict and an unchanged row is not KEEP approval. For example redundancy may mean redundancy generally rather than duplication. Review Korean particles and context before use.
- stage2_first_pass_summary.json reconciles all 89 topics, 2,096 identities and source blobs. Added reproducibility and unique coverage checks to the existing additive test file. Tests have not been executed in this chat. Do not use the first-pass coverage as a completed individual technical review.
- PR #52 remains draft. No request for another full regression; draft events may trigger a workflow whose draft guard stops before the suite. The final review-ready PR is the planned full offline regression point.

## Individual review progress (batches 06–21)

- Added 1,051 individual proposals across 46 additional topics, including control theory, sensor principles, process control, control valves, functional safety, control logic and hardware lifecycle.
- Cumulative coverage: 62/89 topics, 1,288/2,096 anchors; 27 topics and 808 anchors remain. See `stage2_individual_review_progress.json` for the remaining topic inventory and source hashes.
- The original first-pass summary remains an immutable checkpoint. Later individual proposals supersede lexical-draft candidates for the corresponding anchors for review purposes only.
- Proposal classifications do not constitute technical verification or authorization for scoring. No canonical application, full regression, or release performed. PR #52 remains draft; final full regression is deferred until the review-ready PR.

## Individual review checkpoint (batches 22–25)

- Reconciled batches 22–24 (195 rows) already present on the branch and added batch 25 (27 quantum computing / emerging technology rows).
- Batch 25: 23 STYLE_ONLY, 2 TECHNICAL_REVIEW (measurement, entanglement), 2 RELATION_REVIEW (topic boundaries).
- Cumulative: 70/89 topics, 1,510/2,096 anchors; 19 topics / 586 anchors remain. See `stage2_individual_review_progress.json`.
- Next pending topic: hazardous-area explosion protection / intrinsic safety (22 anchors). All changes remain review proposals; canonical grading data unchanged. Full regression deferred to final review-ready PR.

## Individual review checkpoint (batch 26)

- Reviewed all 22 hazardous-area explosion protection and intrinsic-safety anchors against the original Topic Pack and Topic sheet.
- 19 STYLE_ONLY, 2 SPLIT_PROPOSAL (Ex m/Ex t and certificate/control drawing/installation conditions), 1 TECHNICAL_REVIEW (Ex p configuration-specific requirements).
- Cumulative: 71/89 topics and 1,532/2,096 anchors; 18 topics / 564 anchors remain. See `stage2_individual_review_progress.json`.
- Next pending topic: hazardous environments in rail, power and building systems (26 anchors). No canonical changes, independent standards verification or full regression execution in this batch.

## Individual review checkpoint (batch 27)

- Reviewed all 26 rail/power/building hazardous-environment anchors against the original Topic Pack and Topic sheet.
- 23 STYLE_ONLY, 1 SPLIT_PROPOSAL (permissive/interlock/trip), 1 TECHNICAL_REVIEW (power shutdown auxiliary functions and decay-heat scope), 1 RELATION_REVIEW (topic ownership metadata).
- Cumulative: 72/89 topics and 1,558/2,096 anchors; 17 topics / 538 anchors remain. See `stage2_individual_review_progress.json`.
- Next pending topic: Historian/MES/IT-OT integration (29 anchors). No canonical changes, independent technical source verification or full regression execution in this batch.

## Complete individual wording checkpoint (batches 28–35)

All 17 remaining topics and 538 anchors now have individual source-pinned wording proposals. The cumulative reconciliation records 89 topics and 2,096 unique topic/anchor rows with zero pending. The current classification is 1,702 STYLE_ONLY, 77 SPLIT_PROPOSAL, 139 TECHNICAL_REVIEW, 5 DUPLICATE_CANDIDATE, 111 RELATION_REVIEW and 62 KEEP.

The earlier automatic lexical draft and first-pass report are retained as historical artifacts, not competing authoritative proposals. The individual files are the review queue. The full inventory test now checks all proposal IDs, exact baseline statements, baseline Git blob hashes and counts, and reads immutable baseline objects via git show so future legitimate edits do not invalidate the historical evidence. It requires the baseline commit to be present (full history checkout). The test has been added but not executed here.

Completion of individual proposal authoring is not completion of technical verification or canonical ontology migration. No source approval, generated-bank regeneration, scoring contract changes, merge, deployment or full regression pass is asserted. STYLE_ONLY is a proposed classification, not an automatic equivalence verdict. Existing source-specific review, source hash, approval and release rules remain in force. The 332 non-style/non-KEEP candidates require specific split, source, relation or duplicate resolution. The 1,702 style candidates require equivalence checks before managed application. The 62 KEEP candidates preserve current content, subject to existing source/score eligibility. PR #52 remains draft until the actual migration is ready for final regression.

## Migration preview and execution boundary

`python3 -B scripts/stage_ontology_refinement.py` runs a read-only preflight across all 35 batches, 89 Topic Packs and 2,096 original Anchor identities. `python3 -B scripts/stage_ontology_refinement.py --output /tmp/ontology-refinement-preview` exports a new directory outside the repository, with 89 draft Topic payloads, an ontology candidate catalog, an exact-ID review queue and a SHA-256 manifest. The output directory must not already exist. Only STYLE_ONLY statement candidates are materialized in the draft Topic copies; the 332 split/technical/relation/duplicate cases are not changed in those copies, and 62 KEEP rows preserve their original statements. The tool verifies exact live source blob, before text and every other field by reverse transformation; it links existing Registry evidence and exact text mirrors in model/logic/importance sources without treating those links as technical approval. No scoring file, generated bank, approved Registry, Topic source or Master is written. It is deliberately not an apply command.

The additive pytest checks validate the complete preview and fail-closed behavior. PR validation of this review-tool deliverable can be requested once, after the proposal and tooling commits. A green result validates the unchanged production baseline and the new offline tools, NOT a canonical content migration. A later canonical migration still requires source-specific equivalence/adjudication, managed approval/application, mirror and generated-bank regeneration, and its own release validation. Do not merge or deploy solely on preview success.

## Engineering knowledge consolidation checkpoint — 2026-11-29

This checkpoint supersedes earlier statements that canonical source files are untouched: the applied_style_batch_01–75 logs record draft-branch source edits, and generated banks still require regeneration after managed approval. PR #52 remains Draft; the historical baseline and earlier proposal checkpoints are preserved. The working direction is engineering knowledge consolidation, not grading-algorithm or Claim Extractor changes.

- First source review: [4–20 mA review ledger](knowledge_source_review_4_20ma_20261129.json), commit `dc5968e0121b238b988e941985ec9ae9b3b07306`. All 10 exact anchor IDs reviewed against retrieved Kuphaldt chapter 13 passages, including seven wording edits; five retain-wording candidates, two scope reviews, one source-detail hold, two revision proposals. Non-statement fields in the sampled pack match the frozen baseline.
- The ledger separates source support from candidate wording disposition, scope conditions and conceptual machine relations. None are approved, registered as machine facts, or admitted to scoring. Standards/manufacturer-specific claims remain pending where evidence is incomplete.
- Next review units: prioritize source-backed condition boundaries (including RRF scenario/time basis), then resolve concept/predicate alias and direction conflicts before contract migration. Preserve existing Fact IDs, scoring groups, holds, and approval gates. No automatic approval/hash refresh or direct generated-file edits.
- No runtime test or independent expert validation performed for this checkpoint; the original merge/release blockers remain. Do not mark technical review complete or merge this PR on the basis of this checkpoint.

## Source revalidation reconciliation — 2026-11-30

The branch is `develop/ontology-refinement` (there is no `develop` branch). At input commit `2023c2418abc35601954def83e050d784ed932ce`, the Batch 06/07 ledgers contain 558 unique judgments against the original 1,644-item queue. The historical remaining-300 queue is an intermediate checkpoint, not the current remaining-work list.

Run `python3 scripts/reconcile_source_revalidation.py --output /tmp/source-revalidation-progress.json` to reproduce the current queue reconciliation. The committed `source_revalidation_progress.json` lists 1,086 pending identities. Counts: 294 SUPPORTED_WITH_SCOPE, 162 PARTIALLY_SUPPORTED, 97 DERIVED_WITH_SCOPE, 5 UNVERIFIED. All 558 ledger statements match the current Topic source text. Recorded judgments are not independent source verification, approval or scoring admission; partial, derived and unverified rows still need their stated follow-up. Earlier source-review formats are outside this queue reconciliation's scope.

The reconciliation rejects duplicate/unknown IDs, changed statements, inconsistent counts, scoring-effect/approval changes and missing support locators (historical Drive locators are supported; UNVERIFIED may have no recovered locator). Seven additive tests cover the live ledger and synthetic failure cases. No canonical data, approval hashes, generated banks or grading contracts are changed by this continuation.

Validation and merge blockers are recorded in `continuation_validation_20261130.md`. PR #52 stays Draft. Its earlier description of untouched canonical sources and 2,050 remaining proposals is obsolete; the existing draft-branch source edits and managed approval/regeneration work remain unresolved.
