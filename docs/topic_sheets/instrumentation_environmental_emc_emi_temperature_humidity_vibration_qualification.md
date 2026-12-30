# 계측기 환경·EMC/EMI·온도·습도·진동 Qualification 및 검증

## 1. Topic identity

- Topic ID: `instrumentation_environmental_emc_emi_temperature_humidity_vibration_qualification`
- Criterion: `IC-2027-W-3-10`
- Lane: `SOFTWARE_LLM_LANE_A`
- Primary Question Type: `IMPLEMENTATION_EVALUATION`
- Difficulty: `FIELD_APPLICATION`
- Historical frequency: 사용하지 않음

## 2. 출제 의도

이 Topic은 “온도시험, 습도시험, 진동시험을 한다”는 항목 나열 문제가 아니다.

Qualification은 다음 chain으로 평가한다.

`Requirement → Test Plan/Setup → Stress Exposure → Functional Monitoring → Acceptance → Failure Analysis/Corrective Action → Re-test/Report`

핵심은 시험조건의 근거, 실제 사용상태를 대표하는 DUT configuration, 시험 중 기능감시, 합격기준과 failure closure evidence이다.

## 3. EMC와 EMI

EMC는 장비가 전자기 환경에서 요구기능을 수행하면서 주변에 과도한 방해를 주지 않는 적합성 개념이다.

EMI는 실제 기능에 영향을 주는 전자기 interference 현상이다.

따라서 EMC와 EMI를 같은 용어로 취급하지 않는다.

## 4. Emission과 Immunity

### Emission

DUT가 cable, enclosure 또는 power/I/O path를 통해 외부로 발생시키는 electromagnetic disturbance를 평가한다.

### Immunity

외부 electromagnetic disturbance가 DUT에 가해질 때 요구기능을 유지하는지 평가한다.

시험항목은 applicable requirement에 따라 conducted/radiated emission, RF immunity, ESD, EFT/burst, surge 및 전원/자기장 관련 immunity 등에서 선정한다.

모든 DUT에 모든 시험을 동일 test level로 적용하는 것이 원칙은 아니다.

## 5. Qualification requirement와 setup

시험 전에 다음을 정의한다.

- Applicable product / project / regulatory requirement
- DUT hardware / firmware / software revision
- Power supply
- I/O and load condition
- Cable type / length / termination
- Grounding / bonding
- Auxiliary equipment
- Operating mode
- Test severity / duration
- Monitoring point
- Acceptance criteria

시험 severity와 duration은 installation environment와 applicable requirement에서 추적되어야 한다.

## 6. DUT operating mode

시험은 idle 상태만 보는 것이 아니다.

Emission이 큰 상태와 susceptibility가 큰 상태를 포함하여 실제 기능을 대표하는 operating mode를 선정한다.

예:

- Sensor input active
- Analog output varying
- Digital communication active
- Relay / discrete I/O operating
- Controller computation / network traffic active

실제 장비 기능에 맞게 선택한다.

## 7. Pre-test baseline과 시험 중 monitoring

Stress 전에 기능 baseline을 확보한다.

- Output / accuracy
- Communication
- Alarm / status
- Reset history
- Visual condition
- 필요 시 insulation / calibration state

시험 중에는 다음을 감시한다.

- Output deviation
- Intermittent error
- Reset
- Communication loss
- Alarm
- Relay chatter
- Automatic recovery
- Manual intervention 필요 여부

시험 종료 후 전원 on/off만 확인하는 것은 충분하지 않다.

## 8. Acceptance criteria

합격기준은 시험 전에 정한다.

다음을 구분한다.

- 허용 가능한 temporary degradation
- Automatic recovery 허용 여부
- Manual intervention 허용 여부
- Safety / control function interruption 허용 여부
- 시험 후 residual degradation
- Calibration / accuracy shift 허용범위

Result를 본 뒤 acceptance criteria를 변경하면 qualification evidence의 신뢰성이 떨어진다.

## 9. Temperature qualification

Operating과 storage/non-operating temperature requirement를 구분한다.

확인사항:

- DUT self-heating
- Thermal stabilization
- Hot / cold condition
- Temperature gradient
- Operating function
- Post-stress calibration shift

Cycle, dwell, transition rate와 thermal shock 적용 여부는 applicable requirement에서 결정한다.

## 10. Humidity qualification

Humidity는 다음 failure mechanism을 유발할 수 있다.

- Insulation resistance 저하
- Leakage
- Corrosion
- Condensation
- Creepage / short risk
- Sensor / electronics drift

Condensing condition과 non-condensing condition을 동일하게 취급하면 안 된다.

시험 후에는 recovery 상태와 corrosion/insulation evidence를 확인한다. 건조 후 정상복귀했다고 해서 시험 중 temporary failure가 없었던 것으로 처리하지 않는다.

## 11. Vibration qualification

Vibration profile은 실제 환경과 applicable requirement에 따라 sine, resonance search/endurance 또는 random profile 등에서 선정한다.

핵심 setup:

- Axis
- Fixture
- Mounting torque
- DUT orientation
- Cable restraint
- Accelerometer / monitoring location

시험 중에는 다음을 확인한다.

- Intermittent contact
- Connector / terminal looseness
- Output noise
- Relay chatter
- Communication dropout
- Resonance symptom

시험 후에는 crack, fretting, fastener looseness, PCB/support damage와 calibration shift를 검사한다.

## 12. 시험장비와 uncertainty

Qualification evidence를 만드는 chamber, field probe, accelerometer, power analyzer와 functional measurement equipment는 필요한 calibration/verification 상태를 확인한다.

Pass/fail boundary에 가까운 결과는 measurement uncertainty, test equipment tolerance와 setup repeatability를 고려하여 margin을 평가한다.

## 13. Failure 처리

Qualification failure가 발생하면 다음 evidence를 확보한다.

1. Stress type / condition
2. Failure 발생 time
3. DUT operating mode
4. Waveform / log
5. Error code
6. Reset / recovery 상태
7. 재현조건

Root cause는 다음 chain으로 분석한다.

`Stress source → Coupling / Physical mechanism → Affected circuit/function → Symptom`

증상만 보고 filter, shielding, damping material을 임의 추가하는 방식은 부적절하다.

## 14. Corrective action과 Re-test

대책 적용 후에는 변경 영향범위를 평가한다.

실패했던 시험만 재시험할지, 관련 emission/immunity 또는 environmental qualification까지 다시 확인할지는 change impact와 risk를 근거로 결정한다.

Hardware, PCB, enclosure, connector/cable, firmware, filter/bonding 변경 후 이전 qualification pass를 자동 승계하지 않는다.

## 15. Qualification report

Report는 최소 다음 traceability를 갖는다.

- Requirement ID
- DUT serial / configuration / revision
- Firmware / software version
- Test setup
- Test equipment
- Calibration / verification status
- Test condition
- Deviation
- Raw / summary result
- Failure evidence
- Corrective action
- Re-test result
- Final disposition

## 16. Ownership boundary

### Topic 1 — Power / Grounding / Shielding / Field EMC

`instrumentation_power_grounding_shielding_ups_ground_loop_emc`

Plant의 EMI noise, ground loop와 field grounding/shielding 대책은 Topic 1이 소유한다.

Topic 3는 controlled qualification condition과 pass/fail evidence를 소유한다.

### Topic 2 — Physical installation

`instrumentation_installation_wiring_impulse_tubing_inspection_codes`

Cable route, gland, wiring, tubing과 field installation inspection은 Topic 2가 소유한다.

Topic 3는 qualification setup이 representative installation condition을 구현했는지 평가한다.

### Topic 4 — Hardware lifecycle

`control_hardware_lifecycle_panel_architecture_component_selection_production_verification`

HW architecture, component selection, prototype/production verification 전체 lifecycle은 Topic 4가 소유한다.

Topic 3는 environmental/EMC qualification evidence를 독립 소유한다.

### Topic 5 — Electronic error chain

`electronics_error_noise_drift_tolerance_aging_power_mitigation`

Component-level noise, drift, tolerance, aging, power variation error chain은 Topic 5가 소유한다.

Topic 3는 environmental stress 하 DUT function qualification을 소유한다.

## 17. 고득점 답안 조건

고득점 답안은 다음을 포함한다.

- EMC/EMI와 emission/immunity 구분
- Applicable requirement traceability
- Representative setup와 worst-case operating mode
- Pre-test baseline
- In-test monitoring
- Predefined acceptance criteria
- Temperature/humidity/vibration별 failure mechanism
- Failure evidence와 root-cause chain
- Corrective action / re-test / change impact
- Qualification report traceability
- Topic 1/2/4/5 boundary

## 18. Standard policy

실제 standard edition, severity, dwell time, sweep range, test level과 acceptance class는 제품군, 프로젝트와 관할 요구에 따라 달라질 수 있다.

따라서 이 Topic Pack은 출처 없는 특정 수치를 고정하지 않는다.

Historical frequency는 근거가 없으므로 사용하지 않는다.

<!-- BEGIN CANONICAL_FACT_ANCHORS_SYNC (auto-generated by scripts/sync_topic_sheets.py; do not edit manually) -->
## Canonical Fact Anchors Snapshot (`rubrics/topic_packs/instrumentation_environmental_emc_emi_temperature_humidity_vibration_qualification/fact_anchor.json`)

- **topic_id**: `instrumentation_environmental_emc_emi_temperature_humidity_vibration_qualification`
- **title_ko**: 계측기 환경·EMC/EMI·온도·습도·진동 Qualification 및 검증
- **question_type**: `IMPLEMENTATION_EVALUATION` | **difficulty**: `FIELD_APPLICATION` | **anchors**: `32`

- `ieeq_scope_chain` (`core`): 계측기 환경 Qualification은 사용환경과 적용 요구를 정의하고 시험항목·조건·DUT 상태·감시항목·합격기준을 정한 뒤 pre-test baseline→stress exposure→functional monitoring→post-test inspection→failure analysis/corrective action→re-test evidence로 적합성을 입증하는 과정이다.
- `ieeq_requirement_traceability` (`core`): Qualification 시험조건은 적용 제품규격, 프로젝트 specification, 설치환경과 equipment intended use에서 추적되어야 하며 근거 없이 severity나 duration을 임의 선정하지 않는다.
- `ieeq_emc_emi_distinction` (`core`): EMC는 장비가 허용 가능한 전자기 환경에서 과도한 방해를 발생시키지 않으면서 요구 기능을 수행하는 적합성 개념이고, EMI는 기능에 영향을 주는 전자기 간섭 현상을 의미하므로 두 용어를 동일 개념으로 취급하지 않는다.
- `ieeq_emission_immunity_distinction` (`core`): EMC qualification은 장비가 외부로 발생시키는 disturbance를 제한하는 emission과 외부 disturbance 하에서 기능을 유지하는 immunity를 구분하여 평가한다.
- `ieeq_emc_test_categories` (`core`): EMC 시험은 적용 요구에 따라 conducted/radiated emission, radiated/conducted RF immunity, ESD, EFT/burst, surge 및 전원·자기장 관련 immunity 같은 시험군에서 필요한 항목을 선택하며 모든 장비에 모든 시험을 동일 level로 적용하지 않는다.
- `ieeq_test_setup_representative` (`core`): EMC 시험구성은 적용 시험방법과 제품 요구에 따라 EUT 운전상태와 케이블 배치 등을 정한다. 전원·I/O·종단·접지·보조장비 등은 해당 방법과 설치 조건에서 관련된 항목만 기록하며, 모든 항목을 모든 시험의 보편 필수조건으로 보지 않는다.
- `ieeq_operating_mode_worst_case` (`core`): Qualification 중 DUT operating mode는 실제 기능을 대표하고 disturbance 발생 또는 susceptibility가 큰 상태를 포함하도록 선정하며, idle 상태 한 가지의 통과만으로 모든 운전모드를 대표한다고 보지 않는다.
- `ieeq_pretest_baseline` (`core`): Stress 적용 전에는 기능, output accuracy, communication, alarm/status, insulation/visual condition 등 필요한 baseline을 기록하여 시험 중·후 변화와 비교할 기준을 확보한다.
- `ieeq_in_test_monitoring` (`core`): Immunity·온도·습도·진동 시험에서는 단순히 시험 종료 후 전원이 켜지는지만 확인하지 말고 시험 중 요구기능, output deviation, reset, communication loss, alarm과 recovery behavior를 감시한다.
- `ieeq_acceptance_criteria_predefined` (`core`): 합격기준은 시험 전에 허용 가능한 기능저하, 자동 recovery 여부, 수동 intervention 허용 여부와 시험 후 residual degradation을 정의해야 하며 결과를 본 뒤 기준을 바꾸지 않는다.
- `ieeq_temperature_operating_storage` (`core`): 온도 적격성 시험은 사용(비포장)과 운송·보관(포장) 조건, 통전 여부 및 발열 시편 여부를 구분해 냉·건열 시험을 선정한다. 온도 변화 자체의 영향은 IEC 60068-2-1/-2의 안정상태 시험과 별도 방법으로 평가한다.
- `ieeq_temperature_transition_boundary` (`core`): 온도 환경시험의 종류와 수준은 제품의 운용·보관 조건 및 적용 요구에 따라 정한다. 특정 cycle이나 온도 변화율을 모든 계측기에 보편적으로 적용하지 않는다.
- `ieeq_humidity_failure_mechanisms` (`core`): Humidity stress는 insulation resistance 저하, leakage, corrosion, condensation에 따른 short/creepage risk와 sensor/electronics drift 같은 failure mechanism을 유발할 수 있으므로 기능과 외관을 함께 평가한다.
- `ieeq_condensation_condition` (`core`): Humidity qualification에서 condensation이 허용되는 시험인지 비응축 조건인지 구분해야 하며, 두 조건을 동일한 환경 stress로 취급하지 않는다.
- `ieeq_humidity_recovery_check` (`important`): 습도 노출 후에는 요구된 recovery period와 표면상태를 고려하여 기능·insulation·corrosion evidence를 확인하며 건조 후 정상복귀만으로 시험 중 일시 failure를 무시하지 않는다.
- `ieeq_vibration_sine_random` (`core`): Vibration qualification은 적용 환경에 따라 sine sweep/resonance search, endurance 또는 random vibration 등 필요한 profile을 선택하며 시험 profile과 axis는 requirement에 추적되어야 한다.
- `ieeq_vibration_mounting` (`core`): Vibration 시험의 fixture, mounting torque, orientation, cable restraint와 sensor location은 실제 설치조건을 대표해야 하며 fixture resonance나 과도한 cable support가 DUT 결과를 왜곡하지 않도록 한다.
- `ieeq_vibration_functional_monitor` (`core`): Vibration 중에는 intermittent contact, connector/terminal looseness, output noise, relay chatter, communication dropout과 structural resonance 징후를 기능감시 대상으로 포함한다.
- `ieeq_post_vibration_inspection` (`core`): Vibration 후에는 fastener/connector loosening, crack, fretting, cable/PCB/support damage와 calibration shift를 확인하여 단순 functional pass만으로 기계적 손상을 누락하지 않는다.
- `ieeq_combined_environment_interaction` (`important`): 온도·습도·진동·EMC stress는 실제 현장에서 상호 영향을 줄 수 있으므로 qualification 결과 해석 시 test sequence, preconditioning과 이전 stress의 누적 영향을 기록하고 필요 시 requirement 기반 combined/sequential verification을 고려한다.
- `ieeq_measurement_instrument_control` (`core`): Qualification에 사용하는 chamber, field probe, accelerometer, power analyzer와 functional measurement instrument는 필요한 calibration/verification 상태와 measurement range를 확인하여 test evidence의 신뢰성을 확보한다.
- `ieeq_uncertainty_margin` (`important`): Pass/fail 경계에 가까운 결과는 test equipment tolerance, setup repeatability와 measurement uncertainty를 고려하여 근거를 남기며 nominal reading 하나만으로 margin을 과대평가하지 않는다.
- `ieeq_failure_evidence_capture` (`core`): Qualification failure 시에는 stress level/time, DUT mode, waveform/log, error code, reset/recovery 상태와 재현조건을 보존하여 root cause analysis가 가능한 evidence를 확보한다.
- `ieeq_failure_root_cause` (`core`): Failure 분석은 source/stress→coupling or physical mechanism→affected circuit/function→observed symptom의 인과 chain으로 수행하고 증상만 보고 filter, shield, damping 재료를 임의 추가하지 않는다.
- `ieeq_corrective_action_retest` (`core`): Corrective action 후에는 변경 영향 범위를 확인하고 실패 시험의 재시험뿐 아니라 변경으로 영향을 받을 수 있는 관련 qualification을 risk 기반으로 재검증하여 closure evidence를 남긴다.
- `ieeq_qualification_vs_field_troubleshooting` (`core`): Qualification은 정의된 laboratory/test 조건에서 적합성을 입증하는 활동이고, 실제 plant의 EMI noise·ground loop 진단은 `instrumentation_power_grounding_shielding_ups_ground_loop_emc` Topic이 소유하므로 두 활동을 동일 절차로 취급하지 않는다.
- `ieeq_topic2_boundary` (`core`): Cable tray, gland, physical wiring, tubing과 field installation inspection은 `instrumentation_installation_wiring_impulse_tubing_inspection_codes` Topic이 소유하며, 본 Topic은 qualification setup이 승인된 representative installation condition을 재현하는지를 평가한다.
- `ieeq_topic4_boundary` (`core`): Hardware architecture, component selection, prototype·production verification의 전체 lifecycle은 `control_hardware_lifecycle_panel_architecture_component_selection_production_verification` Topic이 소유하며, 본 Topic은 그중 환경·EMC qualification evidence를 독립 소유한다.
- `ieeq_topic5_boundary` (`core`): 부품 tolerance, drift, aging, internal noise와 power variation의 component-level error chain은 `electronics_error_noise_drift_tolerance_aging_power_mitigation` Topic이 소유하며, 본 Topic은 환경 stress가 장비 기능에 미치는 qualification 결과를 소유한다.
- `ieeq_standard_edition_policy` (`core`): EMC·환경시험의 표준 edition, test level, severity, dwell time, sweep range와 acceptance class는 적용 규정·제품군·프로젝트 specification에서 결정되므로 출처 없이 특정 값을 고정하지 않는다.
- `ieeq_traceable_report` (`core`): Qualification report는 requirement ID, DUT configuration/serial or revision, software/firmware version, setup, test equipment, conditions, deviations, raw/summary result, failure/corrective action과 final disposition을 추적 가능하게 남긴다.
- `ieeq_change_control_requalification` (`core`): Hardware, PCB, enclosure, cable/connector, firmware 또는 filter/bonding 변경이 qualification 결과에 영향을 줄 수 있으면 변경 영향평가를 통해 requalification 범위를 결정하고 이전 pass를 자동 승계하지 않는다.
<!-- END CANONICAL_FACT_ANCHORS_SYNC -->
