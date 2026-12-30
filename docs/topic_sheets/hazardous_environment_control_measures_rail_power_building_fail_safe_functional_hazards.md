# 철도·발전·건축 등 비폭발 위험환경의 Fail-Safe 제어요소, Safe State 및 검증

## 0. Topic identity

- Topic ID: `hazardous_environment_control_measures_rail_power_building_fail_safe_functional_hazards`
- Official criterion: `IC-2027-W-4-2`
- Question Type: `IMPLEMENTATION_EVALUATION`
- Difficulty: `FIELD_APPLICATION`
- Selection importance: `CORE_MUST_PREPARE`
- Historical frequency: 근거가 없어 사용하지 않음
- Current criterion status before this Topic: `PARTIAL`

## 1. Authoring objective

기존 `hazardous_area_explosion_protection_intrinsic_safety_equipment_selection`은 가스·정유의 폭발위험 영역을 강하게 소유한다.

그러나 공식 criterion은 철도·발전·건축 등을 포함한 위험환경 전반의 제어요소와 대책을 요구한다.

따라서 본 Topic은 다음 residual scope를 직접 소유한다.

- 철도·발전·건축 등 비폭발 위험환경
- Required safe state와 fail-safe
- 전원·통신·센서·제어·최종제어요소 상실 시 대응
- Environmental hazard와 functional hazard의 구분
- Hazard identification → safe state → sensing/control/final element → verification
- Existing facility retrofit의 cost·downtime·legacy compatibility

## 2. 핵심 개념 — Hazard에서 Safe State까지

위험환경 제어설계는 장치목록보다 hazard scenario에서 시작한다.

`Hazard → Initiating event → Consequence → Required safe state → Detection → Logic → Final element → Verification`

Required safe state는 설비마다 다르다.

- 정지 또는 차단
- 감속 또는 controlled braking
- 격리와 residual energy 제거
- 일정 시간 cooling·lubrication·purge 유지
- Fire/smoke scenario에 맞는 fan·damper 위치
- Local protected mode 또는 제한운전

따라서 `Fail-safe = 무조건 모든 전원 OFF`로 정의하지 않는다.

## 3. Loss of Power

전원상실에서는 다음을 순서대로 판단한다.

1. 어떤 기능이 반드시 살아 있어야 하는가.
2. 얼마 동안 유지해야 하는가.
3. Backup power가 필요한가.
4. Backup이 고갈되면 최종 safe state가 무엇인가.
5. 전원 OFF 후 남는 압력·관성·열·공압·유압 등의 residual energy는 무엇인가.
6. 실제 shutdown sequence가 이를 만족하는지 어떻게 시험할 것인가.

UPS·battery·redundant power는 수단이며 safe state 자체가 아니다.

## 4. Loss of Communication

통신상실에서는 정상값과 stale/invalid data를 구분한다.

- timeout
- watchdog
- heartbeat
- quality/status
- local diagnostic

상위 SCADA나 network가 상실되어도 필요한 보호기능은 가능한 한 local control layer에서 유지한다.

Hold-last-value는 hazard와 허용시간이 명확할 때만 사용할 수 있다. 무기한 유지가 fail-safe인 것은 아니다.

## 5. Sensor, Logic, Final Element

### Sensor

- response time
- range·accuracy
- 환경적합성
- self-diagnostic
- plausibility
- testability
- 설치위치

### Redundancy

이중화는 single failure tolerance를 높일 수 있다.

그러나 common cause failure를 자동 제거하지 않는다.

- 공통전원
- 공통 cable route
- 동일 환경
- 동일 software
- 동일 sensing principle

필요하면 separation·diversity·independent path·diagnostics를 조합한다.

### Logic

- Permissive: 시작·전이 허용조건
- Interlock: 위험·부적절 동작 억제
- Trip: 위험조건에서 보호동작 수행
- Bypass/Override: 권한·시간제한·표시·보완대책·복구확인 필요

### Final element

Safe position은 hazard별로 정한다.

- valve fail-open / fail-close / fail-in-place
- brake apply / release
- damper position
- contactor trip
- motor coast / controlled stop

필요한 spring·accumulator·gravity·stored energy와 실제 position feedback까지 확인한다.

## 6. Rail / Railway hazardous environment

주요 hazard 축은 다음과 같다.

- 이동체와 충돌위험
- speed·position uncertainty
- movement authority uncertainty
- braking
- door/platform interface
- traction/electrical energy
- communication loss
- 사람 접근

위치·속도·진로권한 신뢰성이 상실되면 기존 명령을 무기한 유지하지 않는다.

적용 시스템의 안전원칙에 따라 다음을 검토한다.

- movement inhibition
- speed restriction
- controlled braking
- local protected mode

구체적인 rail signaling 규격의 단일 동작을 보편정답으로 강제하지 않는다.

## 7. Power-generation hazardous environment

주요 hazard 축은 다음과 같다.

- high-pressure / high-temperature fluid
- fuel
- rotating machinery
- electrical energy
- residual heat
- auxiliary systems

Trip의 목적은 단순 전체 OFF가 아니다.

주에너지원은 차단하되 안전정지 과정에서 다음 기능이 일정 시간 필요할 수 있다.

- cooling
- lubrication
- seal support
- purge
- coast-down support

따라서 main trip과 auxiliary power/shutdown sequence를 함께 설계·검증한다.

## 8. Building / Facility hazardous environment

주요 hazard 축은 다음과 같다.

- fire
- smoke
- egress
- HVAC
- damper
- elevator
- emergency power
- flooding
- occupancy

Fire/smoke control의 fan·damper 목표상태는 fire compartment와 smoke-control scenario에 따라 달라질 수 있다.

Cause-and-Effect에서 다음을 정의한다.

- detection input
- logic condition
- fan/damper/door/elevator command
- feedback
- alarm
- failure response
- reset/recovery

모든 HVAC를 단일 상태로 만드는 것을 보편 fail-safe로 보지 않는다.

## 9. Environmental hazard와 Functional hazard

Environmental hazard는 temperature, humidity, vibration, impact, dust, water, corrosion, EMI 등 외부 stress가 계측·제어기능을 약화시키는 축이다.

Functional hazard는 sensor failure, stale data, wrong logic, stuck final element, power/communication loss처럼 제어기능 자체의 실패가 위험상태를 만드는 축이다.

두 축은 서로 연결될 수 있지만 동일개념은 아니다.

환경 qualification 시험 깊이는 `instrumentation_environmental_emc_emi_temperature_humidity_vibration_qualification`이 소유한다.

## 10. Verification

정상운전 I/O check만으로 fail-safe를 검증하지 않는다.

대표 scenario:

- loss of power
- loss of communication
- sensor failure
- implausible sensor
- final element stuck
- bypass active
- restart after recovery

검증수단:

- Cause-and-Effect review
- FAT
- SAT
- functional test
- proof test
- simulated failure
- actual position/status feedback
- recovery verification

## 11. Lifecycle and MOC

운영 중 다음 evidence를 관리한다.

- functional/proof test
- bypass/override history
- alarm/trip history
- failure finding
- corrective action

Logic, setpoint, sensor, final element, network 또는 power path가 변경되면 MOC와 필요한 revalidation을 수행한다.

## 12. Legacy retrofit

기존설비에는 다음 제약이 있다.

- 기존 relay/PLC logic
- existing wiring
- current fail action
- power source
- spare availability
- shutdown window
- operating procedure
- modification cost

개선은 위험도가 높은 gap부터 단계화한다.

단기에는 alarm·diagnostic·bypass control·testability 개선이 가능할 수 있다.

중장기에는 final element, independent power/path, local protection과 control architecture를 개조할 수 있다.

Cost와 downtime을 줄이더라도 interim risk control과 최종 완료기준을 명확히 한다.

## 13. Ownership boundary

본 Topic의 IN:

- rail/railway hazardous operating environment
- power-generation hazardous operating environment
- building/facility hazardous operating environment
- required safe state
- fail-safe on power/control/communication loss
- environmental hazard versus functional hazard
- application-specific control measures
- failure-scenario verification
- legacy retrofit

본 Topic의 OUT:

- `hazardous_area_explosion_protection_intrinsic_safety_equipment_selection`
  - Zone/EPL/Ex marking, intrinsic-safety entity/barrier/wiring 상세
- `instrumentation_environmental_emc_emi_temperature_humidity_vibration_qualification`
  - qualification test plan, severity, monitoring, acceptance evidence 상세
- `instrumentation_power_grounding_shielding_ups_ground_loop_emc`
  - grounding/shielding/UPS 일반설계 상세
- `sis_sil_safety_software_independence_systematic_failure_verification_validation`
  - SIL/SIS lifecycle·systematic failure·independence 상세
- `control_logic_sequence_interlock_permissive_trip_state_transition_fail_safe`
  - sequence/state transition 논리 자체의 상세

## 14. 기술사 답안 권장 흐름

1. 위험환경을 폭발·비폭발 hazard로 구분한다.
2. Hazard scenario와 required safe state를 정의한다.
3. 전원·통신·sensor·logic·final element의 failure response를 설명한다.
4. Rail·power generation·building 사례를 각각 연결한다.
5. Cause-and-Effect와 failure scenario verification을 제시한다.
6. Lifecycle MOC와 bypass 관리를 제시한다.
7. Legacy retrofit의 cost·downtime·compatibility를 개선방안에 포함한다.

## 15. Coverage gate

이 Topic source를 생성했다고 `IC-2027-W-4-2`를 즉시 COVERED로 승격하지 않는다.

Focused validation, release registration, generated rebuild, integration validation 및 ChatGPT semantic re-audit를 모두 통과한 뒤 coverage를 다시 판정한다.

<!-- BEGIN CANONICAL_FACT_ANCHORS_SYNC (auto-generated by scripts/sync_topic_sheets.py; do not edit manually) -->
## Canonical Fact Anchors Snapshot (`rubrics/topic_packs/hazardous_environment_control_measures_rail_power_building_fail_safe_functional_hazards/fact_anchor.json`)

- **topic_id**: `hazardous_environment_control_measures_rail_power_building_fail_safe_functional_hazards`
- **title_ko**: 철도·발전·건축 등 비폭발 위험환경의 Fail-Safe 제어요소, Safe State 및 검증
- **question_type**: `IMPLEMENTATION_EVALUATION` | **difficulty**: `FIELD_APPLICATION` | **anchors**: `26`

- `hec_hazardous_environment_scope` (`must`): 위험 환경은 폭발성 분위기에 한정되지 않으며 철도·발전·건축 설비에서는 이동체, 고에너지 유체·회전체·고전압, 화재·연기, 침수, 극한 온습도·진동, 전원·통신 상실 등 적용환경별 hazard를 함께 고려해야 한다.
- `hec_hazard_scenario_chain` (`must`): 위험환경 제어대책은 hazard와 initiating event를 식별하고 consequence를 평가한 뒤 required safe state, 감지수단, 제어논리, 최종제어요소, 독립·보조보호, 시험·복구 기준까지 하나의 hazard-control chain으로 연결해야 한다.
- `hec_required_safe_state_context` (`must`): Required safe state는 설비별 hazard와 운전상태에 따라 정해야 하며 정지, 차단, 감속, 제동, 환기 유지, 냉각·윤활 유지, 특정 댐퍼 위치 등 서로 다른 형태가 될 수 있다.
- `hec_fail_safe_not_universal_deenergize` (`must`): Fail-safe는 단순 de-energize-to-trip과 동의어가 아니며, 전원 또는 제어신호 상실 시 위험이 증가하지 않도록 미리 정의한 safe state로 가는 설계원칙이다. 필요한 경우 일부 보조기능은 안전정지 과정에서 계속 energize되어야 한다.
- `hec_loss_of_power_strategy` (`must`): 전원 상실 대책은 안전측 출력상태뿐 아니라 필요한 sensing·logic·communication·actuation을 어느 시간까지 유지할지 정하고, UPS·DC battery·redundant source·stored energy 또는 수동 복구수단을 hazard와 shutdown sequence에 맞게 선택해야 한다.
- `hec_residual_stored_energy` (`must`): 전기·공압·유압·중력·회전관성·압력·열과 같은 저장·잔류 에너지는 전원 OFF 후에도 hazard를 유지할 수 있으므로 차단, vent, brake, discharge, cooldown 또는 mechanical restraint 등 에너지별 제거·구속 대책을 고려해야 한다.
- `hec_loss_of_communication_strategy` (`must`): 통신 상실 시에는 quality/status, timeout, watchdog 또는 heartbeat로 stale·invalid data를 식별하고, 미리 정의된 시간과 조건에 따라 local safe action, controlled hold, fallback control 또는 trip으로 전환해야 한다.
- `hec_local_autonomous_protection` (`important`): 상위 SCADA·네트워크·원격서버에 장애가 발생해도 필요한 보호기능은 가능한 한 현장 또는 로컬 제어계층에서 독립적으로 수행되도록 하여 통신 의존 고장이 곧 위험한 제어상실로 이어지지 않게 해야 한다.
- `hec_sensor_selection_diagnostics` (`must`): 위험환경의 센서는 요구 response time·range·accuracy뿐 아니라 환경등급, 진동·충격, 온습도·오염, 설치위치, self-diagnostic, plausibility check, proof/functional test 가능성을 고려하여 선택해야 한다.
- `hec_redundancy_common_cause` (`must`): Redundancy는 단일고장 내성을 높일 수 있지만 동일 전원·배선경로·환경·소프트웨어·센서원리의 common cause failure가 존재하면 기대효과가 제한되므로 분리, diversity, 독립전원·경로와 진단을 함께 검토해야 한다.
- `hec_final_element_safe_action` (`must`): 최종제어요소의 fail action은 hazard에 따라 valve fail-open/fail-close/fail-in-place, contactor trip, brake apply/release, damper position, motor coast/controlled stop 등으로 정하고 필요한 spring·accumulator·gravity·stored energy와 위치피드백을 검증해야 한다.
- `hec_permissive_interlock_trip_roles` (`must`): Permissive는 시작 또는 상태전이 허용조건, interlock은 위험하거나 부적절한 동작을 억제하는 조건논리, trip은 정의된 위험조건에서 보호동작을 실행하는 기능으로 구분하고 priority·latch·reset·feedback 조건을 명확히 해야 한다.
- `hec_bypass_override_management` (`must`): 안전 관련 bypass·override·inhibit는 필요한 작업에 한정해 권한, 사유, 시간제한, 표시·알람, 보완대책, 독립승인과 복구확인을 관리해야 하며 bypass 상태가 정상 운전조건으로 고착되지 않게 해야 한다.
- `hec_rail_hazard_context` (`must`): 철도 위험환경에서는 차량·설비의 이동, 속도·위치·진로권한, 제동·문·승강장 인터페이스, 전차선·전력, 선로변 환경과 사람 접근을 함께 고려하여 sensing·interlock·braking·isolation·alarm 대책을 구성한다.
- `hec_rail_uncertain_authority_response` (`must`): 철도에서 위치·속도·진로권한 또는 통신 신뢰성이 상실되면 기존 명령을 무기한 유지하기보다 적용 시스템의 안전원칙에 따라 movement inhibition, speed restriction, controlled braking 또는 local protected mode로 전환하는 방향을 검토해야 한다.
- `hec_power_generation_hazard_context` (`must`): 발전 위험환경에서는 고온·고압 증기·수계, 연료, 회전체, 전기설비와 보조계통의 에너지를 고려하여 trip, fuel/energy isolation, pressure relief path, cooling·lubrication 유지, 상태감시와 재기동 조건을 설계해야 한다.
- `hec_power_shutdown_auxiliaries` (`must`): 발전설비의 안전정지에서는 주에너지원 차단 후에도 coast-down, decay heat 또는 잔열, 윤활·냉각, seal, purge 등 필요한 보조기능이 일정 시간 유지될 수 있으므로 auxiliary power와 shutdown sequence를 함께 검증해야 한다.
- `hec_building_hazard_context` (`must`): 건축·시설 위험환경에서는 화재·연기, 피난동선, HVAC·댐퍼, 승강기, 비상전원, 급배수·침수, 접근통제와 점유인원을 고려하여 detection, smoke control, emergency power, equipment isolation과 안내·알람을 시나리오별로 구성한다.
- `hec_building_fire_smoke_scenario` (`must`): 화재·연기 제어에서 팬·댐퍼·문·승강기·가압설비의 safe state는 화재구획과 smoke-control scenario에 따라 달라질 수 있으므로 cause-and-effect와 실제 위치피드백으로 의도된 상태를 검증해야 한다.
- `hec_environmental_application_controls` (`important`): 온도·습도·진동·충격·먼지·수분·부식·EMI 같은 환경요인은 계측·제어기능과 배선·기구의 신뢰성을 저하시킬 수 있으므로 enclosure, material, mounting, segregation, shielding, conditioning, redundancy와 inspection 대책을 적용환경에 맞게 선택한다.
- `hec_alarm_operator_action_boundary` (`important`): Alarm과 HMI는 위험상태의 인지와 운전자 대응을 지원하지만 필요한 자동보호기능을 대체하지 않으며, alarm priority·response time·operator workload와 자동 trip 필요성을 hazard response time과 함께 판단해야 한다.
- `hec_verification_loss_scenarios` (`must`): 위험환경 제어대책은 정상기능 시험만으로 끝내지 않고 loss of power, loss of communication, sensor failure, stuck final element, bypass, restart와 같은 대표 고장·복구 시나리오를 Cause-and-Effect, FAT/SAT, functional test 또는 동등한 검증으로 확인해야 한다.
- `hec_maintenance_proof_moc` (`must`): 설비 운영 중에는 functional/proof test, bypass 이력, alarm·trip 이력, failure finding과 corrective action을 관리하고 logic·setpoint·sensor·final element·network·power 변경 시 MOC와 필요한 재검증을 수행해야 한다.
- `hec_legacy_retrofit_risk_priority` (`important`): 기존 설비 retrofit에서는 현재 fail action, relay/PLC logic, field wiring, power source, spare availability, shutdown window와 운영절차를 확인하고 위험도 높은 gap부터 단계적으로 개선하여 cost·downtime·legacy compatibility를 함께 관리한다.
- `hec_requirement_traceability` (`important`): 위험환경별 제어요소·대책은 applicable law, sector code/standard, owner requirement, hazard analysis와 design basis를 요구사항으로 추적하고 설계·시험·변경 문서와 연결해야 하며 특정 표준의 판년이나 숫자를 모든 산업에 공통값으로 단정해서는 안 된다.
- `hec_ownership_boundary` (`must`): 이 Topic은 비폭발 위험환경의 safe-state 선정과 fail-safe 제어대책을 소유한다. Zone/EPL/Ex marking·본질안전 상세는 hazardous_area_explosion_protection_intrinsic_safety_equipment_selection, EMC qualification 시험 깊이는 instrumentation_environmental_emc_emi_temperature_humidity_vibration_qualification, grounding·UPS 일반설계 깊이는 instrumentation_power_grounding_shielding_ups_ground_loop_emc, SIL/SIS lifecycle 깊이는 sis_sil_safety_software_independence_systematic_failure_verification_validation의 ownership이다.
<!-- END CANONICAL_FACT_ANCHORS_SYNC -->
