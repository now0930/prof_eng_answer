# Topic Pack Review Report: orifice_dp_flowmeter_principle_system_accuracy_field_application (2026-12-08)

- Topic ID: `orifice_dp_flowmeter_principle_system_accuracy_field_application`
- Reviewer: `gemini-4-neon` (delegated AI review)
- Primary Sources:
  - ISO 5167-1:2022 / ISO 5167-2:2022 (*Measurement of fluid flow by means of pressure differential devices — Orifice plates*)
  - ASME MFC-3M (*Measurement of Fluid Flow in Pipes Using Orifice, Nozzle, and Venturi*)
  - Tony R. Kuphaldt, *Lessons in Industrial Instrumentation*, "Differential Pressure Flow Measurement"
  - IEC 61511-1 (SIF verification & proof-test boundary)

## Source Alignment & Scope Boundary Verification
- **기존 Topic 경계**:
  - `flow_measurement_meter_principles_velocity_selection` (유량계 전반 원리 비교·선정, 체적/질량유량 정의, 저장량 변화 순유량 및 도압관 막힘 진단 보류(`scope_unresolved`) 경계),
  - `differential_pressure_level_measurement_density_compensation_wet_leg_dry_leg_remote_seal_error` (차압식 액위 측정, wet/dry leg, 밀도 보상),
  - `instrumentation_installation_wiring_impulse_tubing_inspection_codes` (계장 튜빙·도압관 시공/압력시험 코드),
  - `final_control_element_sil_sis_esd_valve_partial_stroke_test` 및 `sil_target_determination_risk_reduction_and_lifecycle` (SIF PFDavg/PFH·Proof Test 설계 자체)
  와 소유 영역이 겹치지 않도록 오리피스 차압식 유량계의 기본원리·계측시스템 구성·물성/설치/운전범위 정확도 영향·도압관 현장 점검 및 무작위/계통 오차·SIL/SIF 검증 경계로 한정했다.
- **온톨로지 비충돌**: `fact_anchor.json`에 단독 `"오리피스"` 키워드를 넣지 않아 `flow_measurement_meter_principles_velocity_selection`의 기존 `orifice_plate` 온톨로지 소유권과 충돌하지 않음을 확인했다.
- **Fact Anchors (7건)**: `odp_01`~`odp_07`이 각 독립 공학 주장을 원자적으로 소유한다.
- **오답·과장 규칙 (6건)**: `ODP-E001`~`ODP-E006`을 `logic_check.json` 및 bounded domain policy(`grading/evidence/orifice_dp_flowmeter_anchor_policy.py`)에 반영했다.

## Decision
- **APPROVED** for Topic Pack source registration and generated rubric bank promotion (`fact_registry` 승격은 별도 1차 출처 정밀 대조 후 진행).
