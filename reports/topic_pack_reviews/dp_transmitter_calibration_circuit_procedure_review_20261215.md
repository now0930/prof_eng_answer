# Topic Pack Review Report: dp_transmitter_calibration_circuit_procedure (2026-12-15)

- Topic ID: `dp_transmitter_calibration_circuit_procedure`
- Reviewer: `gemini-4-neon` (delegated AI review)
- Primary Sources:
  - ISA-51.1 (*Process Instrumentation Terminology*)
  - IEC 61298-1 / IEC 61298-2 (*Evaluating performance of process measurement and control devices*)
  - IEC 60381-1 (*Analogue signals for process control systems: 4–20 mA*)
  - ISO/IEC 17025 & NIST Traceability Principles

## Source Alignment & Scope Boundary Verification
- **기존 Topic 경계**:
  - `dp_transmitter_manifold_bleed_pressure_test_pulsation_isolation` (단독 3-valve 매니폴드 조작·맥동 감쇠),
  - `pressure_measurement_sensor_bourdon_diaphragm_piezoresistive_dp_selection_error` (압력/차압 센서 원리·선정),
  - `control_system_operations_maintenance_calibration_inspection_spares_kpi` (전사 검교정 관리·주기 결정)
  와 충돌하지 않도록 단독 `'차압전송기'`, `'DP transmitter'`, `'3-valve manifold'`, `'검교정 주기'` alias를 배제하고 차압전송기 교정회로 및 교정절차 문항군으로 한정했다.
- **온톨로지 비충돌**: `fact_anchor.json`의 `keywords`/`core_terms`가 `_ontology_anchor_alias_index()`와 0건 일치함을 확인했다.
- **Fact Anchors (6건)**: `dpc_01`~`dpc_06`이 LRV~URV·4–20 mA 대응, 24V·250Ω·전류계 교정회로, 인터록 바이패스·매니폴드 격리·잔압 배출, 5점 상승·하강 시험, Zero/Span·Smart Trim, As-Found/As-Left 기록·안전 복귀를 원자적으로 소유한다.
- **오답·과장 규칙 (4건)**: `DPC-E001`~`DPC-E004` 및 `_QUOTED_OR_NEGATED` 가드를 반영했다.

## Decision
- **APPROVED** for Topic Pack source registration and generated rubric bank promotion (`fact_registry` 승격은 별도 1차 출처 정밀 대조 후 진행).
