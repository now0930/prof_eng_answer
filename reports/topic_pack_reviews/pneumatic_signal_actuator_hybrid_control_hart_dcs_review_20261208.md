# Topic Pack Review Report: pneumatic_signal_actuator_hybrid_control_hart_dcs (2026-12-08)

- Topic ID: `pneumatic_signal_actuator_hybrid_control_hart_dcs`
- Reviewer: `gemini-4-neon` (delegated AI review)
- Primary Sources:
  - Emerson, *Fisher DVC6000 HW2 Instruction Manual*, Appendix A "HART Communication"
  - Emerson, *Fisher Baumann Pneumatic Actuators Instruction Manual*, Section 1
  - Emerson, *Control Valve Handbook*, 6th ed. (2023), actuator & positioner chapters
  - ISA, "Methods of Protection in Hazardous Locations"
  - Rotork, *Skilmatic SI4* & *Shutdown Battery* technical documentation

## Source Alignment & Scope Boundary Verification
- **기존 Topic 경계**:
  - `control_valve_positioner_ip_converter_booster_accessories_calibration` (포지셔너 내부 기구·I/P endpoint 교정·벤치셋·부스터 교정),
  - `control_valve_fluid_forces_unbalance_friction_actuator_sizing_fail_safe` (유체 불평형력·FBD·패킹 마찰·최악 차압 사이징),
  - `control_valve_types_globe_rotary_body_actuator_selection` (밸브 본체 형식·기계적 매칭),
  - `analog_current_loop_4_20ma_two_wire_active_passive_troubleshooting` (4–20 mA 전류루프 결선·고장진단),
  - `smart_positioner_diagnostics_valve_signature_predictive_maintenance` (밸브 시그니처 예지보전),
  - `hazardous_area_explosion_protection_intrinsic_safety_equipment_selection` (Zone/EPL·Ex d/e/i/p 상세 인증),
  - `final_control_element_sil_sis_esd_valve_partial_stroke_test` (SIF PFDavg/PFH·PST·ESD 트립 체인),
  - `fluid_power_hydraulic_pneumatic_systems_circuit_principles_selection` (유공압 회로·FRL·서보밸브),
  - `dcs_plc_process_automation_distributed_control` (PLC vs DCS 비교·분산제어·BPCS/SIS)
  와 소유 영역이 겹치지 않도록 3–15 psig 신호 vs 공압 구동 에너지 분리, 4–20 mA·HART·DCS 하이브리드 루프 구조, 스프링 리턴 저장 에너지, 순 가용 추력 조건, 방폭 비독점성, Brownfield 개조 및 전동식 fail-to-position 비교·선정으로 경계를 한정했다.
- **Fact Anchors (8건)**: `psa_01`~`psa_08`이 각 독립 공학 주장을 원자적으로 소유하며, 제품 매뉴얼/ISA 근거 범위와 일반 공학 종합을 구분하고 특정 플랜트 설계 근거 또는 SIL/fail-safe 자동 보증을 주장하지 않도록 제한했다.
- **오답·과장 규칙 (8건)**: `PSA-E001`~`PSA-E008`을 `logic_check.json` 및 bounded domain policy(`grading/evidence/pneumatic_signal_actuator_anchor_policy.py`)에 반영했다.

## Decision
- **APPROVED** for Topic Pack source registration and generated rubric bank promotion (`fact_registry` 승격은 별도 1차 출처 정밀 대조 후 진행).

## Revision (2026-12-08)
- `model_answer.json`에 비스포일러 기출형 `expected_question_patterns` 계약(`psa_01`–`psa_07`, SIS/SIL 직접 요구 없는 문항 경계상 `psa_08` 제외)과 경계 한정 `routing_aliases` 3건(`공압 기술이 사라지지 않는 이유`, `공압 기술이 완전히 사라지지 않는 이유`, `공압식 전송신호 전자식 대체`)을 보강했다.
- 기존 전체 Topic Pack 대상 alias 충돌 0건을 확인했고, 인접 Topic(`control_valve_positioner_ip_converter_booster_accessories_calibration`, `analog_current_loop_4_20ma_two_wire_active_passive_troubleshooting`, `fluid_power_hydraulic_pneumatic_systems_circuit_principles_selection`) 소유권 격리가 유지됨을 확인했다.
