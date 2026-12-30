# Topic Sheet: reliability_block_diagram_importance_analysis_redundancy_design

## 1. 메타정보
- Topic ID: `reliability_block_diagram_importance_analysis_redundancy_design`
- Title: 신뢰성 블록도(RBD) 작성절차, 부품 중요도 분석 및 중복설계 적용방안
- Question Type: `IMPLEMENTATION_EVALUATION`
- Difficulty: `DESIGN_EVALUATION`
- Importance: `HIGH`
- Primary Sources:
  - IEC 61078, *Reliability block diagrams* (RBD success logic, construction procedure, series/parallel/k-out-of-n evaluation, importance analysis)
  - Marvin Rausand & Arnljot Høyland, *System Reliability Theory: Models, Statistical Methods, and Applications* (Component importance measures: Birnbaum, Criticality, Fussell-Vesely, RAW/RRW; redundancy & standby models)
  - IEC 60812, *Failure modes and effects analysis (FMEA and FMECA)* (FMEA inductive role & Function/Failure Mode/Effect/Cause separation)
  - IEC 61025, *Fault tree analysis (FTA)* (FTA deductive failure logic & multi-path AND/OR gates)
  - IEC 61508-6 / IEC 61511-1 (*Functional safety*, Voting safety-vs-availability trade-off, CCF/β-factor, diagnostics & proof-test verification boundary)
  - NASA, *Fault Tree Handbook with Aerospace Applications* / *System Reliability Engineering* (RBD vs FTA duality & boundary)

## 2. 기존 Topic 경계 및 중복 방지
- `functional_safety_reliability_modeling_fta_markov_rbd_ccf_pfd_pfh`: SIS/SIF 정량 신뢰도 모델링(RBD·FTA·Markov 비교, PFDavg/PFH와 demand mode, Voting Architecture, β-factor, Proof Test/Diagnostic Coverage)을 소유한다. 본 Topic은 `routing_aliases`에 단독 `"RBD"`, `"FTA"`, `"Markov"`, `"PFDavg"`, `"PFH"`, `"1oo1 1oo2 2oo2 2oo3"`를 두지 않아 기존 정량 모델링 문항군을 가로채지 않는다.
- `instrumentation_fmea_fta_failure_analysis_procedure_application_differences`: FMEA와 FTA의 수행절차 및 활용상 차이점을 소유한다. 본 Topic은 `routing_aliases`에 단독 `"FMEA"`, `"FMEA와 FTA"`, `"고장모드 영향분석"`을 두지 않는다.
- `plc_dcs_scada_remote_io_architecture_redundancy_availability_reliability`: PLC·DCS·SCADA·Remote I/O 플랫폼 이중화, Bumpless Transfer 및 RAM/MTBF/MTTR을 소유한다. 본 Topic은 `routing_aliases`에 `"PLC DCS 이중화"` 또는 `"MTBF MTTR"`을 두지 않는다.
- `hipps_overpressure_protection_relief_system_2oo3_1oo2_architecture` 및 `hazop_lopa_ipl_risk_reduction_sil_target_allocation`: HIPPS 과압보호 및 HAZOP/LOPA/IPL 소유권을 유지한다.
- 본 Topic(`reliability_block_diagram_importance_analysis_redundancy_design`)은 **RBD 작성절차, 부품 중요도 분석 및 중복설계 적용방안 문항군**으로서, **① RBD 성공 논리 정의 및 작성 절차(경계·블록 분할·직병렬/k-out-of-n 연결·수식·검증)**, **② 신뢰성공학 4대 기법(FMEA·FTA·RBD·중요도 분석)의 출발 질문과 논리 방향 구분**, **③ 계장 루프의 기능·신호 형식(4–20 mA)·고장 형태·원인·국부/시스템 영향 구분**, **④ 부품 중요도 분석 지표(Birnbaum·Criticality·Fussell-Vesely·RAW/RRW) 및 직렬/복합 구조 해석**, **⑤ 단일 신뢰도 수치가 아닌 종합 개선 우선순위 판단 기준**, **⑥ 근거 우선(왜→무엇을→어떻게) 중복설계 및 Voting 구조 선정 상충관계**, **⑦ 공통원인고장(CCF)·단일고장점(SPOF) 한계와 종합 검증 경계**를 소유한다.
- 주의: 본 Topic의 `fact_anchor.json` `keywords`/`core_terms`에는 `grading_ontology/engineering_concepts.json`의 기존 alias와 정확히 일치하는 용어를 두지 않아 온톨로지 소유권 충돌을 방지한다. 또한 개인 학습·시험 이력이나 자기점검 체크리스트를 정본 Fact Anchor에 혼합하지 않는다.

## 3. Fact Anchors (RIR-01 ~ RIR-07)
1. `rir_01_rbd_success_logic_and_construction_procedure` (RIR-01): RBD(Reliability Block Diagram, 신뢰성 블록도)는 시스템이 기능을 성공적으로 수행하기 위한 구성요소와 성공 경로(Success Path)를 블록 연결로 표현하는 성공 논리 모델이며 물리 배선도·계통도와 다르다. 작성 절차는 ① 시스템 경계·요구 기능·운전조건 및 성공/고장 기준 정의, ② 독립 분석 가능한 기능 블록 분할, ③ 직렬·병렬·k-out-of-n 등 기능적 성공 경로 연결 모델링, ④ 구성품 신뢰도 데이터와 독립성·수리·CCF 가정을 반영한 시스템 신뢰도 계산(상호 독립 가정 시 직렬 R_s = ∏R_i, 능동 병렬 R_p = 1 - ∏(1-R_i)) 및 모델 검증 순으로 수행한다.
2. `rir_02_rbd_vs_fta_fmea_role_and_direction` (RIR-02): 신뢰성공학 4대 핵심 기법은 출발 질문과 논리 방향이 다르므로 동일 도식으로 혼동하지 않는다. FMEA는 "무엇이 고장날 수 있는가?"에서 출발하는 귀납적(Bottom-Up) 분석(기능→고장형태→영향→원인), FTA는 "왜 시스템 실패가 발생하는가?"에서 출발하는 연역적(Top-Down) 실패 논리 분석(Top Event 아래 AND/OR 게이트로 다수 원인 경로·조합 전개), RBD는 "어떻게 해야 시스템이 성공하는가?"를 표현하는 성공 논리 모델(정적 이진 가정하에서 FTA와 논리적 쌍대 변환이 가능하나 같은 그림으로 취급하지 않음), 부품 중요도 분석은 "어떤 부품을 우선 개선해야 하는가?"를 정량 평가해 개선 우선순위를 결정하는 기법이다.
3. `rir_03_function_mode_cause_effect_separation` (RIR-03): 계장·제어 신뢰성 분석에서는 기능(Function), 신호 형식/출력 범위(예: 4–20 mA), 고장 형태(Failure Mode), 고장 원인(Cause), 국부 영향(Local Effect), 시스템 영향(System Effect)을 한 문장에 섞지 않고 분석 경계에 따라 구분한다. 압력 계측 사례에서 기능은 압력 측정 및 전송이고 4–20 mA는 신호 형식이며, 출력 고정·편향·드리프트·단절 등이 고장 형태, 도압관(impulse line) 막힘은 측정 루프 수준의 원인, 압력 오지시(고지시 등)는 국부 영향, 압축기 트립 등 공정 정지는 상위 시스템 영향에 해당한다(도압관 막힘 시 오차 방향은 막힘 위치와 공정조건에 따라 달라지므로 단일 방향으로 무조건 단정하지 않는다).
4. `rir_04_component_importance_measures_and_metrics` (RIR-04): 부품 중요도 분석(Component Importance Analysis)은 각 구성품의 신뢰도 변화나 고장이 시스템 전체 신뢰도에 미치는 민감도와 기여도를 정량 평가하는 기법이다. 대표 지표로 Birnbaum 중요도(I_B(i) = ∂R_s/∂R_i = R_s(1_i) - R_s(0_i)), Criticality 중요도(I_CR(i) = I_B(i)·(1 - R_i)/(1 - R_s)), Fussell-Vesely 중요도(I_FV, 부품 포함 최소절단집합의 시스템 고장 기여 비율), RAW(고장 시 위험 증가 배수)/RRW(완전 신뢰 시 위험 감소 배수)를 활용한다. 단순 직렬계(R_s = ∏R_j)에서는 I_B(i) = R_s/R_i이므로 신뢰도가 가장 낮은 부품(예: PT 0.99, PLC 0.60, Relay 0.99, Valve 0.99에서 PLC)의 중요도가 가장 크지만, 병렬·복합 구조에서는 중복 경로 부품보다 직렬 단일고장점(SPOF)의 중요도가 더 높을 수 있어 RBD 구조와 지표를 함께 계산해야 한다.
5. `rir_05_improvement_priority_holistic_criteria` (RIR-05): 실제 신뢰도 개선 우선순위는 단일 부품의 신뢰도 수치나 하나의 중요도 지표만으로 기계적으로 확정하지 않는다. 시스템 구성(RBD 직렬·병렬 구조 및 단일고장점 여부), 고장 영향의 심각도(안전·설비정지·환경), 정량 중요도 지표(Birnbaum·Criticality·FV·RAW/RRW), 공통원인고장(CCF) 취약성, 그리고 개선 가능성·비용·공간·유지보수성 등 공학적 제약을 종합적으로 비교해 우선 개선 대상을 결정한다.
6. `rir_06_evidence_based_redundancy_and_voting_selection` (RIR-06): 중복설계는 "왜(중요도 분석을 통한 취약 구성품·SPOF 식별 및 개선 필요성) → 무엇을(중복 대상 부품·계층 선정) → 어떻게(중복 방식 및 Voting 구조 선정)"의 근거 우선 순서로 전개한다. 능동 병렬, 대기 중복(Cold/Warm/Hot Standby 및 절체 스위치 신뢰도 고려), k-out-of-n Voting(1oo2·2oo2·2oo3 등) 중 구조에 따라 안전성(위험고장 억제)과 가용성(불필요한 트립 Spurious Trip 억제) 간 상충이 존재한다(1oo2는 안전성에 유리하나 불필요 트립 증가, 2oo2는 가용성에 유리하나 단일 위험고장 시 보호 불가, 2oo3은 안전성과 가용성 균형에 유리하나 비용·복잡도 증가). 따라서 1oo2 등 특정 Voting 구조가 항상 최선이 아니며 고장 시 안전측 동작(Fail-Safe), 불필요 트립 허용도, 요구 신뢰도·가용도, 비용·정비 조건에 맞춰 선정한다.
7. `rir_07_redundancy_limits_ccf_and_verification_boundary` (RIR-07): 병렬·중복설계의 이론적 신뢰도 향상은 채널 간 고장 독립성 가정에 의존하므로 공통 전원·환경·배관·정비·소프트웨어 결함 등에 의한 공통원인고장(CCF)과 절체 스위치·보팅 로직의 단일고장점(SPOF)이 존재하면 개선 효과가 크게 제한된다. 따라서 물리적 분리, 독립 유틸리티, 이기종 다양성(Diversity), 독립 교정·정비 절차로 CCF를 저감하고 진단 커버리지(DC)·정기 기능시험(Proof Test)·운영 고장 이력 피드백으로 종합 검증해야 하며, 중복·Voting 구성 적용만으로 시스템 신뢰도나 SIL이 자동 보장되지 않는다.

## 4. 오답 및 과장 판정 규칙 (RIR-E001 ~ RIR-E006)
- RIR-E001 (`fatal`, ceiling 13): RBD를 실패 경로 전개 모델(FTA와 완전히 동일한 그림)로 취급하거나 단순 물리 배선도·계통도로 설명한다. (단, 정적 이진 가정에서 RBD와 FTA 간 논리적 쌍대 변환이 가능하다는 설명은 오답이 아니다.)
- RIR-E002 (`fatal`, ceiling 13): FMEA를 연역적(Top-Down)·원인 나열 전용 기법으로, 또는 FTA를 귀납적(Bottom-Up)·단일 원인만 표현하는 기법으로 역할과 방향을 반대로 설명한다.
- RIR-E003 (`major`, ceiling 14): 4–20 mA 신호 형식 자체를 기능으로 동일시하거나, 도압관 막힘 시 위치·공정조건과 무관하게 무조건 특정 한 방향(예: Output High)으로만 고장난다고 단정한다.
- RIR-E004 (`major`, ceiling 14): 시스템 구조(직병렬·SPOF)·고장 영향·CCF·비용을 배제한 채 단일 부품 신뢰도 수치(가장 낮은 값)만으로 개선 우선순위가 무조건 결정된다고 주장한다. (단, 순수 직렬계 가정에서 최저 신뢰도 부품의 중요도가 최대라는 예시는 오답이 아니다.)
- RIR-E005 (`major`, ceiling 14): 1oo2 등 특정 Voting 구조가 조건과 무관하게 항상 최선이라거나, 1oo2와 2oo2의 안전성/오동작 트립 특성을 반대로 설명한다.
- RIR-E006 (`major`, ceiling 14): 채널 간 독립성·CCF·절체 스위치 SPOF를 무시하고 중복설계나 Voting 구성만으로 시스템 신뢰도·가용도 또는 SIL이 자동 보장된다고 단정한다.

<!-- BEGIN CANONICAL_FACT_ANCHORS_SYNC (auto-generated by scripts/sync_topic_sheets.py; do not edit manually) -->
## Canonical Fact Anchors Snapshot (`rubrics/topic_packs/reliability_block_diagram_importance_analysis_redundancy_design/fact_anchor.json`)

- **topic_id**: `reliability_block_diagram_importance_analysis_redundancy_design`
- **title_ko**: 신뢰성 블록도(RBD) 작성절차, 부품 중요도 분석 및 중복설계 적용방안
- **question_type**: `IMPLEMENTATION_EVALUATION` | **difficulty**: `DESIGN_EVALUATION` | **anchors**: `7`

- `rir_01_rbd_success_logic_and_construction_procedure` (`must`): RBD(Reliability Block Diagram, 신뢰성 블록도)는 시스템이 기능을 성공적으로 수행하기 위한 구성요소와 성공 경로(Success Path)를 블록 연결로 표현하는 성공 논리 모델이며 물리 배선도·계통도와 다르다. 작성 절차는 ① 시스템 경계·요구 기능·운전조건 및 성공/고장 기준 정의, ② 독립 분석 가능한 기능 블록 분할, ③ 직렬·병렬·k-out-of-n 등 기능적 성공 경로 연결 모델링, ④ 구성품 신뢰도 데이터와 독립성·수리·CCF 가정을 반영한 시스템 신뢰도 계산(상호 독립 가정 시 직렬 R_s = ∏R_i, 능동 병렬 R_p = 1 - ∏(1-R_i)) 및 모델 검증 순으로 수행한다.
- `rir_02_rbd_vs_fta_fmea_role_and_direction` (`must`): 신뢰성공학 4대 핵심 기법은 출발 질문과 논리 방향이 다르므로 동일 도식으로 혼동하지 않는다. FMEA는 '무엇이 고장날 수 있는가?'에서 출발하는 귀납적(Bottom-Up) 분석(기능→고장형태→영향→원인), FTA는 '왜 시스템 실패가 발생하는가?'에서 출발하는 연역적(Top-Down) 실패 논리 분석(Top Event 아래 AND/OR 게이트로 다수 원인 경로·조합 전개), RBD는 '어떻게 해야 시스템이 성공하는가?'를 표현하는 성공 논리 모델(정적 이진 가정하에서 FTA와 논리적 쌍대 변환이 가능하나 같은 그림으로 취급하지 않음), 부품 중요도 분석은 '어떤 부품을 우선 개선해야 하는가?'를 정량 평가해 개선 우선순위를 결정하는 기법이다.
- `rir_03_function_mode_cause_effect_separation` (`must`): 계장·제어 신뢰성 분석에서는 기능(Function), 신호 형식/출력 범위(예: 4–20 mA), 고장 형태(Failure Mode), 고장 원인(Cause), 국부 영향(Local Effect), 시스템 영향(System Effect)을 한 문장에 섞지 않고 분석 경계에 따라 구분한다. 압력 계측 사례에서 기능은 압력 측정 및 전송이고 4–20 mA는 신호 형식이며, 출력 고정·편향·드리프트·단절 등이 고장 형태, 도압관(impulse line) 막힘은 측정 루프 수준의 원인, 압력 오지시(고지시 등)는 국부 영향, 압축기 트립 등 공정 정지는 상위 시스템 영향에 해당한다(도압관 막힘 시 오차 방향은 막힘 위치와 공정조건에 따라 달라지므로 단일 방향으로 무조건 단정하지 않는다).
- `rir_04_component_importance_measures_and_metrics` (`must`): 부품 중요도 분석(Component Importance Analysis)은 각 구성품의 신뢰도 변화나 고장이 시스템 전체 신뢰도에 미치는 민감도와 기여도를 정량 평가하는 기법이다. 대표 지표로 Birnbaum 중요도(I_B(i) = ∂R_s/∂R_i = R_s(1_i) - R_s(0_i)), Criticality 중요도(I_CR(i) = I_B(i)·(1 - R_i)/(1 - R_s)), Fussell-Vesely 중요도(I_FV, 부품 포함 최소절단집합의 시스템 고장 기여 비율), RAW(고장 시 위험 증가 배수)/RRW(완전 신뢰 시 위험 감소 배수)를 활용한다. 단순 직렬계(R_s = ∏R_j)에서는 I_B(i) = R_s/R_i이므로 신뢰도가 가장 낮은 부품(예: PT 0.99, PLC 0.60, Relay 0.99, Valve 0.99에서 PLC)의 중요도가 가장 크지만, 병렬·복합 구조에서는 중복 경로 부품보다 직렬 단일고장점(SPOF)의 중요도가 더 높을 수 있어 RBD 구조와 지표를 함께 계산해야 한다.
- `rir_05_improvement_priority_holistic_criteria` (`must`): 실제 신뢰도 개선 우선순위는 단일 부품의 신뢰도 수치나 하나의 중요도 지표만으로 기계적으로 확정하지 않는다. 시스템 구성(RBD 직렬·병렬 구조 및 단일고장점 여부), 고장 영향의 심각도(안전·설비정지·환경), 정량 중요도 지표(Birnbaum·Criticality·FV·RAW/RRW), 공통원인고장(CCF) 취약성, 그리고 개선 가능성·비용·공간·유지보수성 등 공학적 제약을 종합적으로 비교해 우선 개선 대상을 결정한다.
- `rir_06_evidence_based_redundancy_and_voting_selection` (`must`): 중복설계는 '왜(중요도 분석을 통한 취약 구성품·SPOF 식별 및 개선 필요성) → 무엇을(중복 대상 부품·계층 선정) → 어떻게(중복 방식 및 Voting 구조 선정)'의 근거 우선 순서로 전개한다. 능동 병렬, 대기 중복(Cold/Warm/Hot Standby 및 절체 스위치 신뢰도 고려), k-out-of-n Voting(1oo2·2oo2·2oo3 등) 중 구조에 따라 안전성(위험고장 억제)과 가용성(불필요한 트립 Spurious Trip 억제) 간 상충이 존재한다(1oo2는 안전성에 유리하나 불필요 트립 증가, 2oo2는 가용성에 유리하나 단일 위험고장 시 보호 불가, 2oo3은 안전성과 가용성 균형에 유리하나 비용·복잡도 증가). 따라서 1oo2 등 특정 Voting 구조가 항상 최선이 아니며 고장 시 안전측 동작(Fail-Safe), 불필요 트립 허용도, 요구 신뢰도·가용도, 비용·정비 조건에 맞춰 선정한다.
- `rir_07_redundancy_limits_ccf_and_verification_boundary` (`important`): 병렬·중복설계의 이론적 신뢰도 향상은 채널 간 고장 독립성 가정에 의존하므로 공통 전원·환경·배관·정비·소프트웨어 결함 등에 의한 공통원인고장(CCF)과 절체 스위치·보팅 로직의 단일고장점(SPOF)이 존재하면 개선 효과가 크게 제한된다. 따라서 물리적 분리, 독립 유틸리티, 이기종 다양성(Diversity), 독립 교정·정비 절차로 CCF를 저감하고 진단 커버리지(DC)·정기 기능시험(Proof Test)·운영 고장 이력 피드백으로 종합 검증해야 하며, 중복·Voting 구성 적용만으로 시스템 신뢰도나 SIL이 자동 보장되지 않는다.
<!-- END CANONICAL_FACT_ANCHORS_SYNC -->
