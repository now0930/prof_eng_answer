# pneumatic_signal_actuator_hybrid_control_hart_dcs

## 개요
- 제목: 공압 신호와 공압 액추에이터 구분·4–20 mA·HART·DCS 하이브리드 제어 및 구동 선정
- 문항 유형: `COMPARE_SELECTION` / 난이도: `FIELD_APPLICATION` / 중요도: `HIGH`
- 주 출처:
  - Emerson, *Fisher DVC6000 HW2 Instruction Manual*, Appendix A "HART Communication"
  - Emerson, *Fisher Baumann Pneumatic Actuators Instruction Manual*, Section 1
  - Emerson, *Control Valve Handbook*, 6th ed. (2023), actuator & positioner chapters
  - ISA, "Methods of Protection in Hazardous Locations"
  - Rotork, *Skilmatic SI4* & *Shutdown Battery* technical documentation

## 소유 범위 및 기존 Topic 경계
- 본 Topic Pack은 3–15 psig 공압 제어 신호와 공압 액추에이터 구동 에너지의 분리, DCS 4–20 mA·HART–디지털 포지셔너–공압 액추에이터 하이브리드 루프와 HART 진단 요건, 스프링 리턴 Fail-safe의 스프링 저장 에너지 및 고장 모드 구분, 공압 추력(`Fair ≈ Pgauge × Aeffective`)과 순 가용 추력 조건, 방폭의 비독점성과 전기 부속품 방폭 검토, Brownfield 단계적 개조와 계기용 공기 유틸리티 한계, 전동식 fail-to-position 대안과 종합 선정 기준, 스프링 리턴 단독 SIS/SIL 입증 불가 경계를 평가한다.
- 노즐-플래퍼/힘평형 포지셔너 내부 기구, I/P 4–20 mA↔3–15 psi 교정, 벤치셋 및 볼륨 부스터 교정 중심 문항은 `control_valve_positioner_ip_converter_booster_accessories_calibration` 소유 범위를 유지한다.
- 밸브 유체 불평형력(FTO/FTC)·자유물체도·패킹 마찰 기반 최악 차압 액추에이터 사이징은 `control_valve_fluid_forces_unbalance_friction_actuator_sizing_fail_safe` 소유 범위를 유지한다.
- 글로브/로터리 밸브 본체 형식과 본체-액추에이터 기계적 조합은 `control_valve_types_globe_rotary_body_actuator_selection`, 4–20 mA 루프 결선·컴플라이언스 전압·루프 고장 진단은 `analog_current_loop_4_20ma_two_wire_active_passive_troubleshooting`, 스마트 포지셔너 시그니처 예지보전은 `smart_positioner_diagnostics_valve_signature_predictive_maintenance`, Zone/EPL 방폭 상세 인증은 `hazardous_area_explosion_protection_intrinsic_safety_equipment_selection`, SIF 최종제어요소 PFDavg/PFH 및 PST는 `final_control_element_sil_sis_esd_valve_partial_stroke_test`, 유공압 회로 및 FRL은 `fluid_power_hydraulic_pneumatic_systems_circuit_principles_selection`, PLC/DCS 비교 및 BPCS-SIS 경계는 `dcs_plc_process_automation_distributed_control` 소유 범위를 유지한다.
- 제품 매뉴얼과 ISA 자료가 뒷받침하는 기기·보호방식 사례와 일반 공학적 선정 종합을 구분하며, 특정 플랜트의 설계 근거나 SIL/fail-safe 보증을 대신하지 않는다.
