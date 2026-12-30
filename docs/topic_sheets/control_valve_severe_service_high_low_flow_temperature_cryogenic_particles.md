# 제어밸브 가혹 운전: 고·저유량, 고온·저온·극저온 및 입자성 유체


## 1. Topic 정보

- Topic ID: `control_valve_severe_service_high_low_flow_temperature_cryogenic_particles`
- Primary: `COMPARE_SELECTION`
- Secondary: `IMPLEMENTATION_EVALUATION`
- Tertiary: `DIAGNOSIS_ACTION`
- Difficulty: `FIELD_APPLICATION`
- Importance: `CORE_MUST_PREPARE`

## 2. Severe-Service 정의

단일 threshold가 아니다.
Process condition, fluid property, valve geometry와 consequence의 복합 조건이다.
Minimum·normal·maximum과 transient case를 함께 검토한다.

## 3. High-Flow Service

Local velocity, kinetic energy와 hydraulic power를 확인한다.
Outlet jet와 downstream reducer·elbow를 포함한다.
Pressure staging은 energy concentration을 분산한다.

## 4. Flow와 Energy Proxy

$$v=\frac{Q}{A}$$
$$E_k=\frac{v^2}{2}$$
$$P_h=\Delta P\,Q$$
$$S_e=\rho v^3A$$
Hydraulic power와 erosive severity는 screening proxy이다.

## 5. Low-Flow·Micro-Flow

Catalog rangeability와 installed minimum controllable flow를 구분한다.
Small-orifice·needle·multi-hole trim의 resolution과 plugging을 비교한다.

## 6. Turndown과 Margin

$$R_i=\frac{Q_{\max}}{Q_{\min}}$$
$$M_m=\frac{Q_{\mathrm{available}}-Q_{\mathrm{required}}}{Q_{\mathrm{required}}}$$
분모는 양수이다.

## 7. High Temperature

Material strength, pressure derating, oxidation와 creep를 확인한다.
Packing·gasket·seat·coating compatibility를 별도 확인한다.
Thermal cycling과 heat soak를 포함한다.

## 8. Thermal Expansion

$$\Delta L=\alpha L\Delta T$$
$$\Delta L_{\mathrm{rel}}=(\alpha_1-\alpha_2)L\Delta T$$
Reference temperature, material coefficient와 sign convention을 명시한다.

## 9. Heat Leak

$$\dot Q=UA\Delta T$$
Steady-state approximation 조건을 명시한다.

## 10. Low Temperature·Cryogenic

Material toughness와 brittle fracture를 확인한다.
Thermal contraction, clearance와 sealing load를 확인한다.
Extended bonnet과 packing isolation을 검토한다.

## 11. Vaporization과 Cavity Pressure

$$x=\frac{\dot Q}{\dot m h_{fg}}$$
Heat leak, phase state와 approximation을 명시한다.
Trapped liquid warming과 relief path를 확인한다.

## 12. Icing·Insulation

Icing, condensation, cold-box와 insulation interface를 확인한다.

## 13. Particle Characterization

Size distribution, concentration, hardness, shape와 density를 확인한다.
Settling, agglomeration와 chemical behavior를 포함한다.

## 14. Stokes Settling Proxy

$$v_s=\frac{(\rho_p-\rho_f)gd^2}{18\mu}$$
Creeping-flow·dilute·spherical-particle 조건에서만 사용한다.

## 15. Slurry·Fibrous·Sticky Fluid

Slurry erosion과 impingement를 평가한다.
Fibrous bridging과 sticky·polymerizing deposit를 평가한다.

## 16. Geometry

| Geometry | 장점 | 주의점 |
|---|---|---|
| Full-port·rotary | Solids passage | Torque·shutoff trade-off |
| Angle·eccentric | Drainability·direction control | Installation 검토 |
| Cage·multi-hole | Staging·noise control | Particle blockage |

## 17. Material와 Surface

Hardfacing, coating, ceramic와 hardened alloy를 비교한다.
Impact, thermal shock, corrosion와 repairability를 확인한다.

## 18. Purge·Flushing

Purge medium, flow, pressure와 contamination을 정의한다.
Drain, vent와 clean-out access를 포함한다.

## 19. Corrosion와 Erosion

Corrosion은 chemical·electrochemical loss이다.
Erosion은 mechanical wear이다.
Erosion-corrosion은 상호작용이다.

## 20. Multiphase

Phase fraction, slip, compressibility와 vaporization uncertainty를 확인한다.
Single-phase prediction의 적용 한계를 명시한다.

## 21. Wear Trend

$$\Delta C=C_{\mathrm{current}}-C_{\mathrm{baseline}}$$
$$\dot C=\frac{C_2-C_1}{t_2-t_1}$$
같은 measurement method와 $t_2>t_1$을 사용한다.

## 22. Inspection·Maintenance

Wear point, clearance, coating, seat와 packing을 검사한다.
Diagnostics는 inspection을 대체하지 않는다.
Spare trim와 planned replacement를 준비한다.

## 23. Lifecycle Workflow

Specification → operating envelope → material review → sizing → geometry → vendor review → test → commissioning → maintenance → repair verification

## 24. Topic 경계

- Topic 1: Actuator thrust·fail-safe sizing
- Topic 3: Deadband·stiction·response
- Topic 4: General body·actuator type
- Topic 5: Authority·gain·rangeability
- Topic 6: Liquid Cv·Kv·Reynolds sizing
- Topic 7: Gas choked-flow sizing
- Topic 8: Cavitation·flashing
- Topic 9: Noise prediction·mitigation
- Topic 10: Balanced trim·seal mechanics
- Topic 12: Diagnostics·predictive maintenance
- Topic 13: Seat leakage·packing·emissions
- Topic 15: SIS·ESD·PST
- Topic 16: Full lifecycle·bid evaluation

## 25. 대표 오답

- Severe service는 하나의 threshold로 판정한다.
- Hydraulic power가 universal damage law이다.
- Catalog rangeability가 minimum controllable flow이다.
- Micro-flow trim은 plugging되지 않는다.
- Material strength는 temperature와 무관하다.
- Cryogenic은 viscosity만 고려한다.
- Hardfacing은 모든 erosion을 해결한다.
- Multi-hole trim은 모든 slurry에 최적이다.
- Stokes 식은 모든 particle에 적용된다.
- Diagnostics가 inspection을 대체한다.

## 26. 고득점 답안 기준

| Pattern | 평가 범위 |
|---|---|
| 1 | Severe-service 정의와 종합 operating-envelope/selection workflow; 개별 Topic의 sizing·damage 계산을 재수행시키지 않음 |
| 2 | High/low flow mechanism과 trim trade-off; 고유량이면 downstream effect, 저유량이면 rangeability·plugging에 집중 |
| 3 | Minimum controllable flow, low-Re correction, plugging·cleanability |
| 4 | 고온 strength/derating, thermal expansion, packing·instrument heat isolation |
| 5 | Cryogenic toughness, contraction, extended bonnet, vaporization·cavity pressure, icing |
| 6 | Particle·slurry·fibrous 특성과 geometry·material·purge·orientation |
| 7 | 관찰된 wear·plugging·binding·corrosion 성상의 원인 진단과 전문 Topic handoff |
| 8 | 질문에 든 screening formula만 계산하고 domain·가정·proxy 한계를 기술 |
| 9 | envelope부터 vendor acceptance·commissioning·maintenance·repair verification workflow |
| 10 | capital·energy·purge·spares·service life·turnaround의 lifecycle trade-off |

Pattern 1·9만 절차 전체를 다룬다. 나머지는 각 질문의 전문 family에 한정하며, 다른 pattern의 thermal/particle/cryogenic knowledge를 빠뜨렸다는 이유로 감점하지 않는다.

<!-- BEGIN CANONICAL_FACT_ANCHORS_SYNC (auto-generated by scripts/sync_topic_sheets.py; do not edit manually) -->
## Canonical Fact Anchors Snapshot (`rubrics/topic_packs/control_valve_severe_service_high_low_flow_temperature_cryogenic_particles/fact_anchor.json`)

- **topic_id**: `control_valve_severe_service_high_low_flow_temperature_cryogenic_particles`
- **title_ko**: 제어밸브 가혹 운전: 고·저유량, 고온·저온·극저온 및 입자성 유체
- **question_type**: `COMPARE_SELECTION` | **difficulty**: `FIELD_APPLICATION` | **anchors**: `48`

- `severe_service_combined_risk_definition` (`core`): Severe service는 단일 차압·온도·입자 threshold가 아니라 process condition, fluid property, valve geometry와 failure consequence가 결합된 복합 위험 조건이다.
- `operating_case_envelope` (`core`): Severe-service 검토는 minimum, normal, maximum, startup, shutdown, cleaning와 upset condition을 하나의 operating envelope로 구성한다.
- `process_fluid_geometry_consequence_chain` (`core`): Process condition과 fluid property가 valve geometry의 local velocity, stress, temperature와 wear path를 만들고 그 결과를 failure consequence로 연결한다.
- `high_flow_velocity_area_relation` (`core`): High-flow service에서는 local flow area와 volumetric condition에 따른 velocity를 확인하고 trim throat, body outlet와 downstream pipe의 area 변화를 함께 검토한다.
- `high_flow_kinetic_energy_density` (`core`): High local velocity는 specific kinetic-energy level과 impingement intensity를 높일 수 있으므로 flow direction과 local geometry를 함께 평가한다.
- `high_flow_hydraulic_power` (`core`): Liquid high-flow service의 hydraulic power는 pressure drop과 flow의 곱으로 screening할 수 있으나 실제 damage는 pressure staging, cavitation, flashing, material와 geometry에 의존한다.
- `downstream_piping_outlet_effect` (`core`): Valve outlet jet, reducer, elbow와 downstream-pipe diameter는 velocity recovery, vibration, erosion와 noise의 위치를 바꿀 수 있다.
- `staged_pressure_reduction_distribution` (`core`): Staged pressure reduction은 total pressure drop을 여러 restriction에 분배하여 각 stage의 velocity와 energy concentration을 낮추는 방향으로 사용한다.
- `high_flow_erosion_vibration` (`core`): High flow와 high velocity는 trim·body·downstream erosion, flow-induced vibration와 mechanical fatigue를 유발할 수 있다.
- `low_flow_minimum_controllable_flow` (`core`): Low-flow service는 catalog minimum Cv가 아니라 installed system에서 안정적으로 반복 제어할 수 있는 minimum controllable flow를 확인한다.
- `installed_rangeability_handoff` (`core`): Installed rangeability와 turndown은 valve characteristic, system pressure distribution와 process gain에 의존하며 이론 상세는 Topic 5가 소유한다.
- `microflow_trim_geometry` (`core`): Micro-flow trim은 small orifice, needle, multi-hole와 long-path geometry를 사용할 수 있으며 resolution과 repeatability를 높일 수 있지만 plugging과 manufacturing tolerance에 민감하다.
- `low_reynolds_laminar_correction` (`core`): Low flow, high viscosity와 small passage에서는 Reynolds effect와 laminar correction을 확인하고 일반 turbulent-flow sizing을 그대로 적용하지 않는다.
- `low_flow_plugging_sensitivity` (`core`): Micro-flow passage는 particle, polymerization, contamination와 deposit에 의해 plugging되기 쉬우므로 filtration, cleanability와 spare strategy를 검토한다.
- `high_temperature_material_strength_oxidation` (`core`): High-temperature service는 body·trim material의 allowable strength, pressure derating, oxidation, scaling와 creep 가능성을 함께 검토한다.
- `thermal_expansion_clearance` (`core`): 고온·저온 서비스에서는 재질별 열팽창 차이로 stem과 trim의 상대 위치 또는 plug–cage 간극이 달라질 수 있다. 적용 온도와 조립 기준 온도를 확인하고 제조사 설계 간극·허용범위를 검토한다.
- `differential_growth_binding_leakage` (`core`): 서로 다른 material의 differential growth와 mechanical constraint는 binding, galling, stroke loss 또는 seat leakage를 유발할 수 있다.
- `packing_gasket_seat_coating_temperature` (`core`): Packing, gasket, soft seat, coating와 lubricant의 temperature·chemical compatibility를 body·trim material과 별도로 확인한다.
- `thermal_cycling_heat_soak` (`core`): Thermal cycling과 heat soak는 clearance, bolt load, packing consolidation, actuator friction와 instrument temperature를 시간에 따라 변화시킨다.
- `actuator_positioner_heat_isolation` (`core`): High-temperature valve는 extended bonnet, yoke, insulation boundary와 heat shield를 이용하여 actuator, positioner와 packing의 heat exposure를 제한할 수 있다.
- `low_temperature_toughness_brittle_fracture` (`core`): Low-temperature service는 material toughness, minimum design metal temperature와 brittle-fracture risk를 확인한다.
- `cryogenic_thermal_contraction` (`core`): Cryogenic service에서는 body, trim, stem와 seal material의 thermal contraction 차이가 clearance, alignment와 sealing load를 변화시킨다.
- `extended_bonnet_packing_isolation` (`core`): Cryogenic extended bonnet은 packing과 actuator를 cold zone에서 분리하고 vapor space를 확보하기 위해 사용되며 required length와 orientation은 service별로 확인한다.
- `cryogenic_vaporization_two_phase` (`core`): Cryogenic fluid는 heat leak와 pressure reduction으로 vaporization, flashing와 two-phase flow가 발생할 수 있으므로 phase state와 sizing assumption을 확인한다.
- `trapped_liquid_cavity_pressure` (`core`): Trapped cryogenic liquid가 warming되면 thermal expansion과 vaporization으로 cavity pressure가 상승할 수 있으므로 relief path와 cavity design을 검토한다.
- `icing_condensation_insulation_interface` (`core`): Cryogenic service는 icing, condensation, insulation, cold-box penetration와 external moisture ingress가 operation과 maintenance에 미치는 영향을 검토한다.
- `particle_characterization` (`core`): Particle service는 size distribution, concentration, hardness, shape, density, settling tendency와 chemical behavior를 함께 정의한다.
- `slurry_erosion_impingement` (`core`): Slurry와 abrasive service의 wear는 particle momentum, impingement angle, local velocity, concentration와 material hardness에 의존한다.
- `fibrous_sticky_polymerizing_plugging` (`core`): Fibrous, sticky와 polymerizing fluid는 narrow passage, cavity와 dead zone에서 bridging, deposit와 plugging을 만들 수 있다.
- `valve_geometry_solids_passage` (`core`): Full-port, rotary, angle와 eccentric geometry는 solids passage와 self-draining에 유리할 수 있으나 shutoff, controllability와 torque trade-off를 함께 검토한다.
- `cage_multihole_particle_sensitivity` (`core`): Cage와 multi-hole trim은 pressure staging과 noise control에 유리할 수 있지만 particle·fibrous service에서는 small passage blockage와 wear concentration을 검토한다.
- `hardfacing_coating_ceramic` (`core`): Valve 제조사는 특정 erosive/wear service에 대해 ceramic 또는 hardened trim을 제공하고, 특정 trim construction에는 hardfacing 또는 hard coating 조합을 사용한다. Emerson은 D/DA valve의 ceramic trim을 very erosive service용으로, DST-G의 hardened trim을 wear resistance용으로 설명한다. 적용 가능 유체·온도범위와 보수 방법은 해당 valve/trim construction의 제조사 자료로 확인하며, 이 사례를 모든 재질의 보편적인 적합성이나 한계로 일반화하지 않는다.
- `purge_flushing_cleanout` (`core`): Purge, flushing, drain, vent와 clean-out access는 deposit와 particle accumulation을 줄이기 위해 사용하며 purge medium, flow, pressure와 disposal requirement를 정의한다.
- `orientation_flow_direction_self_cleaning` (`core`): Stem·shaft orientation, flow direction, bottom entry·side entry와 drainability는 particle settling, self-cleaning와 trapped volume에 영향을 준다.
- `corrosion_erosion_corrosion` (`core`): Corrosion은 chemical·electrochemical material loss이고 erosion은 mechanical wear이며 erosion-corrosion은 두 mechanism의 상호작용이다.
- `high_viscosity_non_newtonian_sizing` (`core`): High-viscosity와 non-Newtonian fluid는 apparent viscosity, shear rate, yield behavior와 laminar pressure loss 때문에 conventional sizing의 적용 한계를 가진다.
- `multiphase_entrained_gas_uncertainty` (`core`): Multiphase와 entrained-gas service는 phase fraction, slip, compressibility와 vaporization uncertainty 때문에 single-phase prediction의 신뢰도가 낮아질 수 있다.
- `seat_packing_material_tradeoff` (`core`): Severe-service material 선택은 erosion·temperature resistance와 seat leakage, packing friction, fugitive-emission 성능의 trade-off를 함께 검토한다.
- `actuator_breakaway_thermal_friction_handoff` (`core`): Particle deposit, packing load와 thermal distortion은 breakaway와 required actuator force를 증가시킬 수 있으나 thrust와 fail-safe sizing 상세는 Topic 1이 소유한다.
- `cavitation_flashing_noise_handoff` (`core`): Cavitation, flashing와 aerodynamic·hydrodynamic noise는 severe-service risk를 구성할 수 있으나 physics, prediction와 mitigation 상세는 Topic 8과 Topic 9가 소유한다.
- `min_normal_max_transient_cases` (`core`): Valve selection은 minimum·normal·maximum steady cases뿐 아니라 startup, shutdown, cleaning, depressurization와 upset transient를 포함한다.
- `fouling_wear_clearance_trend` (`core`): Fouling, wear와 clearance change는 capacity, leakage, friction와 vibration을 시간에 따라 변화시키므로 baseline과 trend를 관리한다.
- `inspection_monitoring_trim_replacement` (`core`): Severe-service 유지보수는 inspection point, measurement method, wear limit, condition monitoring와 planned trim replacement를 연결한다.
- `specification_material_sizing_workflow` (`core`): Severe-service workflow는 specification→operating envelope→material review→sizing→geometry selection→vendor review→test→commissioning→maintenance 순서로 구성한다.
- `vendor_qualification_purchaser_acceptance` (`core`): Vendor severe-service qualification, reference installation와 guarantee는 purchaser operating envelope, material certificate와 acceptance procedure에 맞춰 검증한다.
- `maintainability_spares_turnaround` (`core`): Maintainability는 trim access, clean-out, spare trim, repair tooling, coating repairability와 turnaround time을 포함한다.
- `lifecycle_cost_energy_service_life` (`core`): Severe-service 선정은 capital cost, pressure-loss energy, purge consumption, service life, downtime와 repair cost의 lifecycle trade-off로 평가한다.
- `repair_reverification_worst_case` (`core`): Repair 후 geometry, clearance, stroke, leakage, actuator margin와 worst-case operating condition을 재검증한다.
<!-- END CANONICAL_FACT_ANCHORS_SYNC -->
