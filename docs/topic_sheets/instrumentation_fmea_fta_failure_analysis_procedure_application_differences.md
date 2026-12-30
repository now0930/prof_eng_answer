# Topic Sheet: instrumentation_fmea_fta_failure_analysis_procedure_application_differences

## 1. 메타정보
- Topic ID: `instrumentation_fmea_fta_failure_analysis_procedure_application_differences`
- Title: FMEA(고장모드 영향분석)와 FTA(결함수 분석)의 수행절차 및 활용상 차이점
- Question Type: `COMPARE_SELECTION`
- Difficulty: `FIELD_APPLICATION`
- Importance: `HIGH`
- Primary Sources:
  - IEC 60812, *Failure modes and effects analysis (FMEA and FMECA)*
  - IEC 61025, *Fault tree analysis (FTA)*
  - NASA, *Guideline for Failure Modes and Effects Analysis and Risk Assessment* (GSFC-HDBK-8004)
  - NASA, *Fault Tree Handbook with Aerospace Applications*
  - David J. Smith, *The Safety Critical Systems Handbook* (4th ed., Chapter 5, "Reliability Modeling Techniques")
  - IEC 61511-1 (*Functional safety — Safety instrumented systems for the process industry sector*, boundary reference for SIF/SIL verification & CCF)

## 2. 기존 Topic 경계 및 중복 방지
- `functional_safety_reliability_modeling_fta_markov_rbd_ccf_pfd_pfh`: SIS/SIF 정량 신뢰도 모델링(RBD·FTA·Markov 비교, PFDavg/PFH와 demand mode, Voting Architecture, β-factor, Proof Test/Diagnostic Coverage, 정량 vs 체계적 무결성)을 소유한다. 본 Topic은 `routing_aliases`에 단독 `"FTA"` 또는 단독 `"결함수 분석"`을 두지 않아 기존 정량 신뢰도 모델링 문항군을 가로채지 않는다.
- `hazop_lopa_ipl_risk_reduction_sil_target_allocation`: HAZOP·LOPA·IPL 독립성 및 Target SIL 할당을 소유한다.
- `hipps_overpressure_protection_relief_system_2oo3_1oo2_architecture` 및 `sil_target_determination_risk_reduction_and_lifecycle`: HIPPS 과압보호 Voting 구조와 SIL 수명주기 목표 결정을 소유한다.
- `instrumentation_production_management_planning_quality_cost_resources`: 생산·품질 계획(공급자 Control Plan 범위 등)을 소유한다.
- 본 Topic(`instrumentation_fmea_fta_failure_analysis_procedure_application_differences`)은 **계장 시스템 고장 원인·영향 분석을 위한 FMEA와 FTA 비교·적용 문항군**으로서, **① FMEA의 귀납적(Bottom-Up) 정의와 고장모드·영향 중심 본질**, **② FMEA 수행 절차(경계·기능/항목·고장모드·영향/원인·위험평가·개선조치)**, **③ 계장 루프에서 기능·신호범위(4–20 mA)·고장모드·원인의 분석 경계 구분**, **④ FTA의 연역적(Top-Down) 정의와 Top Event·AND/OR 게이트 논리**, **⑤ FTA 수행 절차(모호하지 않은 Top Event 정의·트리 전개·정성/정량 평가·검증)**, **⑥ FMEA vs FTA 활용상 차이점(방향·질문·조합논리·강점/한계)**, **⑦ 계장 수명주기 내 상호 보완 활용 및 신뢰도/SIL 검증 경계**를 소유한다.
- 주의: 본 Topic의 `fact_anchor.json` `keywords`/`core_terms`에는 `grading_ontology/engineering_concepts.json`의 기존 alias와 정확히 일치하는 용어를 두지 않아 온톨로지 소유권 충돌이 발생하지 않도록 유지한다.

## 3. Fact Anchors (FF-01 ~ FF-07)
1. `ff_01_fmea_definition_inductive_bottom_up` (FF-01): FMEA는 부품 또는 기능 단위의 잠재 고장모드(Failure Mode)를 식별하고 그 원인(Cause), 국부·상위·최종 시스템 영향(Effect), 검출·완화 조치를 평가하는 귀납적(Bottom-Up) 분석기법이며 단순 원인 찾기 절차가 아니다. 기능 중심 또는 하드웨어 중심 등 분석 수준과 경계에 따라 항목을 구성한다.
2. `ff_02_fmea_procedure_boundary_mode_effect_action` (FF-02): FMEA 적용 절차는 ① 분석 범위·시스템 경계 및 기능·고장 기준 정의, ② 대상 항목/기능별 잠재 고장모드 식별, ③ 국부·상위·최종 영향(Effect)과 원인/고장 메커니즘(Cause) 분석, ④ 기존 예방·검출 수단 확인 및 심각도·발생도 등 위험도 평가(표준 절차에 따라 FMECA·RPN·AP 등 적용), ⑤ 개선조치 도출 및 검증·문서화 순으로 수행한다. 세부 양식과 위험도 판정 기준은 적용 표준·산업 절차에 따라 달라질 수 있다.
3. `ff_03_function_signal_mode_cause_boundary` (FF-03): 계장 시스템 FMEA에서는 기능(Function), 신호 범위(예: 4–20 mA), 고장모드(Failure Mode: 출력 고정·편향·드리프트·단절·응답 지연 등)와 원인(Cause)을 분석 경계에 따라 구분한다. 도압관(impulse line) 막힘 등은 도압관 수준에서는 고장모드이나 측정 루프 수준에서는 원인/메커니즘이며, 막힘 위치와 공정조건에 따라 출력 오차 방향이 달라지므로 신호값만으로 보편적 고장모드를 단정하지 않는다.
4. `ff_04_fta_definition_deductive_top_down_gates` (FF-04): FTA는 정의된 하나의 바람직하지 않은 시스템 수준 사건(Top Event)에서 출발하여 중간사건과 기본사건의 조합을 AND/OR 등 논리 게이트로 하향 전개하는 연역적(Top-Down) 분석기법이다. 단일 Top Event 아래에도 다수의 독립·복합 원인 경로를 논리적으로 표현할 수 있으며, AND 게이트는 모든 입력 사건이 동시에 성립할 때, OR 게이트는 하나 이상의 입력 사건이 성립할 때 상위 사건이 발생함을 나타낸다.
5. `ff_05_fta_procedure_top_event_tree_evaluation` (FF-05): FTA 적용 절차는 ① 시스템 경계·운전조건 및 모호하지 않은 Top Event 정의(예: 정상 보호정지, 불필요한 오동작 정지, 정지 요구 시 정지 실패를 명확히 구분), ② 중간사건·기본사건과 AND/OR 논리 게이트로 결함수 작성, ③ 정성적 분석(Minimal Cut Set 등 단일·복합 취약 고장경로 식별), ④ 필요 시 기본사건 확률·고장률과 종속성·공통원인고장(CCF) 가정을 반영한 정량적 평가, ⑤ 설계·운전 개선대책 반영 및 검증 순으로 수행한다.
6. `ff_06_fmea_fta_application_differences` (FF-06): FMEA와 FTA는 분석 방향(귀납적 Bottom-Up vs 연역적 Top-Down), 출발 질문(항목·기능의 잠재 고장모드와 영향 vs 정의된 Top Event의 발생 논리 경로), 강점과 한계가 다르다. FMEA는 개별 항목·기능의 잠재 고장모드와 영향을 표준 양식으로 체계적·망라적으로 검토하는 데 강점이 있으나 복수 사건 조합 논리 표현에 한계가 있고, FTA는 특정 시스템 위험 사건의 단일·복합(AND/OR) 발생 경로와 정량화에 강점이 있으나 Top Event와 경계 정의가 부정확하면 중요 경로가 누락될 수 있다.
7. `ff_07_complementary_use_and_lifecycle_reliability_boundary` (FF-07): 계장 시스템 수명주기에서는 FMEA로 부품·기능별 잠재 고장모드와 영향을 식별하고 주요 위험 시나리오를 FTA로 논리 상세화하여 상호 보완하며, 설계 초기 예방 검토뿐 아니라 운전 중 고장 이력 피드백과 원인 규명에도 활용한다. 또한 FMEA/FTA 수행이나 단순 이중화·투표(Voting) 구성만으로 시스템 신뢰도나 SIL 달성이 자동 보장되지 않으므로 공통원인고장(CCF), 진단·검증 시험, 운영 자료와 함께 종합 검증해야 한다.

## 4. 오답 및 과장 판정 규칙 (FF-E001 ~ FF-E006)
- FF-E001 (`fatal`, ceiling 13): FMEA를 연역적(Top-Down) 분석으로, 또는 FTA를 귀납적(Bottom-Up) 분석으로 분석 방향을 반대로 설명한다.
- FF-E002 (`major`, ceiling 14): FMEA는 고장이나 영향을 표기·평가하지 않는다거나 단순 원인 나열만 수행한다고 주장한다.
- FF-E003 (`fatal`, ceiling 13): FTA의 AND/OR 게이트 논리 조건을 반대로 설명한다(AND는 하나만 발생해도 성립, OR는 모두 발생해야 성립 등).
- FF-E004 (`major`, ceiling 14): FTA는 하나의 원인만 표현할 수 있으며 복수·복합 원인 조합을 표현할 수 없다고 주장한다. (단, 하나의 트리가 단일 Top Event를 기준으로 전개된다는 설명은 오답이 아니다.)
- FF-E005 (`major`, ceiling 14): 4–20 mA 같은 신호 범위 자체를 기능으로 동일시하거나, 도압관 막힘 시 위치·공정조건과 무관하게 무조건 특정 한 방향(예: Output High)으로만 고장난다고 단정한다.
- FF-E006 (`major`, ceiling 14): FMEA와 FTA가 목적·방향·표현이 완전히 동일한 기법이라거나, FMEA/FTA 수행 또는 이중화·투표 구성만으로 시스템 신뢰도나 SIL이 자동 보장된다고 단정한다.

<!-- BEGIN CANONICAL_FACT_ANCHORS_SYNC (auto-generated by scripts/sync_topic_sheets.py; do not edit manually) -->
## Canonical Fact Anchors Snapshot (`rubrics/topic_packs/instrumentation_fmea_fta_failure_analysis_procedure_application_differences/fact_anchor.json`)

- **topic_id**: `instrumentation_fmea_fta_failure_analysis_procedure_application_differences`
- **title_ko**: FMEA(고장모드 영향분석)와 FTA(결함수 분석)의 수행절차 및 활용상 차이점
- **question_type**: `COMPARE_SELECTION` | **difficulty**: `FIELD_APPLICATION` | **anchors**: `7`

- `ff_01_fmea_definition_inductive_bottom_up` (`must`): FMEA(Failure Modes and Effects Analysis)는 부품 또는 기능 단위의 잠재 고장모드(Failure Mode)를 식별하고 그 원인(Cause), 국부·상위·최종 시스템 영향(Effect), 예방·검출 수단 및 개선조치를 평가하는 귀납적(Bottom-Up) 분석기법이다. 단순 원인 찾기 절차로 축소할 수 없으며, 기능 중심 또는 하드웨어 중심 등 분석 경계와 수준에 맞춰 항목을 구성한다.
- `ff_02_fmea_procedure_boundary_mode_effect_action` (`must`): FMEA 적용 절차는 ① 분석 범위·시스템 경계 및 기능·고장 판정 기준 정의, ② 분석 대상 부품·기능별 잠재 고장모드 식별, ③ 국부·상위·최종 영향(Effect)과 원인/고장 메커니즘(Cause) 분석, ④ 기존 예방·검출 수단 확인 및 심각도·발생도·검출도 등 위험도 평가(표준·절차에 따라 FMECA·RPN·AP 등 적용), ⑤ 개선조치 도출 및 검증·문서화 순으로 수행한다. 세부 표 양식과 위험도 판정 기준은 적용 표준 및 조직 절차에 따라 달라질 수 있다.
- `ff_03_function_signal_mode_cause_boundary` (`must`): 계장 시스템 FMEA에서는 기능(Function), 신호 범위(예: 4–20 mA), 고장모드(Failure Mode: 출력 고정·편향·드리프트·단절·잡음·응답 지연 등)와 원인(Cause)을 분석 경계에 따라 명확히 구분한다. 도압관(impulse line) 막힘 등은 도압관 자체를 분석대상으로 잡으면 고장모드이지만 압력 측정 루프 수준에서는 원인 또는 고장 메커니즘이며, 막힘 위치와 운전조건에 따라 오차 방향이 달라지므로 신호값만으로 보편적 고장모드를 단정하지 않는다.
- `ff_04_fta_definition_deductive_top_down_gates` (`must`): FTA(Fault Tree Analysis)는 정의된 하나의 바람직하지 않은 시스템 수준 사건(Top Event)에서 출발하여 중간사건과 기본사건의 인과·논리 조합을 AND/OR 등 논리 게이트로 하향 전개하는 연역적(Top-Down) 분석기법이다. 단일 Top Event 아래에도 다수의 독립·복합 원인 경로를 트리 형태로 표현할 수 있으며, AND 게이트는 모든 입력 사건이 동시에 성립할 때, OR 게이트는 하나 이상의 입력 사건이 성립할 때 상위 사건이 발생함을 나타낸다.
- `ff_05_fta_procedure_top_event_tree_evaluation` (`must`): FTA 적용 절차는 ① 시스템 경계·운전조건 및 모호하지 않은 Top Event 정의(예: 의도된 정상 보호정지, 불필요한 오동작 정지, 정지 요구 시 정지 실패를 명확히 구분), ② 중간사건·기본사건과 AND/OR 논리 게이트로 결함수 작성, ③ 정성적 평가(Minimal Cut Set 등 단일·복합 취약 고장경로 식별), ④ 필요 시 기본사건 확률·고장률과 종속성·공통원인고장 가정을 반영한 정량적 평가, ⑤ 설계·운전 개선대책 반영 및 검증 순으로 수행한다.
- `ff_06_fmea_fta_application_differences` (`must`): FMEA와 FTA는 분석 방향(귀납적 Bottom-Up vs 연역적 Top-Down), 출발 질문(항목·기능의 잠재 고장모드와 영향 vs 정의된 Top Event의 발생 논리 경로), 강점과 한계에서 차이가 있다. FMEA는 개별 부품·기능의 잠재 고장모드와 영향을 일정 양식으로 빠짐없이 검토하는 데 강점이 있으나 복수 사건 조합 논리 표현에 한계가 있고, FTA는 특정 시스템 위험 사건의 단일·복합(AND/OR) 발생 경로와 정량화에 강점이 있으나 Top Event와 분석 경계 정의가 부정확하면 중요 경로가 누락될 수 있다.
- `ff_07_complementary_use_and_lifecycle_reliability_boundary` (`important`): 계장 시스템 수명주기(설계·제작·시운전·운전·폐기)에서는 FMEA로 부품·기능별 잠재 고장모드와 영향을 식별하고, 도출된 주요 위험 시나리오를 FTA로 논리 상세화하여 상호 보완하며, 설계 초기 예방 검토뿐 아니라 운전 중 고장 이력 피드백·원인 규명 및 설계 개선에도 활용한다. 또한 FMEA/FTA 수행이나 단순 이중화·투표(Voting) 구성만으로 시스템 신뢰도나 SIL 달성이 자동 보장되지 않으므로 공통원인고장(CCF) 통제, 진단·기능시험, V&V 및 운영 실적 자료와 함께 종합 검증해야 한다.
<!-- END CANONICAL_FACT_ANCHORS_SYNC -->
