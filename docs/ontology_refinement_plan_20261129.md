# Engineering ontology refinement — staged plan and pilot review

2026-12-01 continuation: [current source/application/validation evidence](../reports/ontology_refinement/stage3_continuation_checkpoint_20261201.md). Stage 3 is in progress, with 23 reviewed source replacements applied, protected-source/approval consistency restored and Topic release validation plus 391 Registry tests passing. Historical status entries below describe earlier checkpoints.

Latest position (2026-11-30): Stage 3 individual adjudication is complete for 216 split/technical candidates plus five duplicate candidates; 23 HOLD recommendations and managed approval/application/validation prevent formal exit. See [current execution evidence](../reports/ontology_refinement/stage3_execution_20261130.md) and [identity reconciliation](../reports/ontology_refinement/stage3_adjudication_progress.json). Earlier status statements below are historical.

Baseline: main@a4dccee12f185254bb9286c73a1f88c38d69daa2
Status: REVIEW_ONLY / NOT_APPROVED / score_effect=none / score_admission=DISABLED.

## Objective
사람이 기술사 답안으로 활용할 수 있는 자연스러운 기술 문장과 기계가 판정할 수 있는 의미 관계를 같은 검증된 사실에 연결한다. 기존 승인 상태, 배점, fatal 판정, generated bank 및 Master/Registry의 정본 관계를 보존한다.

## Baseline and reuse
- 89 topics (generated manifest); 180 concepts, 38 predicates, 17 invariants, 8 fatal taxonomy entries, 4 quantities, 2 dimensions, 7 comparison relations.
- Existing reports/fact_atomicity_triage/batch_01.json through batch_07.json: historical 457 candidate queue, not 457 verified defects. Source baseline 30b13262; re-match by topic_id, anchor_id and current source text/blob before reuse.
- Existing audit/fact-atomicity-review-19-20261124: 20 reviewed rows, 15 KEEP/5 REVISE proposed, not approved. Its source-order caveat prohibits adding these to prior claimed review counts without identity reconciliation.
- Existing Issue #40/canonical claim work and Aider/Inkling development remain independent; compare their changes before any shared schema/extractor edit.
- No blanket approval, no automatic promotion of blocked/unverified facts.

## Stages and gates
| Stage | Deliverable | Exit gate |
|---|---|---|
| 0 | branch, baseline, plan and pilot proposals | source identities recorded; no runtime changes |
| 1 | full topic/anchor inventory and linguistic quality ledger | unique topic+anchor IDs, current source hashes, counts reconciled; historical audit deduplicated |
| 2 | expression-only revisions | technical equivalence reviewed; conditions, polarity, quantifiers, IDs, evidence and score policy unchanged; regenerated projections and regression |
| 3 | atomicity and content revisions | independent source review; original anchor to replacement mapping; no double counting; preserve holds and explicit approval requirements |
| 4 | concept/predicate definitions, directions, domain/range and alias distinctions | compatibility/migration plan; reference integrity; positive/negative/conditional and paraphrase tests |
| 5 | relation-to-anchor traceability, quantity/dimension expansion | source-backed coverage; no silent scoring admission; tests for false positives and unresolved extraction |
| 6 | integration and release review | existing release gate, full regression, baseline comparison and reviewable PR; no automatic merge |

## Review policy
Classify each row KEEP, STYLE_ONLY, SPLIT_PROPOSAL, TECHNICAL_REVIEW, RELATION_REVIEW, DUPLICATE_CANDIDATE or HOLD; multiple flags allowed, one final disposition. Record original, proposed, rationale, conditions, source locator, old/new IDs, score impact, evidence/approval status and test result. Heuristics are triage only. Do not split a condition from its claim or force every multi-sentence anchor into separate scoring units. Natural Korean, consistent technical terms, no unnecessary translation-style wording. Separate study-facing statements from reviewer instructions. Existing claim, statement, description, accepted explanations and expected fields may serve different consumers: inspect usage and synchronize only where they are intended to be equivalent. Do not edit generated outputs directly.

## Pilot proposals (not applied)
| Topic / anchor | Current source text | Suggested wording | Disposition |
|---|---|---|---|
| rtd_temperature_sensor_principle_pt100_wiring_compensation / rtd_metal_resistance_temperature_principle | RTD는 R=ρl/A에서 금속 비저항 ρ가 온도에 따라 변하는 성질을 주된 변환원리로 이용하며, 백금은 안정성·재현성·내식성이 우수하여 널리 사용된다. | RTD는 금속의 비저항이 온도에 따라 변하는 성질을 주된 측정원리로 이용한다(R=ρl/A). / 백금은 안정성, 재현성 및 내식성이 우수하여 RTD 감온소자로 널리 사용된다. | SPLIT_PROPOSAL; retain formula and source scope; preserve original scoring group. |
| flow_measurement_meter_principles_velocity_selection / flow_dp_primary_element_conditions | 차압식 primary element는 유동 수축·속도 변화에 따른 차압을 유량과 연결하며, 환산은 유체·유동·기하 및 적용 보정조건에 의존한다. | 차압식 유량계의 1차 요소는 유동 수축과 유속 변화에 따른 차압을 발생시킨다. 유량 환산에는 유체 물성, 유동 조건, 1차 요소의 형상 및 적용 보정조건을 고려한다. | STYLE_ONLY candidate; check equivalence and preserve expected conditions; no approval yet. |
| flow_measurement_meter_principles_velocity_selection / flow_pitot_local_velocity | 피토관은 정압과 정체압의 차이를 이용해 해당 위치의 유속을 추정하며, 단일 지점 측정값은 자동으로 단면 평균유속이 되지 않는다. | 피토관은 정체압과 정압의 차이로 측정 위치의 국소 유속을 추정한다. 단일 지점의 국소 유속을 별도의 근거 없이 단면 평균유속으로 간주할 수 없다. | STYLE_ONLY candidate; preserve distinction and assumptions. |
| sil_target_determination_risk_reduction_and_lifecycle / sis_sif_sil_scope | SIS는 하나 이상의 SIF로 구성되고 SIL은 특정 위험 시나리오를 담당하는 개별 SIF에 요구되는 안전무결성 수준이다. SIL을 SIS 전체나 인증 부품 하나의 절대 안전등급으로 취급하지 않는다. | SIS는 하나 이상의 SIF로 구성된다. 목표 SIL은 특정 위험 시나리오에 대응하는 개별 SIF에 요구되는 안전무결성 수준이다. SIS 전체 또는 개별 인증 부품의 등급만으로 SIF의 SIL을 판단할 수 없다. | TECHNICAL_REVIEW/SPLIT_PROPOSAL; target/achieved and certificate scope require explicit review. |

## Ontology pilot review
- equivalent_to aliases include 이다 and 아니; distinguish definition, equality, negation and correction context.
- measured_by direction for pitot_tube → total_static_pressure_difference is ambiguous; propose an explicit active predicate measures, after migration and regression review.
- validation concept aliases include generic 확인; distinguish verification from validation and preserve context.
- Current topic_machine_contract validator checks identifier syntax and internal references; audit global concept/predicate reference integrity and condition semantics before modifying.
- Current extractor uses alias and regex patterns, bounded subject inheritance, negation and conditions. Do not change aliases or IDs without tests.

## Current limitation
Static source review only; no repository runtime, regression or source approval performed. No canonical or scoring data edited. Stage 1 inventory is next; do not mark stages 1–6 complete.
