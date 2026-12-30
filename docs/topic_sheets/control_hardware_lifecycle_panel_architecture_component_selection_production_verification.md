# 제어 Hardware Lifecycle·Panel Architecture·부품선정·생산검증

## 1. Topic identity

- Topic ID: `control_hardware_lifecycle_panel_architecture_component_selection_production_verification`
- Criterion: `IC-2027-W-3-9`
- Lane: `SOFTWARE_LLM_LANE_A`
- Primary Question Type: `IMPLEMENTATION_EVALUATION`
- Difficulty: `DESIGN_EVALUATION`
- Historical frequency: 사용하지 않음

## 2. 출제 의도

이 Topic은 제어반 부품을 나열하는 문제가 아니다.

Hardware를 반복 생산 가능한 engineering product로 만들기 위해 다음 lifecycle을 설명해야 한다.

`Requirement → Architecture/Interface → Component Selection → Design Verification → Manufacturability/Production Control → Production Verification → Configuration/Release`

핵심은 requirement traceability, 설계 margin, design verification와 production variation의 분리, configuration evidence이다.

## 3. Hardware requirement

Hardware requirement는 system requirement에서 hardware 책임을 분리한다.

주요 항목:

- Power input / consumption
- Analog / digital I/O
- Communication
- Electrical interface
- Isolation
- Performance
- Environment
- Reliability
- Maintainability
- Safety / application constraint
- Mechanical / enclosure interface
- Diagnostic / fault behavior

각 requirement는 architecture와 verification evidence까지 추적한다.

## 4. Panel / Product Architecture

Hardware architecture는 기능을 block으로 partitioning한다.

예:

- Power input / protection
- Power conversion / distribution
- Controller / processor
- Analog I/O
- Digital I/O
- Signal conditioning
- Communication
- Isolation
- Terminal / connector
- Enclosure / thermal

Partitioning의 목적은 interface를 명확히 하고 fault propagation, maintainability와 verification boundary를 관리하는 것이다.

## 5. Interface definition

각 interface는 다음을 정의한다.

- Signal type / range
- Electrical level
- Source / load capability
- Isolation
- Connector / terminal
- Communication physical layer
- Fault state
- 필요 시 timing / update condition

암묵적인 interface assumption은 prototype에서는 동작해도 양산 또는 현장 연결에서 문제를 만들 수 있다.

## 6. Power budget와 protection

Power budget은 nominal load만 계산하지 않는다.

- Normal load
- Peak / startup load
- Supply tolerance
- Conversion loss
- Protection device
- Future/design margin
- Branch capability

Power protection은 applicable requirement에 따라 overcurrent, short, reverse polarity, over/undervoltage, surge/transient 등의 위험을 다룬다.

Protection 자체가 정상전압강하나 nuisance trip을 만들지 않는지도 검토한다.

## 7. Component selection

Component selection은 nominal rating 비교만으로 끝나지 않는다.

다음을 통합하여 평가한다.

- Voltage / current / power rating
- Temperature / environment
- Derating
- Tolerance / accuracy requirement
- Interface compatibility
- Lifecycle / availability
- Second source 가능성
- Maintainability / replaceability
- Quality grade
- Safety / application requirement

### Derating

Derating은 component stress를 rating 한계에서 떨어뜨려 reliability margin을 확보하는 방법이다.

모든 component에 동일한 percentage를 적용하는 것이 아니다. Component type, manufacturer data와 applicable requirement에 따라 기준을 정한다.

## 8. Thermal과 physical layout

Thermal design은 다음을 고려한다.

- Component dissipation
- Power conversion loss
- Enclosure heat accumulation
- Ambient condition
- Airflow / cooling path
- Hotspot

Physical panel layout은 thermal만 보는 것이 아니다.

- Power/noise source와 sensitive I/O 배치
- Maintenance clearance
- Terminal access
- Cable entry
- Replaceability
- Functional partition

을 함께 고려한다.

## 9. I/O / Communication hardware

I/O module은 다음을 확인한다.

- Signal type / range
- Input loading
- Output drive
- Isolation
- Accuracy / resolution requirement
- Update requirement
- Diagnostics
- Fault state

Communication hardware는 protocol 논리와 구분하여 physical layer, media/connector, isolation, compatibility, port/recovery requirement를 확인한다.

## 10. Design Review

Design review는 문서 확인만 하는 행위가 아니다.

다음 설계 risk를 단계별로 확인한다.

- Requirement traceability
- Architecture / interface consistency
- Schematic
- BOM
- Layout
- Power margin
- Thermal margin
- Failure risk
- Testability
- Manufacturability
- Maintainability

Open action은 owner와 closure evidence를 남긴다.

## 11. Verification과 Validation

Verification:

`설계가 specified requirement대로 구현되었는가?`

Validation:

`최종 intended use와 상위 운용요구에 적합한가?`

두 개념은 연관되지만 동일하지 않다.

Hardware Topic에서는 requirement별 design verification evidence가 핵심이다.

## 12. Verification Plan

각 requirement에 대해 다음을 사전에 정의한다.

- Verification method
  - Analysis
  - Inspection
  - Test
  - Demonstration
- DUT configuration
- Test condition
- Acceptance criterion
- Evidence owner

시험결과를 본 뒤 기준을 맞추는 방식은 verification 신뢰성을 떨어뜨린다.

## 13. Prototype / Design Verification

Prototype은 architecture와 design margin을 검증하는 중요한 단계이다.

확인 예:

- Power
- I/O
- Interface
- Protection
- Fault response
- Thermal behavior
- Diagnostic path
- Requirement-specific function

그러나 prototype pass는 production readiness가 아니다.

Prototype은 production variation과 manufacturing process capability를 충분히 대표하지 않을 수 있다.

## 14. DFM / DFA

양산 전에 manufacturability와 assembly variation을 검토한다.

- Component orientation
- Assembly sequence
- Tool access
- Mistake proofing
- Inspection access
- Repetitive work variation
- Repair / rework

목표는 “조립 가능”이 아니라 “반복적으로 동일 품질로 생산 가능”이다.

## 15. BOM / Configuration

다음을 configuration baseline으로 관리한다.

- BOM
- Schematic
- Drawing
- PCB / panel revision
- Approved component/source
- Firmware dependency
- Manufacturing instruction
- Test configuration

생산 unit이 어느 revision으로 만들어졌는지 trace할 수 있어야 한다.

## 16. Production Control

Production control에는 다음이 포함된다.

- Incoming material identity / source 확인
- Controlled work instruction
- Process condition
- Tool status
- Required inspection
- Label / traceability
- Nonconformance handling

Crimp, torque, soldering, connector mating 등 품질에 영향을 주는 공정은 작업방법과 검사방법이 관리되어야 한다.

## 17. Production Verification

Production test의 목적은 design verification 전체를 반복하는 것이 아니다.

주요 목적은 제조변동, 오조립, 부품불량을 unit 수준에서 검출하는 것이다.

따라서 critical path에 대한 test coverage를 설계한다.

EOL/final production test의 예:

- Power-up
- Supply current
- I/O channels
- Communication ports
- Diagnostics
- Alarm
- Protection path
- 필요 시 calibration-related checks

Test result는 unit와 연결하여 추적한다.

## 18. Test Fixture

Production test fixture와 test software도 production quality를 만드는 측정시스템이다.

다음을 관리한다.

- Version
- Calibration / verification
- Known-good / reference check
- Change control

Fixture 문제를 DUT defect로 오판하거나 DUT defect를 놓치지 않게 해야 한다.

## 19. Nonconformance와 Rework

Production failure는 다음 chain으로 닫는다.

`Detect → Contain → Classify → Disposition → Rework → Reinspection/Retest → Closure`

임의 repair 후 정상 unit로 출하하지 않는다.

## 20. Change Impact와 Re-verification

다음 변경은 verification evidence에 영향을 줄 수 있다.

- Component substitution
- PCB/layout
- Panel wiring architecture
- Power design
- Connector
- Enclosure
- Manufacturing process

Impact assessment 결과에 따라 필요한 design verification, environmental requalification 또는 production test update 범위를 결정한다.

## 21. Release Gate

Hardware release 전에 다음을 확인한다.

- Open design action 없음
- Requirement verification gap 없음
- Unresolved critical nonconformance 없음
- Approved BOM/source
- Production-test coverage 완료
- Configuration baseline 완료
- Evidence package 완료

## 22. Ownership boundary

### Topic 1 — Power / Grounding / EMC mechanism

`instrumentation_power_grounding_shielding_ups_ground_loop_emc`

Grounding topology, shielding, ground loop와 EMC mechanism은 Topic 1이 소유한다.

Topic 4는 해당 requirement를 hardware architecture와 DV에 반영한다.

### Topic 2 — Field installation

`instrumentation_installation_wiring_impulse_tubing_inspection_codes`

Field cable/gland/wiring/tubing installation은 Topic 2가 소유한다.

Topic 4는 panel/product 내부 hardware implementation과 manufacturing을 소유한다.

### Topic 3 — Environmental / EMC Qualification

`instrumentation_environmental_emc_emi_temperature_humidity_vibration_qualification`

온도·습도·진동·EMC qualification 상세 시험은 Topic 3가 소유한다.

Topic 4는 qualification requirement/result를 hardware lifecycle release gate에 연결한다.

### Topic 5 — Electronics error chain

`electronics_error_noise_drift_tolerance_aging_power_mitigation`

Noise, drift, tolerance, aging, power variation의 detailed component-level error mechanism은 Topic 5가 소유한다.

Topic 4는 requirement 수준의 accuracy/tolerance margin과 component selection을 소유한다.

### Software lifecycle

`instrumentation_control_software_lifecycle_v_model_traceability_verification_validation`

Software V-model은 해당 Topic이 소유한다.

Topic 4는 hardware lifecycle을 소유한다.

### FAT / SAT / Commissioning

`control_software_project_engineering_documents_fat_sat_commissioning_acceptance`

Project FAT/SAT/commissioning acceptance는 해당 Topic이 소유한다.

Topic 4는 hardware design verification와 production verification을 소유한다.

## 23. 고득점 답안 조건

고득점 답안은 다음을 포함한다.

- Requirement traceability
- Architecture / interface
- Component selection / derating
- Power / thermal margin
- Verification vs validation
- Prototype ≠ production readiness
- DFM / DFA
- Configuration baseline
- Production test coverage
- Fixture/test software control
- Nonconformance / retest
- Change impact / release gate
- Adjacent Topic ownership boundary

## 24. Fixed-number policy

Specific derating percentage, design margin, production test limit와 standard edition은 component type, manufacturer data와 applicable project/product requirement에 따라 달라질 수 있다.

따라서 이 Topic Pack은 출처 없는 특정 수치를 고정하지 않는다.

Historical frequency는 근거가 없으므로 사용하지 않는다.

<!-- BEGIN CANONICAL_FACT_ANCHORS_SYNC (auto-generated by scripts/sync_topic_sheets.py; do not edit manually) -->
## Canonical Fact Anchors Snapshot (`rubrics/topic_packs/control_hardware_lifecycle_panel_architecture_component_selection_production_verification/fact_anchor.json`)

- **topic_id**: `control_hardware_lifecycle_panel_architecture_component_selection_production_verification`
- **title_ko**: 제어 Hardware Lifecycle·Panel Architecture·부품선정·생산검증
- **question_type**: `IMPLEMENTATION_EVALUATION` | **difficulty**: `DESIGN_EVALUATION` | **anchors**: `35`

- `chl_scope_chain` (`core`): 제어 Hardware Lifecycle은 요구사항을 hardware requirement로 분해하고 architecture·interface를 설계한 뒤 component selection, schematic/panel implementation, prototype/design verification, manufacturability·production control, production verification, configuration/release evidence로 추적하여 양산 가능한 설계 적합성을 입증하는 과정이다.
- `chl_requirement_traceability` (`core`): Hardware requirement는 전원, I/O, communication, performance, environment, reliability, maintainability, safety/application constraint와 mechanical/interface 조건을 식별하고 각 requirement가 설계요소와 verification evidence로 추적되어야 한다.
- `chl_architecture_partitioning` (`core`): Hardware architecture는 power/protection, controller/processing, analog·digital I/O, communication, isolation, terminal/interface, enclosure·thermal 영역을 기능별로 partitioning하여 fault propagation, maintainability와 verification boundary를 명확히 한다.
- `chl_interface_definition` (`core`): 각 hardware block 간 interface는 signal type/range, electrical level, source/load capability, isolation, connector/terminal, timing 또는 communication condition과 fault behavior를 정의하여 암묵적 interface assumption을 줄인다.
- `chl_power_budget` (`core`): Hardware power design은 normal/peak/startup load, supply tolerance, conversion loss, protection device와 future margin을 포함해 power budget을 작성하고 branch별 voltage/current capability와 brownout·fault response를 검증한다.
- `chl_power_protection` (`core`): Power input과 distribution에는 적용 requirement에 따라 overcurrent, reverse polarity, over/undervoltage, surge/transient, short-circuit 또는 branch isolation protection을 배치하고 protection coordination과 정상동작 영향도 함께 검토한다.
- `chl_component_selection_multicriteria` (`core`): Component selection은 nominal 기능만 맞추는 것이 아니라 electrical rating, temperature/environment, tolerance/accuracy requirement, derating margin, interface compatibility, availability/lifecycle, maintainability, quality grade와 application/safety requirement를 함께 평가한다.
- `chl_derating_rule` (`core`): Derating은 component stress를 rating 한계에서 충분히 떨어뜨려 reliability margin을 확보하는 설계수단이며 적용 비율은 부품종류·manufacturer data·프로젝트 requirement에 따라 정하므로 모든 부품에 하나의 고정 percentage를 적용하지 않는다.
- `chl_tolerance_stack_boundary` (`core`): Hardware selection 단계에서는 tolerance·accuracy budget이 requirement를 만족하는지 확인하되, noise·drift·aging·power variation이 측정오차로 전파되는 상세 component-level error chain은 `electronics_error_noise_drift_tolerance_aging_power_mitigation` Topic이 소유한다.
- `chl_obsolescence_availability` (`important`): 장기 운영 제어시스템의 component selection은 lifecycle status, second source 가능성, supply continuity와 replacement compatibility를 고려하여 단종이나 공급중단이 유지보수와 생산에 미치는 위험을 줄인다.
- `chl_thermal_design` (`core`): Panel/product thermal design은 component loss, enclosure 내부 heat accumulation, ambient condition, ventilation/cooling path와 hotspot을 고려하고 온도상승이 component rating·reliability를 침해하지 않는지 계산 또는 시험 evidence로 검증한다.
- `chl_panel_layout` (`core`): Panel architecture의 physical layout은 power/heat/noise source와 sensitive I/O, maintenance clearance, airflow, terminal accessibility, cable entry와 replaceability를 고려하여 functional partition과 physical arrangement가 일치하도록 구성한다.
- `chl_grounding_emc_boundary` (`core`): Grounding topology, shield termination philosophy, ground-loop mechanism과 EMC mitigation 원리는 `instrumentation_power_grounding_shielding_ups_ground_loop_emc` Topic이 소유하며, 본 Topic은 그 requirement를 panel/product architecture와 interface design에 반영하고 design verification에서 확인한다.
- `chl_field_installation_boundary` (`core`): Cable tray, gland, field wiring, impulse tubing과 site installation inspection은 `instrumentation_installation_wiring_impulse_tubing_inspection_codes` Topic이 소유하며, 본 Topic은 panel 내부 wiring/terminal architecture, manufacturable assembly와 product-level production verification을 소유한다.
- `chl_io_selection` (`core`): I/O module과 signal-conditioning hardware는 signal type/range, input impedance or loading, output drive, isolation, conversion accuracy/resolution, update requirement, diagnostic capability와 fault state를 application requirement에 맞게 선정한다.
- `chl_communication_interface` (`important`): Communication hardware는 physical layer, connector/media, isolation, port count, network load/throughput requirement, redundancy or recovery requirement와 field device compatibility를 확인하며 protocol software 기능과 hardware interface 책임을 구분한다.
- `chl_connector_terminal_selection` (`important`): Connector와 terminal은 current/voltage rating, conductor size, contact reliability, mating cycle, environmental condition, keying/polarity protection, serviceability와 production assembly error 가능성을 고려하여 선정한다.
- `chl_prototype_not_production` (`core`): Prototype의 기능시험 합격은 component availability, tolerance spread, assembly variation, process capability, production test coverage와 configuration control을 입증하지 않으므로 production readiness와 동일하지 않다.
- `chl_design_review` (`core`): Hardware design review는 requirement traceability, architecture/interface consistency, schematic/BOM/layout, power/thermal margin, failure risk, testability, manufacturability와 maintainability를 단계별로 검토하고 open action을 closure evidence로 관리한다.
- `chl_verification_plan` (`core`): Design verification plan은 각 hardware requirement마다 analysis, inspection, test 또는 demonstration 등 적절한 verification method와 DUT configuration, test condition, acceptance criterion, evidence owner를 사전에 정의한다.
- `chl_verification_vs_validation` (`core`): Verification은 설계가 명시된 requirement대로 구현되었는지를 확인하는 활동이고 validation은 최종 사용목적과 운용 요구에 적합한지를 확인하는 상위 활동이므로 두 용어를 동일하게 취급하지 않는다.
- `chl_prototype_design_verification` (`core`): Prototype/design verification에서는 power, I/O, interface, protection, fault response, thermal behavior, diagnostic path와 requirement-specific 기능을 시험하여 design margin과 failure mode를 확인하고 결과를 requirement에 trace한다.
- `chl_environmental_qualification_boundary` (`core`): 온도·습도·진동·EMC 시험의 구체적인 setup, stress category, monitoring과 pass/fail evidence는 `instrumentation_environmental_emc_emi_temperature_humidity_vibration_qualification` Topic이 소유하며, 본 Topic은 hardware lifecycle에서 해당 qualification requirement와 결과를 design release gate에 연결한다.
- `chl_dfm_dfa` (`core`): 양산 전에는 design for manufacturability/assembly 관점에서 부품 방향성, 접근성, 공구·작업공간, 조립순서, 오삽입 방지, 검사 가능성, 반복 작업 편차와 repair/rework 가능성을 검토한다.
- `chl_bom_configuration` (`core`): BOM, drawing, schematic, PCB/panel revision, firmware dependency와 approved component/source 정보는 configuration baseline으로 관리하여 생산된 unit이 어떤 설계 revision으로 만들어졌는지 추적 가능해야 한다.
- `chl_incoming_material_control` (`important`): Production control은 critical component와 assembly material의 part identity, approved source, revision, certificate/inspection requirement와 storage/handling 조건을 확인하여 잘못된 또는 미승인 부품 투입을 방지한다.
- `chl_work_instruction_process_control` (`core`): 생산 작업은 controlled drawing/BOM/work instruction에 따라 수행하고 crimp, torque, soldering, connector mating, labeling 등 품질에 영향을 주는 공정은 필요한 작업조건·검사방법·tool 상태와 operator evidence를 관리한다.
- `chl_production_test_coverage` (`core`): Production verification은 설계검증 전체를 반복하는 것이 아니라 제조변동·오조립·부품불량을 검출하도록 unit-level 검사와 functional test coverage를 정의하고 critical path가 실제로 검사되는지 확인한다.
- `chl_eol_test` (`core`): End-of-line 또는 final production test는 적용 product requirement에 따라 power-up, supply current, I/O channels, communication ports, diagnostics, alarms, protection path와 calibration-related checks 중 필요한 항목을 검증하고 unit-specific result를 기록한다.
- `chl_test_fixture_control` (`core`): Production test fixture와 test software는 version, calibration/verification 상태, known-good/reference check와 change control을 관리하여 fixture failure를 product defect로 오판하거나 반대로 defect를 놓치는 위험을 줄인다.
- `chl_nonconformance_rework` (`core`): Production nonconformance는 defect classification, containment, disposition, rework instruction, reinspection/retest와 recurrence prevention evidence를 남기고 임의 repair 후 정상 unit로 출하하지 않는다.
- `chl_fat_boundary` (`core`): FAT는 프로젝트·시스템 acceptance의 한 단계일 수 있으나 hardware requirement traceability, component/thermal margin, design verification와 production process capability 전체를 대체하지 않으며 전체 FAT/SAT/commissioning acceptance는 `control_software_project_engineering_documents_fat_sat_commissioning_acceptance` Topic이 소유한다.
- `chl_software_lifecycle_boundary` (`core`): Software requirement, implementation, software verification/validation과 V-model traceability는 `instrumentation_control_software_lifecycle_v_model_traceability_verification_validation` Topic이 소유하며, 본 Topic은 processor/I/O/interface/panel hardware lifecycle과 그 verification evidence를 소유한다.
- `chl_change_impact` (`core`): Component substitution, PCB/panel layout, power design, connector, enclosure 또는 manufacturing process 변경 시 requirement와 verified characteristic에 미치는 영향을 평가하여 필요한 design verification, environmental requalification 또는 production-test update 범위를 결정한다.
- `chl_release_gate` (`core`): Hardware release는 open design action, unresolved nonconformance, requirement verification gap, obsolete/unapproved BOM item 또는 production-test gap이 남아 있지 않은지 확인하고 승인된 configuration과 evidence package를 baseline으로 고정한 뒤 수행한다.
<!-- END CANONICAL_FACT_ANCHORS_SYNC -->
