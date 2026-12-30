# 최종제어요소의 SIL·SIS·ESD 밸브와 부분행정시험

## 1. Topic 정의

`final_control_element_sil_sis_esd_valve_partial_stroke_test`는 Safety Instrumented Function(SIF)의 Final Element subsystem을 다룬다.

Final Element는 logic solver의 trip output을 실제 공정 변화로 변환한다. 일반적으로 solenoid-operated valve, actuator, shutdown valve, position indication와 utility interface를 포함한다. Topic 15는 장치 선정 자체보다 **요구된 safe state를 demand 시점에 신뢰성 있게 달성하는가**를 평가한다.

## 2. 핵심 관계

SIS는 여러 SIF를 포함할 수 있다. 하나의 SIF는 sensor, logic solver와 final element로 구성된다. SIL은 개별 valve의 고정 등급이 아니라 SIF가 요구하는 risk reduction과 integrity requirement를 나타낸다.

따라서 Final Element 검증은 다음 순서로 진행한다.

1. Hazard analysis와 SRS에서 safe state와 allowable response time을 확인한다.
2. Valve, actuator, solenoid와 utility의 subsystem boundary를 정의한다.
3. Dangerous, safe와 spurious failure mode를 구분한다.
4. PFDavg 또는 PFH budget에서 Final Element의 기여를 평가한다.
5. Diagnostics, PST와 Full Stroke Proof Test의 detectable failure set을 정의한다.
6. Worst-case response time, bypass, restoration와 common cause를 검증한다.
7. Test·demand·maintenance 결과를 lifecycle assumption에 feedback한다.

## 3. Safe State와 Trip Action

Fail-close와 fail-open은 기계적 동작 방향이다. Safe State는 공정 위험분석 결과이다. 두 개념이 일치하지 않을 수 있다.

De-energize-to-trip은 power 또는 signal loss 시 trip을 유도하는 설계 철학이다. 그러나 spring energy, actuator pressure, solenoid vent path, shared utility와 process consequence를 함께 검토해야 한다.

## 4. Final-element Architecture

Typical chain은 다음과 같다.

`Logic Solver Output → Relay/Output Module → Solenoid Valve → Actuator → Shutdown Valve → Process Safe State`

각 component는 서로 다른 failure mode를 가진다.

- Solenoid: coil fault, sticking, blocked vent, wrong energization state
- Actuator: seal leakage, insufficient force, spring degradation, slow venting
- Valve: stiction, corrosion, deposit, wrong travel, seat leakage
- Utility: low air pressure, common power loss, frozen line, blocked exhaust
- Feedback: false position indication, switch misadjustment, diagnostic blind spot

## 5. PFDavg와 PFH

Low-demand mode의 단순 screening은 다음과 같다.

\[
\mathrm{PFD}_{avg}\approx \frac{\lambda_{DU}T_I}{2}
\]

이 식은 constant failure rate, low-demand mode, specified proof-test interval와 단순 restoration assumption에서만 사용한다.

High-demand 또는 continuous-mode의 단순 screening은 다음과 같다.

\[
\mathrm{PFH}\approx \lambda_{DU}
\]

Sensor, logic solver와 Final Element가 모두 성공해야 하는 series SIF는 independent assumption에서 다음과 같이 결합할 수 있다.

\[
\mathrm{PFD}_{series}
=1-\prod_i(1-\mathrm{PFD}_i)
\]

각 PFD가 충분히 작을 때만 단순 합을 approximation으로 사용한다.

## 6. Diagnostic Coverage와 Proof Test Coverage

Diagnostic Coverage는 online diagnostics가 검출하는 dangerous failure의 비율이다.

\[
DC=
\frac{\lambda_{DD}}
{\lambda_{DD}+\lambda_{DU}}
\]

Proof Test Coverage는 proof test가 otherwise undetected dangerous failure 중 검출 가능한 비율이다.

\[
PTC=
\frac{\lambda_{DU,PT}}
{\lambda_{DU,total}}
\]

두 coverage는 동일하지 않다. Detectable failure set과 test procedure를 연결해야 한다.

## 7. PST와 Full Stroke Proof Test

PST는 valve를 제한된 범위로 이동해 selected hidden failure를 검출한다. Stiction, movement initiation, selected solenoid-actuator path와 position feedback fault를 검출할 수 있다.

그러나 PST는 다음 항목을 완전히 검증하지 못할 수 있다.

- Complete travel와 end stop
- Full isolation 또는 depressurization
- Seat leakage
- Full-stroke response time
- 모든 solenoid·actuator·valve failure mode
- Final safe position에서의 process effect

PST coverage는 실제 시험 자극이 검출할 수 있는 고장모드에 한한다. 완전 행정 시험 또한 SRS의 격리·시트 누설 요구를 해당 절차가 실제로 확인한 경우에만 그 범위의 검증으로 인정한다.

PST residual dangerous-rate screening은 다음과 같다.

\[
\lambda_{DU,res}
=
\lambda_{DU}(1-C_{PST})
\]

이 식도 PST가 적용되는 failure subset에서만 사용한다.

## 8. Response Time

전체 SIF는 해당 위험 시나리오의 Process Safety Time(PST) 내에 요구 안전상태를 달성해야 한다.

Simple serial screening은 다음과 같다.

\[
t_{FE}
=
t_{SOV}
+t_{actuator}
+t_{valve}
\]

실제 dynamic overlap이 있으면 package measured response를 사용한다.

최종제어요소 시간이 SRS 또는 추적 가능한 설계 시간 예산에 별도로 할당된 경우 측정 응답시간을 해당 할당값과 비교한다. 할당시간이 양수일 때 상대 시간 여유는 다음과 같다.

\[
M_t=
\frac{t_{allow}-t_{measured}}
{t_{allow}}
\]

Worst-case instrument air pressure, maximum process load, extreme temperature, aged friction와 actual tubing volume에서 확인한다.

## 9. Common Cause와 Redundancy

Redundant valve를 추가해도 common cause가 자동으로 제거되지 않는다.

공통 원인은 다음과 같다.

- Shared instrument-air header
- Shared power 또는 output module
- 동일 fire·flood·temperature zone
- 동일 maintenance procedure와 human error
- 동일 design defect와 environmental contamination

Beta-factor screening은 다음과 같다.

\[
\lambda_{CCF}=\beta\lambda_D
\]

Beta는 universal constant가 아니다.

## 10. Bypass, Override와 Restoration

Bypass 또는 override 중에는 SIF risk reduction이 감소한다.

필수 관리항목은 다음과 같다.

- Authorization와 time limit
- Compensating protection
- Alarm와 operator communication
- Test permit와 impairment record
- Bypass removal
- Solenoid energization와 valve position 복구
- Independent restoration verification

## 11. Acceptance Evidence

Final Element acceptance는 SRS requirement와 trace해야 한다.

- Safe direction
- Trip response time
- Final position
- Required seat leakage
- Solenoid·actuator·valve chain
- Diagnostic alarm
- PST와 Full Stroke Proof Test coverage
- Bypass duration와 restoration
- As-found·repair·as-left result

Vendor SIL certificate나 FMEDA는 application assumption을 대신하지 않는다.

## 12. Lifecycle

Demand, proof test와 maintenance에서 발견된 failure를 다음 항목에 feedback한다.

- Failure-rate assumption
- Proof-test coverage와 interval
- PST interval와 stroke fraction
- Spare equivalence
- Procedure revision
- Training
- Management of Change
- Revalidation

## 13. Topic 경계

- Topic 1: actuator force·spring sizing
- Topic 3: deadband·stiction·generic response
- Topic 4: valve body·actuator taxonomy
- Topic 8: cavitation·flashing
- Topic 10: balanced trim·seal mechanics
- Topic 11: positioner·I/P·booster calibration
- Topic 12: valve signature·predictive diagnostics
- Topic 13: seat leakage·packing·emissions
- Topic 14: severe-service mechanical suitability
- Topic 16: complete package selection과 enterprise lifecycle

## 14. 답안 작성 순서

1. SIS·SIF·SIL 문맥과 Final Element 소유 범위를 정의한다.
2. Safe State와 valve-actuator-solenoid architecture를 설명한다.
3. Dangerous·safe·spurious failure mode를 구분한다.
4. PFDavg·PFH와 subsystem budget을 설명한다.
5. Diagnostics, PST와 Full Stroke Proof Test를 비교한다.
6. Response time, common cause와 bypass control을 설명한다.
7. Acceptance record, MOC와 lifecycle feedback을 제시한다.

## 15. 문항별 평가 범위

| Pattern | 핵심 평가 범위 |
|---|---|
| 1 | SIF/SIL 문맥과 final-element boundary·trip architecture; 개별 SIL certificate를 valve 등급으로 취급하지 않음 |
| 2 | PST와 full-stroke의 검출 failure set·coverage·한계 비교 |
| 3 | Demand mode에 맞춘 PFDavg 또는 PFH 계산, FE budget·interval·가정 |
| 4 | ESD valve·actuator·SOV·utility architecture; force/spring 상세는 Topic 1 handoff |
| 5 | Hazard/SRS safe state와 fail action/de-energize-to-trip, allowable response consistency |
| 6 | Dangerous/safe/spurious/hidden failure 및 diagnostic credit evidence |
| 7 | Proof-test program, interval·repair·restoration·bypass controls·records; SRS가 요구할 때만 seat leakage acceptance |
| 8 | 전체 SIF의 최악조건 응답과 시나리오별 PST 비교, 최종제어요소는 별도 할당값이 있을 때 그 값과 비교 |
| 9 | Bypass/override impairment, authorization, compensating measures, independent restoration 및 common cause |
| 10 | Vendor assumption, SRS acceptance, records, maintenance/MOC와 revalidation evidence |

전역 high-score·common-missing 조건은 해당 pattern에서만 적용한다. PST 문항에 PFD 계산을, PFD 문항에 bypass 운영관리 전체를, 모든 문제에 lifecycle 전체를 일괄 요구하지 않는다.

## Keytags

SIS, SIF, SIL, Final Element, ESD Valve, Safe State, PFDavg, PFH, Partial Stroke Test, Proof Test

<!-- BEGIN CANONICAL_FACT_ANCHORS_SYNC (auto-generated by scripts/sync_topic_sheets.py; do not edit manually) -->
## Canonical Fact Anchors Snapshot (`rubrics/topic_packs/final_control_element_sil_sis_esd_valve_partial_stroke_test/fact_anchor.json`)

- **topic_id**: `final_control_element_sil_sis_esd_valve_partial_stroke_test`
- **title_ko**: 최종제어요소의 SIL·SIS·ESD 밸브와 부분행정시험
- **question_type**: `IMPLEMENTATION_EVALUATION` | **difficulty**: `FIELD_APPLICATION` | **anchors**: `48`

- `final_element_role_in_sif` (`core`): Safety Instrumented Function (SIF)의 Final Element는 logic solver 출력에 따라 위험상태를 안전 상태로 바꾸도록 조작되는 valve 같은 장치다. 설치 구성에 따라 solenoid valve, actuator, positioner, power supply와 필요한 utility가 안전기능 경계에 포함될 수 있다.
- `system_sif_sil_context_boundary` (`core`): Safety Instrumented System(SIS), SIF와 Safety Integrity Level(SIL)의 시스템 수준 정의는 문맥으로 요약한다. Topic 15는 SIL 할당 이론 전체가 아니라 final-element subsystem의 위험감소 기여와 검증을 소유한다.
- `safe_state_process_hazard_basis` (`core`): Hazard analysis와 Safety Requirement Specification (SRS)은 process 위험에 맞는 보호시스템의 요구 동작과 safe state를 정하는 근거다. 따라서 valve의 fail-close 또는 fail-open을 보편적 safe state로 가정하지 않고 공정 요구와 대조한다.
- `deenergize_to_trip_energy_philosophy` (`core`): De-energize-to-trip은 신호 또는 전원 상실에 따라 trip action을 유도할 수 있지만, 전원·공압·유압 상실 시 실제 actuator 동작과 요구 process safe state가 일치하는지는 application별로 검증한다.
- `final_element_subsystem_boundary` (`core`): 최종제어요소 서브시스템의 경계는 SRS에 지정된 안전동작을 실제로 수행하는 장치와 그 동작에 필요한 인터페이스 및 유틸리티로 정한다. 격리와 감압은 안전동작의 예이며, 관련 구성요소나 의존성의 누락은 위험감소·응답시간·시험범위 평가에 영향을 줄 수 있다.
- `valve_actuator_solenoid_architecture` (`core`): ESD valve package는 valve body와 trim, actuator, solenoid-operated valve, position indication, accessories와 utility interface로 구성될 수 있다. 각 component의 failure mode와 testability를 분리해 평가한다.
- `utility_supply_and_shared_dependencies` (`core`): Protective system의 안전기능에 필요한 전기·공기·냉각수 등 utility는 보호시스템 범위에 포함하고, 적절한 무결성을 갖추어야 한다. 공유 utility는 독립성 및 공통원인 실패 평가에서 고려한다.
- `trip_signal_and_output_chain` (`core`): 트립 시에는 해당 구성의 논리 출력에서 최종제어요소 동작과 공정 효과까지 실제 경로를 추적한다. 공압식 밸브는 구성에 따라 출력 모듈 또는 릴레이, 솔레노이드, 액추에이터 및 밸브를 거친다. 신호 확인과 공정 안전상태 확인은 별도로 수행한다.
- `dangerous_failure_modes` (`core`): Dangerous failure에는 demand 시 이동 불가, 잘못된 방향 이동, 요구 시간 초과, required isolation 미달, solenoid sticking, actuator leakage와 hidden mechanical seizure가 포함될 수 있다.
- `safe_failure_and_spurious_trip` (`core`): Safe failure와 spurious trip은 위험감소 기능에는 보수적일 수 있지만 생산 중단과 secondary hazard를 유발할 수 있다. Dangerous failure와 별도로 분류하고 nuisance-trip consequence를 평가한다.
- `hidden_stuck_failure` (`core`): Valve가 정상 운전 위치에 장기간 머물면 corrosion, deposit, stiction, packing friction, actuator seal degradation와 linkage fault가 demand 전까지 숨을 수 있다. Hidden failure는 diagnostics와 proof test의 핵심 대상이다.
- `seat_leakage_as_safety_requirement` (`core`): Seat leakage는 모든 SIF에서 동일하게 중요하지 않다. SRS가 tight isolation, inventory limitation 또는 fire escalation 방지를 요구할 때 leakage acceptance를 final-element safety requirement로 포함한다.
- `actuator_force_margin_handoff` (`core`): Actuator thrust, torque, spring sizing와 breakaway margin은 Topic 1의 기계 설계 소유 범위이다. Topic 15에서는 worst-case utility와 process load에서 safe action과 response time이 달성되는지 acceptance evidence로 연결한다.
- `fail_action_vs_safe_state` (`core`): Fail action은 지정된 air, power 또는 신호 상실 시 장치의 동작·최종 상태(개방, 폐쇄, 유지 등)이고, Safe State는 hazard-based process requirement이다. 실제 공정 조건에서 안전상태 달성 여부를 SRS와 cause-and-effect로 확인한다.
- `failure_rate_partition_dd_du_sd_su` (`core`): Failure rate는 dangerous detected, dangerous undetected, safe detected와 safe undetected 등 분석 목적에 맞게 구분한다. PFDavg 또는 PFH 계산에는 적용 mode와 diagnostic assumption에 맞는 rate만 사용한다.
- `low_demand_pfdavg_contribution` (`core`): Low-demand SIF에서는 final element의 average probability of failure on demand(PFDavg) 기여를 평가한다. 단순식은 constant failure rate, low demand, specified proof-test interval과 coverage 가정에서만 사용한다.
- `high_continuous_demand_pfh_contribution` (`core`): High-demand 또는 continuous-mode에서는 dangerous failure frequency per hour(PFH) 관점이 필요하다. Low-demand PFDavg 식을 demand mode 확인 없이 그대로 적용하지 않는다.
- `series_subsystem_pfd` (`core`): Sensor, logic solver와 final element가 모두 성공해야 하는 series SIF에서 subsystem PFD를 결합한다. Exact independent expression과 small-probability approximation을 구분하고 dependency를 별도 검토한다.
- `final_element_budget_allocation` (`core`): SIL target을 component label로 대체하지 않는다. SIF 전체 PFDavg 또는 PFH budget에서 final element에 할당된 목표와 sensor·logic solver 기여를 함께 관리한다.
- `diagnostic_coverage_definition` (`core`): Diagnostic Coverage(DC)는 관련 dangerous failure 중 online diagnostic으로 검출되는 비율의 개념이다. Diagnostic test의 detectable failure set, detection latency, response와 repair action을 명시한다.
- `proof_test_coverage_definition` (`core`): Proof Test Coverage(PTC)는 proof test가 otherwise undetected dangerous failure 중 검출 가능한 비율이다. Procedure 이름이 아니라 failure-mode-to-test-step mapping으로 근거를 제시한다.
- `pst_coverage_definition` (`core`): Partial Stroke Test(PST) coverage는 PST가 검출할 수 있는 dangerous failure subset에 대한 coverage이다. Vendor value는 valve type, stroke fraction, instrumentation, test logic와 mission profile 가정을 확인한다.
- `pst_detectable_failure_set` (`core`): PST는 일부 sticking, solenoid 또는 actuator path fault, movement 시작 실패와 selected position-feedback fault를 검출할 수 있다. 실제 detectable set은 architecture와 procedure에 따라 달라진다.
- `pst_not_full_proof_test` (`core`): 부분행정시험은 실제 시험 자극으로 검출할 수 있는 고장모드에 한해 시험범위를 인정한다. 완전 행정, 요구 격리 및 시트 누설 검증은 SRS가 요구하는 성능과 고장모드를 해당 시험 절차가 실제로 확인하는 경우에만 인정한다.
- `full_stroke_proof_test_scope` (`core`): Proof-test 절차는 normal operation에서 드러나지 않은 dangerous failure를 검출하도록 설계하고, 예상 trip 조건에서의 시험과 적절한 주기의 end-to-end 시험을 포함한다. 시험 범위와 판정기준은 해당 SIF의 SRS와 안전한 절차에 맞춘다.
- `test_interval_and_repair_time` (`core`): PFD 또는 보호시스템의 failure rate는 proof-test 빈도와 시험이 이전에 숨겨진 고장을 검출하는 능력에 영향을 받는다. 진단으로 고장이 드러나는 고무결성 시스템의 failure-rate 성능은 repair time에도 영향을 받는다.
- `imperfect_test_residual_risk` (`core`): Imperfect proof test 후에도 검출되지 않는 dangerous failure가 남을 수 있다. Residual failure rate와 untested failure modes를 명시하고 실제 검출·복구 가능한 시험, 교체 또는 overhaul/mission time까지의 risk contribution을 평가한다. Full proof test도 coverage 100%를 자동으로 보장하지 않는다.
- `proof_test_procedure_repeatability` (`core`): Proof-test 절차는 성공·실패 판정기준과 안전한 시험 수행방법을 명시하고, 관리조치·운전제한·인원 역량을 고려한다. 시험 후에는 장비를 복구하고 필요한 proof test를 수행한다.
- `response_time_process_safety_time` (`core`): 전체 SIF는 해당 위험 시나리오의 Process Safety Time(PST) 내에 요구 Safe State를 달성해야 한다. 최종제어요소의 응답시간이 SRS 또는 추적 가능한 설계 시간 예산에 별도로 할당된 경우 해당 할당값을 검증한다. 시간 여유는 최악의 공급 조건, 공정 부하, 온도, 마찰 및 통신 지연 등 관련 지연을 고려하여 평가한다.
- `component_response_time_sum` (`core`): 간단한 serial chain에서는 solenoid delay, actuator pressurization 또는 venting time과 valve travel time을 합산해 final-element response를 screen할 수 있다. Overlap 또는 dynamic interaction이 크면 measured package response를 우선한다.
- `worst_case_trip_time` (`core`): Trip time acceptance는 normal workshop condition이 아니라 minimum utility pressure, maximum differential pressure, extreme temperature, aging friction와 actual tubing volume 등 worst credible condition을 반영한다.
- `deenergized_energized_test_condition` (`core`): Test는 normal energized state와 de-energized trip path, output module fault, loss of utility와 restoration path를 구분한다. 단일 manual stroke로 전체 trip path가 검증되었다고 판단하지 않는다.
- `bypass_override_inhibit_controls` (`core`): Bypass, override와 inhibit는 SIF의 risk reduction을 일시적으로 감소시킨다. Authorization, time limit, compensating measure, alarm, operator communication와 removal criterion을 관리한다.
- `impairment_alarm_and_permit` (`core`): 유지보수 중 SIS bypass가 불가피하면 절차에 동등한 안전수준 확보 방법을 명확히 하며, HSE는 임시 방벽과 작업허가를 예시한다. 유지보수 중 운전 제한과 보호계통 운전절차도 정한다.
- `restoration_independent_verification` (`core`): HSE 지침은 protective system의 운전절차에 override 승인·보안·기록·감시·검토·reset 관리가 포함되도록 하고, 유지보수 후 복구와 proof testing을 요구한다. 구체적 독립 확인 방식은 현장 절차에서 정한다.
- `common_cause_beta_factor_context` (`core`): Redundant final elements의 common-cause failure는 beta-factor 등 적용 가능한 방법으로 평가할 수 있다. Beta 값은 universal constant가 아니며 installation, environment, maintenance와 shared utility 근거가 필요하다.
- `redundancy_independence_boundary` (`core`): 1oo2 또는 2oo3 architecture의 위험감소 credit은 physical, electrical, pneumatic, environmental 및 maintenance 의존성과 common cause failure를 반영한 모델과 근거로 평가한다. 단순한 valve 수 증가만으로 independence를 증명할 수 없으며 완전 독립을 가정하지 않고 적용 표준의 별도 독립성 요구도 확인한다.
- `shared_air_power_environment` (`core`): 공유 utility, 환경 노출 또는 공통 maintenance procedure/personnel은 protective system 간 독립성에 영향을 줄 수 있으므로 공통원인 실패 평가에서 고려한다.
- `partial_stroke_test_risk_controls` (`core`): Online PST는 spurious trip, process disturbance, seat damage와 incomplete restoration 위험을 가진다. Stroke limit, permissive, rate limit, abort logic, operator notification와 post-test confirmation을 설계한다.
- `pst_interval_and_online_demand_exposure` (`core`): PST interval을 단축하면 selected hidden failures의 exposure를 줄일 수 있지만 test-induced failure와 operational burden이 증가할 수 있다. Coverage와 demand exposure를 함께 최적화한다.
- `diagnostic_credit_validation` (`core`): 온라인 진단과 운전 중 actuator monitoring은 일부 fault를 드러낼 수 있다. 예로 end-of-travel, 동작시간, brake performance, shaft speed 또는 torque를 감시할 수 있으며, 이 신호만으로 모든 dangerous failure의 검출을 주장하지 않는다.
- `valve_signature_pst_handoff` (`core`): Valve signature와 predictive diagnostics의 일반 원리는 Topic 12가 소유한다. Topic 15에서는 SIF final element에 credit을 부여할 수 있는지와 proof-test evidence로 사용할 수 있는지를 제한적으로 평가한다.
- `proof_test_records_traceability` (`core`): Proof-test record에는 asset identity, SIF tag, procedure revision, test date, as-found result, failure mode, repair, as-left result, bypass duration, restoration verification와 reviewer를 추적 가능하게 기록한다.
- `fmeca_fmeda_vendor_data_assumptions` (`core`): FMECA 또는 FMEDA와 vendor failure data는 device type, service, environment, useful life, proof-test coverage, diagnostic configuration와 repair assumption을 확인한다. Certificate만으로 application suitability를 보증하지 않는다.
- `systematic_capability_software_procedure` (`core`): Random hardware failure 계산과 별도로 specification, design, configuration, software, procedure와 human error의 systematic capability를 관리한다. PFDavg 수치만으로 systematic integrity를 증명할 수 없다.
- `maintenance_moc_spares` (`core`): SIS modification은 무단·부적절한 변경을 방지하고 안전기능·무결성 유지 여부를 검증하는 변경관리 절차로 통제한다. 유지보수에서는 불량·부적합 spare를 분리하고 유사 부품의 오교환을 방지하도록 spares를 관리한다.
- `acceptance_criteria_and_srs_traceability` (`core`): Safe direction, trip time, final position, leakage, diagnostic alarm, test coverage와 restoration criterion은 SRS requirement에 trace한다. Pass/fail은 측정 uncertainty와 test condition을 포함해 정의한다.
- `lifecycle_closed_loop_reverification` (`core`): 높은 diagnostic coverage를 주장하는 시스템에서는 실제 repair performance를 감시하고, 설계기준과 비교해 검토한다.
<!-- END CANONICAL_FACT_ANCHORS_SYNC -->
