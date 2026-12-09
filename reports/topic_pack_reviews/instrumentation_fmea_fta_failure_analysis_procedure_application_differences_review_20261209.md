# Topic Pack Review Report: instrumentation_fmea_fta_failure_analysis_procedure_application_differences (2026-12-09)

- Topic ID: `instrumentation_fmea_fta_failure_analysis_procedure_application_differences`
- Reviewer: `gemini-4-neon` (delegated AI review)
- Primary Sources:
  - IEC 60812 (*Failure modes and effects analysis (FMEA and FMECA)*)
  - IEC 61025 (*Fault tree analysis (FTA)*)
  - NASA, *Guideline for Failure Modes and Effects Analysis and Risk Assessment* (GSFC-HDBK-8004)
  - NASA, *Fault Tree Handbook with Aerospace Applications*
  - David J. Smith, *The Safety Critical Systems Handbook* (4th ed., Chapter 5, "Reliability Modeling Techniques")
  - IEC 61511-1 (*Functional safety — Safety instrumented systems for the process industry sector*, SIF/SIL verification & CCF boundary)

## Source Alignment & Scope Boundary Verification
- **기존 Topic 경계**:
  - `functional_safety_reliability_modeling_fta_markov_rbd_ccf_pfd_pfh` (SIS/SIF 정량 신뢰도 모델링: RBD·FTA·Markov 비교, PFDavg/PFH와 demand mode, Voting Architecture, β-factor, Proof Test/Diagnostic Coverage),
  - `hazop_lopa_ipl_risk_reduction_sil_target_allocation` (HAZOP/LOPA/IPL 및 Target SIL 할당),
  - `hipps_overpressure_protection_relief_system_2oo3_1oo2_architecture` 및 `sil_target_determination_risk_reduction_and_lifecycle` (HIPPS 과압보호 Voting 구조 및 SIL 수명주기 목표 결정),
  - `instrumentation_production_management_planning_quality_cost_resources` (양산 품질·생산계획 및 공급자 Control Plan 범위)
  와 소유 영역이 겹치지 않도록 `routing_aliases`에 단독 `"FTA"` 또는 `"결함수 분석"`을 배제하고 계장 시스템 고장 원인·영향 분석을 위한 FMEA·FTA 적용 절차 및 활용상 차이점 문항군으로 한정했다.
- **온톨로지 비충돌**: `fact_anchor.json`의 `keywords`/`core_terms`가 `grading_ontology/engineering_concepts.json`의 기존 alias와 0건 일치함을 확인했다(`_ontology_anchor_alias_index()` 검증 완료).
- **Fact Anchors (7건)**: `ff_01`~`ff_07`이 각 독립 공학 주장을 원자적으로 소유한다.
- **오답·과장 규칙 (6건)**: `FF-E001`~`FF-E006`을 `logic_check.json` 및 bounded domain policy(`grading/evidence/fmea_fta_failure_analysis_anchor_policy.py`)에 반영한다.
- **제목 경계 보완**: 기존 접지루프 문항(`instrumentation_power_grounding_shielding_ups_ground_loop_emc`)의 제목 유사도 마진(`>= 0.04`)을 침범하지 않도록 `title_ko`에서 범용 `"계장"`과 단독 `"절차"`를 제거해 `"FMEA(고장모드 영향분석)와 FTA(결함수 분석)의 수행절차 및 활용상 차이점"`으로 한정했다.

## Decision
- **APPROVED** for Topic Pack source registration and generated rubric bank promotion (`fact_registry` 승격은 별도 1차 출처 정밀 대조 후 진행).
