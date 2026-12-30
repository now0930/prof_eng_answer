# 공정 압력·온도·유량·유체 및 수명주기를 고려한 제어밸브 선정 절차

`control_valve_selection_process_pressure_temperature_flow_media_lifecycle`

## 1. 핵심 정의

제어밸브 선정은 Cv 하나를 계산하거나 body type 하나를 고르는 작업이 아니다.
공정 요구조건을 완전하게 수집하고 전문 분석 결과를 통합하여 package를 결정하는 절차이다.
결정 결과는 datasheet, vendor evaluation, FAT·SAT, commissioning 및 수명주기 자료로 검증한다.

Topic 16은 통합 선정 프로세스를 소유한다.
Topic 1~15는 개별 물리와 전문 계산을 소유한다.

## 2. 전체 선정 흐름

1. Governing document와 tag·service boundary를 확정한다.
2. Minimum·normal·maximum·transient operating case matrix를 작성한다.
3. Pressure·temperature·flow·phase·composition 및 property basis를 검증한다.
4. Control·shutoff·leakage·fail action·response·safety 요구를 정의한다.
5. Topic 1~15의 sizing·damage·dynamics·safety 결과를 교차검증한다.
6. Body·trim·characteristic·material·actuator·accessory package를 비교한다.
7. Datasheet·requisition·vendor bid·deviation을 통제한다.
8. ITP·FAT·SAT·commissioning으로 성능을 인수한다.
9. Reliability·spares·lifecycle cost·field feedback·MOC를 폐루프로 관리한다.

## 3. Operating Case와 Process Data

| 구분 | 확인 항목 | 선정 영향 |
|---|---|---|
| 운전 case | minimum, normal, maximum, startup, shutdown, upset, cleaning | governing Cv, ΔP, travel, temperature와 load 결정 |
| 압력 | reference, 위치, static head, line loss, design pressure | sizing, class, actuator load, choking 영향 |
| 온도 | normal, transient, heat soak, ambient, tracing | material, clearance, packing, actuator·accessory 영향 |
| 유량 | mass·volume, standard·actual, uncertainty | capacity, turndown, velocity와 energy 영향 |
| 유체 | phase, composition, density, viscosity, vapor pressure | equation, cavitation, corrosion와 sealing 영향 |
| 입자·오염 | size, shape, concentration, fouling, cleaning | body·trim geometry, material과 maintenance 영향 |

표준·재질 근거의 범위: ASME B16.34-2025는 적용 대상 신규 valve construction의 pressure-temperature ratings, materials, dimensions, examination, testing 및 marking을 다룬다. 적용 scope를 확인하고 flange·배관 전체 rating 규정으로 확대하지 않는다. Emerson Control Valve Handbook §5.19의 예에서는 valve-body 재질을 pressure, temperature, 유체의 부식성·침식성과 연계하고 erosion/corrosion 저항 간 trade-off가 가능함을 설명한다. 이는 body selection 사례이며 trim·stem·seat 등 전체 재질 적합성 checklist는 아니다.

## 4. 기능 요구조건

- Control objective와 required response
- Installed turndown, authority, gain과 travel distribution
- Shutoff differential pressure와 required leakage
- Fail-open, fail-close 또는 fail-in-place
- Loss of air, power, signal과 stored energy
- Noise, vibration, emissions, hazardous area와 regulatory requirement
- SIS·ESD 적용 시 safe state, PFDavg·PFH, response와 proof-test requirement

## 5. Topic 1~15 결과 통합

- **Topic 1** `control_valve_fluid_forces_unbalance_friction_actuator_sizing_fail_safe`: Actuator force, friction, spring sizing and fail-safe mechanics
- **Topic 2** `control_valve_characteristics_inherent_installed_equal_percentage_linear_quick_opening`: Inherent and installed flow-characteristic theory
- **Topic 3** `control_valve_deadband_stiction_response_time_positioner_dynamic_performance`: Deadband, stiction and dynamic-response testing
- **Topic 4** `control_valve_types_globe_rotary_body_actuator_selection`: Valve-body and actuator taxonomy
- **Topic 5** `control_valve_authority_rangeability_gain_installed_performance`: Authority, installed gain, rangeability and turndown
- **Topic 6** `control_valve_sizing_cv_kv_reynolds_liquid_selection`: Liquid Cv, Kv, Reynolds and piping-factor calculation
- **Topic 7** `control_valve_gas_sizing_choked_flow_critical_pressure_ratio`: Gas sizing, expansion factor and choked pressure ratio
- **Topic 8** `control_valve_cavitation_flashing_choked_flow_damage_prevention`: Cavitation, flashing and liquid choking physics
- **Topic 9** `control_valve_noise_aerodynamic_hydrodynamic_low_noise_trim`: Aerodynamic and hydrodynamic noise prediction
- **Topic 10** `balanced_trim_unbalanced_trim_structure_sealing_applications`: Balanced and unbalanced trim structure and seal mechanics
- **Topic 11** `control_valve_positioner_ip_converter_booster_accessories_calibration`: Positioner, I/P, booster and accessory calibration
- **Topic 12** `smart_positioner_diagnostics_valve_signature_predictive_maintenance`: Valve signature and predictive-diagnostics detail
- **Topic 13** `control_valve_seat_leakage_shutoff_class_packing_fugitive_emissions`: Seat leakage, shutoff class, packing and fugitive emissions
- **Topic 14** `control_valve_severe_service_high_low_flow_temperature_cryogenic_particles`: High-low flow, temperature, cryogenic and particle severe service
- **Topic 15** `final_control_element_sil_sis_esd_valve_partial_stroke_test`: SIF final-element architecture, PFDavg, PST and proof-test verification

통합 시에는 결과값만 받지 않는다.
입력 case, units, assumption, correction, margin, limitation, reviewer와 evidence를 함께 확인한다.

## 6. Package 선정 Matrix

| Package 요소 | 주요 기준 | 대표 위험 |
|---|---|---|
| Body·flow path | capacity, recovery, solids, piping, access | oversizing, erosion, plugging, removal 불가 |
| Trim·characteristic | installed gain, travel, damage, stability | hunting, low-travel control, wear |
| Material·sealing | composition, temperature, corrosion, leakage | corrosion, galling, external release |
| Actuator | worst-case load, minimum supply, fail action, speed | fail-to-move, slow trip, insufficient shutoff |
| Accessories | response, capacity, diagnostics, hazardous area | interaction failure, restriction, false feedback |
| Installation | orientation, piping load, support, drain·vent, access | vibration, trapped fluid, maintenance delay |

Mandatory requirement를 만족하지 못한 후보는 weighted score로 보상하지 않는다.
Uncertainty와 contingency는 분리하고 double margin을 방지한다.

## 7. Datasheet와 Vendor Evaluation

- 동일 datasheet revision과 case basis로 vendor bid를 비교한다.
- Vendor sizing의 inputs, units, correction, warnings와 proprietary coefficient를 확인한다.
- Deviation은 requirement ID, impact, risk, owner와 approval로 관리한다.
- Guaranteed capacity, leakage, response, material, noise, delivery와 support를 구분한다.
- Purchase 이후 model, material, firmware, setpoint와 drawing 변경을 configuration control한다.

## 8. FAT·SAT·Commissioning

- FAT: pressure boundary, leakage, stroke, fail action, accessories, response와 documents
- SAT: actual wiring, air supply, logic, interlock, command와 feedback
- Commissioning: actual process에서 travel, oscillation, response, noise, cavitation과 control objective
- As-built: final datasheet, drawing, configuration, calibration, records, spares와 maintenance instruction

FAT는 SAT와 commissioning을 대체하지 않는다.

## 9. Reliability와 Lifecycle

- Availability는 MTBF와 MTTR뿐 아니라 bypass와 online repair 가능성을 포함한다.
- Spare는 installed population 비율이 아니라 criticality, lead time와 interchangeability로 정한다.
- Lifecycle cost는 purchase, energy, maintenance, downtime, service life와 disposal을 포함한다.
- Field failure, diagnostics, as-found·as-left와 vendor notice를 MOC와 revalidation에 반영한다.

## 10. Screening Formula

### `capacity_utilization`

- 식: \(U_C = C_{v,\mathrm{required}}/C_{v,\mathrm{rated}}\)
- 적용: Rated capacity가 양수일 때 required capacity가 catalog·selected capacity에서 차지하는 비율이다.
- 회귀 예: `capacity_utilization(80, 100)=0.8`

### `capacity_margin`

- 식: \(M_C = (C_{v,\mathrm{rated}}-C_{v,\mathrm{required}})/C_{v,\mathrm{required}}\)
- 적용: Required capacity가 양수일 때 capacity 여유를 required 기준으로 표현한다.
- 회귀 예: `capacity_margin(100, 80)=0.25`

### `installed_range_requirement`

- 식: \(R_{\mathrm{req}} = Q_{\max,\mathrm{req}}/Q_{\min,\mathrm{req}}\)
- 적용: Required minimum flow가 양수일 때 필요한 installed flow range를 계산한다.
- 회귀 예: `installed_range_requirement(100, 5)=20`

### `range_margin`

- 식: \(M_R = (R_{\mathrm{available}}-R_{\mathrm{required}})/R_{\mathrm{required}}\)
- 적용: Required range가 양수일 때 available range의 상대 여유를 평가한다.
- 회귀 예: `range_margin(30, 20)=0.5`

### `valve_authority_handoff`

- 식: \(a = \Delta P_v/(\Delta P_v+\Delta P_{\mathrm{other}})\)
- 적용: Topic 5 hand-off 식이며 두 압력손실 합이 양수인 동일 operating case에서 적용한다.
- 회귀 예: `valve_authority(40, 60)=0.4`

### `hydraulic_energy_loss_power`

- 식: \(P_{\mathrm{loss}} = \Delta P\,Q\)
- 적용: 압력차와 actual volumetric flow를 일관된 SI 단위로 사용할 때 W 단위 hydraulic power loss를 계산한다.
- 회귀 예: `hydraulic_power(200000, 0.01)=2000`

### `availability`

- 식: \(A = MTBF/(MTBF+MTTR)\)
- 적용: Repairable steady-state approximation에서 MTBF가 양수이고 MTTR이 음수가 아닐 때 적용한다.
- 회귀 예: `availability(990, 10)=0.99`

### `expected_downtime_cost`

- 식: \(C_D = f\,t_D\,c_D\)
- 적용: 분석기간 내 failure frequency, mean downtime 및 downtime cost rate의 곱이다.
- 회귀 예: `downtime_cost(2, 5, 1000)=10000`

### `discounted_lifecycle_cost`

- 식: \(LCC = \sum_{t=0}^{N} C_t/(1+r)^t\)
- 적용: 기간별 현금흐름과 discount rate의 시점·통화·실질 또는 명목 기준을 일치시킨다.
- 회귀 예: `discounted_cost([1000,110],0.1)=1100`

### `weighted_selection_score`

- 식: \(S = \sum_i w_i s_i\)
- 적용: Mandatory gate 통과 후 정규화된 non-negative weight의 합이 1일 때 후보 비교에 사용한다.
- 회귀 예: `weighted_score([0.6,0.4],[80,90])=84`

### `requirement_coverage`

- 식: \(C_R = N_{\mathrm{verified}}/N_{\mathrm{applicable}}\)
- 적용: Applicable requirement 수가 양수이고 verified 수가 범위 내일 때 적용한다.
- 회귀 예: `requirement_coverage(45,50)=0.9`

### `deviation_closure_rate`

- 식: \(C_D = N_{\mathrm{closed}}/N_{\mathrm{total}}\)
- 적용: Total technical deviation 수가 양수이고 closed 수가 범위 내일 때 적용한다.
- 회귀 예: `deviation_closure_rate(18,20)=0.9`

## 11. 실무 답안 작성 순서

1. 선정 목적, tag·service boundary, governing document와 requirement register를 정의한다.
2. Minimum·normal·maximum·transient case와 pressure·temperature·flow·phase·composition envelope를 정리한다.
3. Control, shutoff, leakage, fail action, response, safety, environmental 및 regulatory requirement를 정의한다.
4. Topic 1~15의 sizing, characteristic, dynamics, damage, leakage, severe-service 및 SIS 결과를 교차검증한다.
5. Body, trim, characteristic, flow direction, material, actuator, accessory와 installation을 trade-off한다.
6. Datasheet, requisition, vendor bid, sizing assumption, deviation, guarantees와 configuration을 통제한다.
7. ITP, material traceability, FAT, SAT, loop check, commissioning 및 installed-performance acceptance를 수행한다.
8. Reliability, availability, maintainability, spares, obsolescence, energy, downtime 및 lifecycle cost를 평가한다.
9. As-built baseline, field failure, diagnostics, as-found·as-left, MOC와 periodic revalidation을 폐루프로 관리한다.

## 12. 고득점 기준

| Pattern | 적용할 평가 초점 |
|---|---|
| 1 | 전체 선정 workflow와 각 단계의 traceable handoff; 31개 Anchor를 각각 독립 가점조건으로 요구하지 않음 |
| 2–3 | 질문이 명시한 process data 또는 operating case의 completeness 및 기준/단위 |
| 4 | body·trim·characteristic·flow direction과 공정·제어 요구의 연결 |
| 5 | 전문 계산결과를 공통 case·mandatory gate에 맞춰 후보 간 비교; 각 specialist의 계산 자체는 재수행하지 않음 |
| 6 | actuator/accessory의 worst-case load·supply·fail action·response 통합 |
| 7 | material/sealing이 유체·온도·압력·부식·emission 조건에 적합한지 |
| 8–9 | datasheet/requisition 또는 vendor bid/deviation/assumption의 추적성과 검증 |
| 10 | FAT·SAT·commissioning 각각의 acceptance evidence와 설치 후 검증 |
| 11–12 | lifecycle 비용/신뢰성 평가 또는 현장실패·MOC·재검증 feedback |

질문 밖인 다른 pattern의 상세 내용이 누락되어도 감점하지 않는다. Pattern 1만 전체 절차 문제이며, 이 경우에도 전문 계산값 자체보다 입력·가정·결과·한계의 추적 가능한 handoff를 평가한다.

## 13. 대표 오답

- 오답: 정상 유량 한 점만 맞으면 모든 운전조건에서 적합한 밸브다.
  - 교정: Minimum·normal·maximum·startup·shutdown·upset 등 governing case matrix를 검증해야 한다.
- 오답: Vendor가 선정한 뒤 datasheet를 작성해도 선정 품질에는 영향이 없다.
  - 교정: Datasheet는 vendor 비교 전 요구조건과 case basis를 고정하는 핵심 입력 문서다.
- 오답: Vendor sizing software 결과는 독립 검토 없이 승인할 수 있다.
  - 교정: 입력·units·correction·warning·assumption과 guarantee basis를 독립 검토한다.
- 오답: 배관 line size와 동일한 밸브 size를 선택하면 된다.
  - 교정: Valve size는 required Cv, controllability, velocity, noise, reducer 영향과 installation을 종합하여 정한다.
- 오답: Cv가 클수록 capacity margin이 커져 항상 안전하다.
  - 교정: Oversizing은 저 travel, gain 증가, hunting 및 shutoff·response 문제를 만들 수 있다.
- 오답: 모든 계산에 margin을 많이 더할수록 더 좋은 선정이다.
  - 교정: Uncertainty와 contingency를 분리하고 double margin 및 operability 손실을 방지한다.
- 오답: Catalog rangeability가 required Qmax/Qmin보다 크면 installed turndown이 보장된다.
  - 교정: Installed characteristic, authority, gain, minimum controllable flow와 travel distribution을 검증한다.
- 오답: Equal-percentage 또는 linear라는 이름만으로 제어성이 결정된다.
  - 교정: System pressure distribution과 installed characteristic이 실제 제어성을 결정한다.
- 오답: Normal operating pressure만으로 body class를 선정한다.
  - 교정: Design pressure·temperature envelope, material group, transient와 applicable code를 사용한다.
- 오답: 유체 이름만 같으면 재질도 동일하게 선정할 수 있다.
  - 교정: Composition, concentration, temperature, velocity, contaminants와 cleaning chemical을 확인한다.
- 오답: Liquid와 gas는 같은 sizing 식과 동일 correction을 적용한다.
  - 교정: Phase별 equation, compressibility, expansion, vapor pressure 및 choking domain을 구분한다.
- 오답: Inlet이 liquid이면 valve 내부의 flashing 또는 two-phase 가능성은 무시할 수 있다.
  - 교정: Pressure·temperature path와 phase-change consequence를 검증한다.

## 14. Key Tags

control valve selection, process design basis, operating case matrix, datasheet, vendor bid evaluation, valve body trim actuator package, FAT SAT commissioning, lifecycle cost, reliability maintainability, MOC revalidation

<!-- BEGIN CANONICAL_FACT_ANCHORS_SYNC (auto-generated by scripts/sync_topic_sheets.py; do not edit manually) -->
## Canonical Fact Anchors Snapshot (`rubrics/topic_packs/control_valve_selection_process_pressure_temperature_flow_media_lifecycle/fact_anchor.json`)

- **topic_id**: `control_valve_selection_process_pressure_temperature_flow_media_lifecycle`
- **title_ko**: 공정 압력·온도·유량·유체 및 수명주기를 고려한 제어밸브 선정 절차
- **question_type**: `COMPARE_SELECTION` | **difficulty**: `FIELD_APPLICATION` | **anchors**: `52`

- `selection_process_ownership` (`core`): Topic 16은 제어밸브의 개별 물리 계산을 반복하지 않고 공정 요구조건, specialist Topic Packs 전문 분석 결과, 구매·검사·시운전 및 수명주기 자료를 하나의 추적 가능한 선정 의사결정으로 통합한다.
- `governing_document_hierarchy` (`core`): 선정 기준은 Process Design Basis, PFD, P&ID, control narrative, cause-and-effect, SRS, line list, equipment data 및 회사·법규 기준의 개정번호와 우선순위를 확인하여 충돌 없이 적용한다.
- `process_design_basis_traceability` (`core`): 각 선정 입력과 결과는 원 요구 문서, 계산서, datasheet 항목, vendor 응답, 시험 기준 및 최종 승인 근거까지 양방향으로 추적할 수 있어야 한다.
- `tag_service_boundary` (`core`): 밸브 tag별 service boundary는 upstream·downstream equipment, bypass, isolation, recirculation, control-loop 역할 및 정상·비정상 유로를 포함하여 정의한다.
- `stakeholder_requirement_integration` (`core`): Process, piping, instrument, mechanical, safety, operation, maintenance 및 procurement 요구를 동일한 requirement register에서 통합하고 담당자와 승인 상태를 지정한다.
- `requirement_classification_mandatory_preferred` (`core`): 요구조건은 mandatory, preferred, optional 및 information으로 분류하여 필수 불충족과 최적화 대상의 우선순위를 구분한다.
- `operating_case_matrix` (`core`): 운전조건은 case별로 유량, upstream·downstream pressure, temperature, phase, composition, property source, 지속시간 및 발생빈도를 행렬로 관리한다.
- `minimum_normal_maximum_cases` (`core`): Minimum, normal 및 maximum case는 단일 유량 열이 아니라 각 case의 동시 pressure drop, fluid property, required travel 및 control objective와 함께 평가한다.
- `startup_shutdown_upset_cleaning_cases` (`core`): Startup, shutdown, upset, depressuring, recycle, cleaning, flushing 및 standby 전환 조건은 정상 case와 별도로 선정·검증한다.
- `pressure_reference_consistency` (`core`): 압력은 absolute 또는 gauge 기준, upstream·downstream 위치, static head 및 line-loss 포함 여부를 명시하여 sizing과 pressure-rating 입력을 혼동하지 않는다.
- `temperature_envelope_and_thermal_transient` (`core`): 온도 선정 범위는 정상 온도뿐 아니라 startup 열충격, cooldown, heat soak, ambient extreme 및 tracing·insulation 영향을 포함한다.
- `flow_basis_and_uncertainty` (`core`): 유량은 mass 또는 volumetric basis, standard 또는 actual condition, measurement uncertainty 및 design contingency를 구분하고 중복 margin을 방지한다.
- `fluid_phase_composition_properties` (`core`): 유체 자료는 liquid·gas·steam·two-phase 구분, composition 범위, density, viscosity, vapor pressure, critical properties, compressibility 및 solids 함량을 case별로 확인한다.
- `solids_fouling_corrosion_contaminant` (`core`): 입자 크기·형상·농도, fouling·polymerization 경향, corrosive species, moisture, contaminants 및 cleaning medium은 geometry와 material 선정 입력으로 관리한다.
- `control_objective_and_loop_dynamics` (`core`): 선정은 유량 통과만 확인하지 않고 pressure·flow·level·temperature 등 control objective, process gain, dead time, disturbance 및 required response를 반영한다.
- `rangeability_turndown_travel_distribution` (`core`): Required turndown은 Qmax/Qmin만 계산하지 않고 `control_valve_characteristics_inherent_installed_equal_percentage_linear_quick_opening`·5의 installed characteristic, authority, gain 및 min·normal·max travel distribution과 함께 검증한다.
- `shutoff_leakage_fail_action` (`core`): Shutoff differential pressure, required leakage, isolation objective, flow direction, fail action 및 loss-of-air·power·signal 상태를 하나의 기능 요구로 정의한다.
- `safety_environmental_regulatory_requirements` (`core`): Pressure containment, fire-safe, fugitive emission, hazardous area, noise, SIL·SIF·ESD, environmental release 및 적용 법규 요구를 selection matrix에 포함한다.
- `response_time_and_availability_requirement` (`core`): Stroke·trip·settling response, allowable downtime, required availability, repair-time target 및 bypass 허용조건을 명시하여 actuator와 maintenance 전략에 반영한다.
- `specialist_calculation_handoff` (`core`): specialist Topic Packs의 계산 결과는 입력 조건, 적용 식·표준, 가정, margin, limitation 및 reviewer 상태를 포함한 hand-off record로 인수한다.
- `liquid_gas_sizing_cross_check` (`core`): `control_valve_sizing_cv_kv_reynolds_liquid_selection`·7의 liquid 또는 gas sizing 결과는 phase, units, correction factor, choking domain, vendor sizing sheet 및 governing case가 일치하는지 교차검증한다.
- `authority_installed_characteristic_cross_check` (`core`): `control_valve_characteristics_inherent_installed_equal_percentage_linear_quick_opening`·5의 inherent·installed characteristic, valve authority, installed gain 및 rangeability 결과가 실제 system pressure distribution과 일치하는지 확인한다.
- `cavitation_flashing_noise_velocity_cross_check` (`core`): `control_valve_cavitation_flashing_choked_flow_damage_prevention`·9의 cavitation, flashing, liquid·gas choking, aerodynamic·hydrodynamic noise, outlet velocity 및 vibration 결과를 body·trim·piping 결정과 연결한다.
- `severe_service_and_material_cross_check` (`core`): `balanced_trim_unbalanced_trim_structure_sealing_applications`·13·14의 trim balance, sealing, leakage, packing, temperature, cryogenic, particle, erosion 및 corrosion 결과를 service-specific selection에 반영한다.
- `final_element_sis_esd_cross_check` (`core`): Topic 15가 적용되는 경우 safe state, final-element boundary, PFDavg·PFH budget, response time, PST·proof-test 및 bypass requirement를 일반 control-valve 선정과 구분하여 통합한다.
- `selection_matrix_tradeoff` (`core`): 후보안은 capacity, controllability, damage risk, safety, emissions, maintainability, delivery, cost 및 evidence quality를 공통 척도로 비교하며 필수조건 미충족안은 가중점수로 보상하지 않는다.
- `uncertainty_margin_and_double_margin` (`core`): Process uncertainty, calculation uncertainty, manufacturer tolerance 및 project contingency를 분리하여 기록하고 동일 위험에 margin을 중복 적용하지 않는다.
- `valve_body_flow_path_selection` (`core`): Globe, angle, ball, butterfly 및 specialty body는 capacity뿐 아니라 pressure recovery, solids passage, erosion path, leakage, piping layout, weight 및 maintenance access로 선정한다.
- `trim_characteristic_and_flow_direction` (`core`): Trim type, port geometry, characteristic, flow-to-open·flow-to-close 방향 및 staged pressure reduction은 control objective와 force·damage·stability 결과를 함께 만족해야 한다.
- `pressure_temperature_rating_and_class` (`core`): ASME B16.34-2025는 적용 범위에 해당하는 신규 flanged, threaded, welding-end 및 wafer/flangeless valve construction에 대해 pressure-temperature ratings, materials, dimensions, examination, testing 및 marking을 규정한다. 선정 시 이 표준이 적용되는 valve scope와 해당 material/rating 조건을 확인하되, 이 조항을 flange·배관 전체의 보편적인 rating 표준으로 확대하지 않는다.
- `material_compatibility_and_corrosion` (`core`): Emerson Control Valve Handbook §5.19의 valve-body material selection guidance는 pressure, temperature, corrosive properties 및 erosive properties of the flow media를 고려하며, erosion resistance와 corrosion resistance가 상충할 수 있다고 설명한다. 이는 valve body 선택 예시로 한정되며 trim, stem, seat, fastener 또는 모든 fluid chemistry에 대한 보편 재질 적합성 checklist를 제시하지 않는다.
- `seat_packing_gasket_emissions` (`core`): Seat, packing, gasket 및 bonnet design은 shutoff leakage, external leakage, fugitive emission, fire-safe, temperature cycling 및 maintenance frequency를 함께 만족해야 한다.
- `actuator_thrust_torque_supply_minimum` (`core`): Actuator는 Topic 1의 worst-case thrust·torque, shutoff load, friction, unbalance, minimum credible supply, spring range 및 required speed를 기준으로 선정한다.
- `fail_action_spring_and_stored_energy` (`core`): Fail-open·fail-close·fail-in-place 결정은 hazard basis와 일치해야 하며 spring, accumulator, air reservoir 또는 electrical stored energy의 실제 usable capacity를 검증한다.
- `positioner_solenoid_booster_accessory_package` (`core`): Positioner, I/P, solenoid, volume booster, quick exhaust, filter regulator, limit switch 및 feedback device는 response, capacity, diagnostics, hazardous area 및 failure interaction으로 package 선정한다.
- `installation_orientation_piping_load_accessibility` (`core`): 선정은 orientation, actuator envelope, support, piping load, vibration, drain·vent, insulation, heat tracing, platform access, removal path 및 lifting 조건까지 포함한다.
- `datasheet_completeness_and_units` (`core`): Datasheet는 모든 governing case, units, reference condition, property source, functional requirement, material, accessory, testing 및 documentation 항목을 빈칸 없이 disposition한다.
- `requisition_scope_and_guarantees` (`core`): Requisition은 supply boundary, applicable codes, inspection, test, certification, guaranteed performance, spare parts, documentation, delivery 및 warranty를 명확히 정의한다.
- `vendor_bid_technical_comparison` (`core`): Vendor bid는 동일 datasheet revision과 case basis로 비교하고 sizing, materials, actuator, accessories, testing, documents, delivery 및 lifecycle support 차이를 tabulation한다.
- `deviation_exception_risk_register` (`core`): Vendor deviation과 exception은 요구 ID, 기술 영향, risk, compensating measure, owner, due date 및 승인 상태를 deviation register로 관리한다.
- `vendor_sizing_assumption_validation` (`core`): Vendor 계산과 selection software 결과는 입력 case, units, proprietary coefficient, correction, warning, trim option 및 guarantee basis를 독립 검토한다.
- `document_and_configuration_control` (`core`): 구매 이후 datasheet, drawing, calculation, material list, firmware, accessory model 및 setpoint 변경은 approved configuration과 revision history로 통제한다.
- `inspection_test_plan_and_hold_points` (`core`): Inspection and Test Plan은 material receipt, machining, assembly, pressure test, leakage, functional test, painting, packing 및 shipment 단계의 witness·hold·review point를 정의한다.
- `material_certification_nde_traceability` (`core`): Material certificate, heat number, positive material identification, NDE, weld·hardfacing procedure 및 traceability는 지정 class와 service criticality에 따라 검증한다.
- `fat_functional_performance_acceptance` (`core`): FAT는 pressure boundary, seat leakage, stroke, fail action, position indication, accessory logic, response, calibration 및 document completeness를 사전 합의한 acceptance criterion으로 판정한다.
- `sat_loop_stroke_response_leakage` (`core`): SAT와 loop check는 실제 wiring·air supply·logic·interlock 조건에서 command, feedback, stroke, response, fail action 및 필요 시 installed leakage를 검증한다.
- `commissioning_installed_performance_verification` (`core`): Commissioning은 실제 process condition에서 travel distribution, oscillation, deadband, noise, cavitation, response, leakage 및 control objective 달성 여부를 확인한다.
- `as_built_baseline_and_handover` (`core`): As-built datasheet, drawing, configuration, calibration, test record, spare list, maintenance instruction 및 open item은 운영 조직에 완결된 baseline으로 인계한다.
- `reliability_availability_maintainability` (`core`): Reliability와 availability는 failure mode, duty cycle, environment, MTBF·MTTR assumption, online repair 가능성, bypass 및 maintenance access를 근거로 평가한다.
- `spare_parts_interchangeability_obsolescence` (`core`): Recommended spares는 criticality, installed population, lead time, interchangeability, storage life, repair capability 및 obsolescence risk를 기준으로 정한다.
- `lifecycle_cost_energy_downtime` (`core`): Lifecycle evaluation은 purchase price뿐 아니라 pressure-loss energy, maintenance labor, consumables, turnaround, failure downtime, production loss, service life 및 disposal cost를 포함한다.
- `field_feedback_moc_revalidation` (`core`): Demand, trip, control instability, wear, leakage, repair, diagnostic, as-found·as-left 및 vendor notice는 failure database에 반영하고 MOC와 periodic revalidation으로 선정 기준을 갱신한다.
<!-- END CANONICAL_FACT_ANCHORS_SYNC -->
