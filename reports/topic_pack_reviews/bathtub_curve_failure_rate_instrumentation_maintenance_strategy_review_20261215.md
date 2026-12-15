# Topic Pack Review Report: bathtub_curve_failure_rate_instrumentation_maintenance_strategy (2026-12-15)

- Topic ID: `bathtub_curve_failure_rate_instrumentation_maintenance_strategy`
- Reviewer: `gemini-4-neon` (delegated AI review)
- Primary Sources:
  - IEC 60300-3-11 (*Dependability management — Part 3-11: Application guide — Reliability centred maintenance (RCM)*)
  - ISO 14224:2016 (*Petroleum, petrochemical and natural gas industries — Collection and exchange of reliability and maintenance data for equipment*)
  - IEC 61508 / IEC 61511 (*Functional safety — proof testing, self-diagnostics, and common cause failure considerations*)
  - SAE JA1011 / JA1012 (*Evaluation Criteria for / Guide to RCM Standard*)
  - ISO 17359 / ISO 55001 (*Condition monitoring and diagnostics of machines* & *Asset management*)

## Source Alignment & Scope Boundary Verification
- **기존 Topic 경계**:
  - `preventive_tbm_condition_based_cbm_maintenance_priority_selection` (TBM과 CBM의 비교 및 설비 중요도 기반 우선순위 결정),
  - `control_system_operations_maintenance_calibration_inspection_spares_kpi` (전사 O&M 거버넌스: 자산대장, 검교정·OOT, 예비품 관리, MTBF·MTTR·Availability KPI),
  - `reliability_block_diagram_importance_analysis_redundancy_design` (RBD 작성절차·부품 중요도·중복설계),
  - `instrumentation_fmea_fta_failure_analysis_procedure_application_differences` (FMEA·FTA 고장분석 기법)
  와 소유 영역이 충돌하지 않도록 `routing_aliases`에 단독 `TBM과 CBM`, `예방보전`, `상태기반보전`, `유지보수 전략`, `예비품 관리`를 배제하고 욕조곡선(Bathtub Curve) 기반 3구간 계장시스템 유지보수 전략 문항군으로 한정했다.
- **온톨로지 비충돌**: `fact_anchor.json`의 `keywords`/`core_terms`가 `grading_ontology/engineering_concepts.json`의 기존 alias(`_ontology_anchor_alias_index()`)와 0건 일치함을 확인했다.
- **Fact Anchors (7건)**: `bt_01`~`bt_07`이 욕조곡선 3구간 정의, 초기고장기 전주기 결함 제거(설계~시운전), 우발고장기 무작위성 및 시험·진단·대응, 마모고장기 열화 누적·TBM/CBM/갱신, CBM·TBM 성립 전제조건, 안전·가용도·CCF 전방위 고려, 현장 운영 지원을 각각 원자적으로 소유한다.
- **오답·과장 규칙 (5건)**: `BT-E001`~`BT-E005`를 `logic_check.json` 및 bounded domain policy(`grading/evidence/bathtub_curve_maintenance_anchor_policy.py`)에 반영하며, 인용·부정 문장에 대한 false positive 억제(`_QUOTED_OR_NEGATED`)를 함께 검증했다.
- **개인 학습 이력 분리**: `AGENTS.md` (2026-11-11) 원칙에 따라 개인 시험 답안·교정 이력을 정본 Fact에 포함하지 않고 일반화된 공학 명제·성립 조건·범위만 기록했다.

## Decision
- **APPROVED** for Topic Pack source registration and generated rubric bank promotion (`fact_registry` 승격은 별도 1차 출처 정밀 대조 후 진행).
