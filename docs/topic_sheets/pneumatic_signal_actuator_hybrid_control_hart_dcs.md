# Topic Sheet: pneumatic_signal_actuator_hybrid_control_hart_dcs

## 1. 메타정보
- Topic ID: `pneumatic_signal_actuator_hybrid_control_hart_dcs`
- Title: 공압 신호와 공압 액추에이터 구분·4–20 mA·HART·DCS 하이브리드 제어 및 구동 선정
- Question Type: `COMPARE_SELECTION`
- Difficulty: `FIELD_APPLICATION`
- Importance: `HIGH`
- Primary Sources:
  - Emerson, *Fisher DVC6000 HW2 Instruction Manual*, Appendix A "HART Communication"
  - Emerson, *Fisher Baumann Pneumatic Actuators Instruction Manual*, Section 1
  - Emerson, *Control Valve Handbook*, 6th ed. (2023), actuator & positioner chapters
  - ISA, "Methods of Protection in Hazardous Locations"
  - Rotork, *Skilmatic SI4* & *Shutdown Battery* technical documentation

## 2. 기존 Topic 경계 및 중복 방지
- `control_valve_positioner_ip_converter_booster_accessories_calibration`: 노즐-플래퍼/힘평형 포지셔너 내부 기구, I/P 4–20 mA↔3–15 psi 교정, 벤치셋, 볼륨 부스터·락업 밸브 교정을 소유한다.
- `control_valve_fluid_forces_unbalance_friction_actuator_sizing_fail_safe`: 밸브 가동부 자유물체도, 유체 불평형력(FTO/FTC), 패킹 마찰 및 최악 차압 조건 액추에이터 사이징을 소유한다.
- `control_valve_types_globe_rotary_body_actuator_selection`: 글로브/로터리 밸브 본체 형식 분류와 밸브 본체–액추에이터 기계적 조합 선정을 소유한다.
- `analog_current_loop_4_20ma_two_wire_active_passive_troubleshooting`: 4–20 mA 라이브 제로, 2선식/4선식 결선, 컴플라이언스 전압, 루프 고장 진단을 소유한다.
- `smart_positioner_diagnostics_valve_signature_predictive_maintenance`: 스마트 포지셔너의 온라인/오프라인 밸브 시그니처, 마찰 프록시, 공기 소비·누설 추세 예지보전을 소유한다.
- `hazardous_area_explosion_protection_intrinsic_safety_equipment_selection`: 위험장소 Zone/EPL 분류와 Ex d/e/i/p 방폭 상세 인증·선정을 소유한다.
- `final_control_element_sil_sis_esd_valve_partial_stroke_test`: SIF 최종제어요소의 PFDavg/PFH, 부분행정시험(PST) 대 전체행정시험, ESD 트립 시간 체인을 소유한다.
- `fluid_power_hydraulic_pneumatic_systems_circuit_principles_selection`: 유공압 회로, 유압 펌프/밸브, 공기압축기/FRL, 전기-유압 서보밸브 원리를 소유한다.
- `dcs_plc_process_automation_distributed_control`: PLC와 DCS 비교, 분산제어/SPOF 완화, 이중화, 연속공정 자동화 및 BPCS-SIS 경계를 소유한다.
- 본 Topic(`pneumatic_signal_actuator_hybrid_control_hart_dcs`)은 **3–15 psig 공압 신호와 공압 액추에이터 구동 에너지의 분리**, **DCS 4–20 mA·HART·디지털 포지셔너–공압 액추에이터 하이브리드 루프와 HART 진단 조건**, **스프링 리턴 Fail-safe의 기계적 저장 에너지와 고장 유형 구분**, **공압 추력(Fair ≈ Pgauge × Aeffective)과 순 가용 추력 조건**, **방폭의 비독점성 및 전기 부속품 방폭 검토**, **Brownfield 단계적 개조와 계기용 공기 유틸리티 한계**, **전동/전기유압식 fail-to-position 대안 및 종합 선정 기준**, **스프링 리턴 단독 SIS/SIL 입증 불가 경계**를 소유한다.

## 3. Fact Anchors (PSA-01 ~ PSA-08)
1. `psa_01_signal_vs_actuation_energy_separation` (PSA-01): 정보·명령 신호(3–15 psig, 4–20 mA, HART·Fieldbus)와 구동 에너지(계기용 공기, 전동기 전원, 유압)를 구분한다. 제어 신호의 중심은 3–15 psig에서 4–20 mA·디지털 통신으로 이동했으나 공압 액추에이터는 계속 사용되며, 3–15 psig 신호가 모든 현장에서 완전히 사라졌다고 단정하지 않는다.
2. `psa_02_dcs_hart_positioner_hybrid_loop` (PSA-02): DCS 4–20 mA(선택적 HART) → 디지털 포지셔너(I/P 변환 내장 가능해 별도 외장 I/P가 항상 필수 아님) → 공압 출력의 명령 경로와 계기용 공기 → 포지셔너/공압 릴레이 → 액추에이터 챔버 → 밸브 스템의 구동 경로로 구성된 하이브리드 루프. HART 진단은 현장기기·DCS 입력 모듈·통신 경로·호스트/AMS 지원 및 설정이 모두 필요하다.
3. `psa_03_spring_return_stored_energy_failsafe` (PSA-03): 스프링 리턴 공압 액추에이터는 정상 운전 시 공기압이 스프링 반력·밸브 부하를 이기며 제어하고, 지정된 공기 상실 조건에서 스프링에 저장된 기계에너지로 설계된 Fail Position으로 이동한다. 신호 단절, 전원 상실, 계기용 공기 상실, 챔버 누설, 솔레노이드 탈전은 서로 다른 사건이며, 복동형은 스프링·리시버·축압기·lock-up 회로 등 패키지 구성에 따라 동작이 달라진다.
4. `psa_04_pneumatic_thrust_force_balance_limits` (PSA-04): 공압력 기본 관계 Fair ≈ Pgauge × Aeffective를 바탕으로 하되, 실제 순 가용 추력은 스프링 반력, 패킹·기계 마찰, 공급압력 저하, 유효면적 변화, 유체력·시트 하중을 포함해 제조사 전 스트로크 힘-스트로크 곡선과 비교해야 한다.
5. `psa_05_hazardous_area_protection_non_exclusivity` (PSA-05): 공압 액추에이터 본체가 스파크 구동원이 아니라는 장점이 있으나 방폭이 공압만의 독점 장점은 아니다. 위험지역 전기기기도 Zone·가스그룹·온도등급에 맞는 인증 보호방식(Ex i 본질안전은 저전력 회로 보호방식 중 하나이며 모든 전동식 해법이 아님)으로 적용 가능하며, 공압 조립체도 포지셔너·솔레노이드·리미트 스위치 등 전기 부속품의 방폭 적합성을 별도 확인해야 한다.
6. `psa_06_brownfield_modernization_and_utility_tradeoffs` (PSA-06): Brownfield 설비에서는 기존 밸브·공압 액추에이터·공압 배관을 유지하면서 DCS 출력·디지털 포지셔너·진단 기능을 단계적으로 개조할 수 있다(인터페이스, 정비 역량, 부품 지원, LCC 고려). 다만 계기용 공기는 무한하거나 무고장 에너지원이 아니므로 공기 용량·품질·신뢰도, 누설·동결·부식·소음·에너지 비용을 함께 검토하며 설비 수명이나 경제성을 고정 수치로 단정하지 않는다.
7. `psa_07_electric_fail_to_position_and_holistic_selection` (PSA-07): 일반 전동 액추에이터는 전원 상실 시 정지/유지하는 경우가 많으나 배터리·커패시터·스프링·전기유압식 저장 에너지를 통해 fail-to-position을 구현하는 제품도 있으므로 공압만 Fail-safe가 가능하다고 양분하지 않는다. 최종 선정은 추력·토크, 스트로크 시간, 동작 빈도, fail 위치, 전원/공기 유틸리티, 환경, 위험지역 인증, 유지보수 및 생애주기 비용을 종합 비교한다.
8. `psa_08_sis_esd_sil_verification_boundary` (PSA-08): 스프링 리턴 공압 구조만으로 SIS/ESD 안전기능 이행이나 SIL 달성이 입증되는 것은 아니며, 위험 분석과 별도 안전 설계 기준에 따라 액추에이터·솔레노이드·공압 회로·고장 모드를 검증해야 한다.

## 4. 오답 및 과장 판정 규칙 (PSA-E001 ~ PSA-E008)
- PSA-E001: 3–15 psig 신호 또는 공압 제어·액추에이터가 모든 현장에서 완전히 사라졌다.
- PSA-E002: HART 기기를 달기만 하면 모든 진단이 자동으로 DCS에 표시된다.
- PSA-E003: 디지털 포지셔너를 써도 별도 외장 I/P 변환기가 항상 필수이다.
- PSA-E004: 공기 상실 시 스프링이 아니라 공기압으로 Fail-safe가 동작한다 / 스프링 리턴이면 모든 고장 사건에서 항상 동일 Fail Position으로 간다.
- PSA-E005: 공압은 항상 추력이 더 세며 F = P × A만으로 마찰·스프링 반력·공급압 저하 없이 순 추력이 결정된다.
- PSA-E006: 위험지역에서는 공압만 쓸 수 있고 전동식은 불가하다 / 공압을 쓰면 포지셔너·솔레노이드·스위치 방폭 검토가 불필요하다.
- PSA-E007: 전동 액추에이터는 Fail-safe(fail-to-position) 구현이 불가능하고 공압만 가능하다.
- PSA-E008: 스프링 리턴 구조만으로 SIS/ESD 안전기능 및 SIL 달성이 자동 보장·입증된다.
