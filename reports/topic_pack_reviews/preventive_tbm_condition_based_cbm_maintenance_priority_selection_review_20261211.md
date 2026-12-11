# Topic Pack Review Report: preventive_tbm_condition_based_cbm_maintenance_priority_selection (2026-12-11)

- Topic ID: `preventive_tbm_condition_based_cbm_maintenance_priority_selection`
- Reviewer: `gemini-4-neon` (delegated AI review)
- Primary Sources:
  - ISO 14224:2016 (*Petroleum, petrochemical and natural gas industries — Collection and exchange of reliability and maintenance data for equipment*, §§3.7–3.8, §§3.77–3.78)
  - IEC 60300-3-11 (*Dependability management — Part 3-11: Application guide — Reliability centred maintenance (RCM)*)
  - SAE JA1011 / JA1012 (*Evaluation Criteria for / Guide to RCM Standard*)
  - ISO 17359 (*Condition monitoring and diagnostics of machines — General guidelines*)
  - ISO 55001 / ISO 31000 (*Asset management* & *Risk management*)

## Source Alignment & Scope Boundary Verification
- **기존 Topic 경계**:
  - `control_system_operations_maintenance_calibration_inspection_spares_kpi` (전사 O&M 거버넌스: 자산대장, 검교정·OOT, 예비품 관리, MTBF·MTTR·Availability KPI, CMMS/EAM),
  - `smart_positioner_diagnostics_valve_signature_predictive_maintenance` (스마트 포지셔너 진단, 밸브 시그니처 및 영문 Time-based·condition-based·predictive maintenance 비교),
  - `industrial_ai_machine_learning_anomaly_predictive_maintenance_model_lifecycle` (AI/ML 이상탐지 및 예지보전 모델 생애주기),
  - `control_valve_maintenance_inspection_troubleshooting_overhaul_reassembly_testing` (제어밸브 분해점검·오버홀 절차),
  - `reliability_block_diagram_importance_analysis_redundancy_design` 및 `instrumentation_fmea_fta_failure_analysis_procedure_application_differences`
  와 소유 영역이 겹치지 않도록 `routing_aliases`에 단독 `"예방정비"`, `"유지보수"`, `"예지보전"`, `"스마트 포지셔너"`, `"MTBF MTTR"`, 영문 `"Time-based, condition-based와 predictive maintenance"`를 배제하고 TBM·CBM 차이점 및 적용 우선순위 선정방안 문항군으로 한정했다.
- **온톨로지 비충돌**: `fact_anchor.json`의 `keywords`/`core_terms`가 `grading_ontology/engineering_concepts.json`의 기존 alias와 0건 일치함을 확인했다(`_ontology_anchor_alias_index()` 검증 완료).
- **Fact Anchors (7건)**: `tbm_cbm_01`~`tbm_cbm_07`이 각 독립 공학 주장을 원자적으로 소유한다.
- **오답·과장 규칙 (6건)**: `TCBM-E001`~`TCBM-E006`을 `logic_check.json` 및 bounded domain policy(`grading/evidence/tbm_cbm_maintenance_priority_anchor_policy.py`)에 반영한다.
- **개인 학습 이력 분리**: `AGENTS.md` (2026-11-11) 원칙에 따라 개인 시험 답안·코칭 대화를 그대로 수록하지 않고 보편 공학 원리·적용 조건·분기 논리만 정본 Fact로 수록했다.

## Decision
- **APPROVED** for Topic Pack source registration and generated rubric bank promotion (`fact_registry` 승격은 별도 1차 출처 정밀 대조 후 진행).
