# 제어밸브 시트 누설, 차단 등급, 패킹 및 비산배출


## 1. Topic 정보

- Topic ID: `control_valve_seat_leakage_shutoff_class_packing_fugitive_emissions`
- Primary: `COMPARE_SELECTION`
- Secondary: `DIAGNOSIS_ACTION`
- Tertiary: `IMPLEMENTATION_EVALUATION`
- Difficulty: `FIELD_APPLICATION`
- Importance: `CORE_MUST_PREPARE`

## 2. Leakage Path 구분

Internal through-seat leakage는 inlet에서 outlet으로 이동한다.
External leakage는 packing·joint에서 atmosphere로 방출된다.
두 leakage의 시험과 acceptance를 분리한다.

## 3. Shutoff Class

ANSI/FCI 70-2는 정의된 시험조건에서 maximum allowable seat leakage benchmark를 제공한다.
Fisher Catalog 12의 class 표는 class별 maximum leakage expression, test medium, pressure와 temperature를
기재하고 factory acceptance test에 한정한다. 아주 낮은 leakage 결과를 다른 시험조건에 외삽하면
오해를 낳을 수 있다고 경고한다. 따라서 표의 개별 class 수치·조건과 현장 performance를 혼동하지 않는다.

## 4. Soft Seat와 Metal Seat

| 항목 | Soft Seat | Metal Seat |
|---|---|---|
| Tightness | 낮은 leakage에 유리 가능 | Surface·load 조건에 의존 |
| Temperature | Polymer 한계 확인 | 상대적으로 넓을 수 있음 |
| Wear | Extrusion·damage 검토 | Galling·erosion 검토 |
| 적용 | Clean·compatible service | Harsh·high-temperature service |

## 5. Seat Load

부족: contact stress 부족과 shutoff leakage 증가.
일반적인 과다 seat-load의 손상기구를 보편 법칙으로 단정하지 않는다. Fisher HP/HPA의 지정 C-seal·bore-seal trim에서는 제조사 절차에 따라 초기 seating force가 seal 저항을 이겨 seat ring에 접촉해야 하며, overtravel은 actuator seat load를 줄여 shutoff에 영향을 주거나 trim을 손상시킬 수 있다. 이 예를 모든 trim의 최대 seat-load 한계로 일반화하지 않는다.
Actuator sizing은 Topic 1 경계를 따른다.

## 6. Pressure Direction

Pressure-assisted sealing과 pressure-unbalanced force를 구분한다.
Normal과 reverse-pressure shutoff를 별도 평가한다.

## 7. Leakage Ratio

$$R_L=\frac{Q_{\mathrm{leak}}}{Q_{\mathrm{ref}}}$$
$$P_{\mathrm{allow}}=100\frac{Q_{\mathrm{leak}}}{Q_{\mathrm{allow}}}$$
Reference와 allowable은 양수이고 medium·condition을 맞춘다.

## 8. Normalized Leakage

$$Q_n=\frac{Q_{\mathrm{leak}}}{S_{\mathrm{basis}}}$$
Nominal size, port, seat diameter 등 governing basis를 명시한다.

## 9. Mass와 Gas Reference Conversion

$$\dot m=\rho Q$$
$$Q_{\mathrm{ref}}=Q_{\mathrm{test}}\left(\frac{P_{\mathrm{test}}}{P_{\mathrm{ref}}}\right)\left(\frac{T_{\mathrm{ref}}}{T_{\mathrm{test}}}\right)$$
Absolute pressure와 absolute temperature를 사용한다.

## 10. Bubble Count

$$Q_b=\frac{N_bV_b}{\Delta t}$$
Bubble volume, duration와 gas condition을 확인한다.

## 11. Seat Leakage 원인

- Damage·erosion·wire drawing·galling
- Foreign material·scale·polymerization
- Thermal distortion·differential expansion
- Stem bending·guide wear·misalignment
- Surface finish·hardness·coating

## 12. Balanced Trim

Unbalanced force는 줄지만 balance-seal과 clearance leakage path가 추가될 수 있다.
구조 mechanics는 Topic 10이 소유한다.

## 13. Packing Leakage

Sliding stem과 rotary shaft의 motion과 wear mode를 구분한다.
Material, ring arrangement, box dimension와 surface finish를 확인한다.

## 14. Packing Compression

$$\varepsilon_p=\frac{h_0-h}{h_0}$$
$$\sigma_g=\frac{F_g}{A_g}$$
Compression 증가 시 leakage와 friction의 trade-off를 검토한다.

## 15. Live-Loaded Packing

Spring element로 consolidation·relaxation을 보상한다.
Spring range, installed compression와 corrosion inspection이 필요하다.

## 16. Bellows Seal

Stem leakage 격리에 유리하다.
Pressure, temperature, cycle life와 fatigue limitation을 확인한다.
Backup packing을 함께 정의한다.

## 17. Low-Emission Qualification

Qualification은 지정된 pressure·temperature·cycle 시험의 결과이다.
Field installation과 maintenance 성능을 자동 보증하지 않는다.

## 18. Fugitive Emission

Source와 monitoring point를 구분한다.
Background와 instrument condition을 기록한다.
Sniffing·screening과 bagging·quantification을 구분한다.

## 19. Concentration과 Mass Rate

Concentration은 특정 위치의 species fraction이다.
Mass-emission rate는 flow와 species mass를 포함한다.

## 20. As-Found와 As-Left

Emerson Lifecycle Services의 공개 valve repair report 사례는 as-found와 as-left 진단을 구분하고, 정비 후 seat-leakage 결과에 class, test pressure, allowable/actual leakage를 기록한다.
정비 전후 시험조건이 다르면 결과를 직접 비교해 repair 효과로 단정하지 않는다. 비교 가능성을 평가할 때 각 결과의 시험기준과 조건을 확인하되, 사례를 모든 수리기록의 보편 의무로 확대하지 않는다.

## 21. Leakage Trend

$$\Delta Q=Q_{\mathrm{current}}-Q_{\mathrm{baseline}}$$
$$\Delta Q_{\%}=100\frac{Q_{\mathrm{current}}-Q_{\mathrm{baseline}}}{|Q_{\mathrm{baseline}}|}$$
$$\dot Q=\frac{Q_2-Q_1}{t_2-t_1}$$

## 22. Uncertainty-Aware Acceptance

$$Q_{\mathrm{meas}}+U\le Q_{\mathrm{allow}}$$
Detection limit 이하를 정확한 zero leakage로 표현하지 않는다.

## 23. False Pass·False Fail

Stabilization, background, drift, range와 detection limit를 확인한다.
Borderline result는 repeat test와 uncertainty review를 수행한다.

## 24. Lifecycle Workflow

Specification → selection → shop test → installation → commissioning → monitoring → maintenance → as-left

## 25. Topic 경계

- Topic 1: Actuator thrust·seat load sizing
- Topic 3: Packing friction·stiction·dynamic response
- Topic 8: Cavitation·flashing damage physics
- Topic 10: Balanced trim·balance-seal mechanics
- Topic 11: Positioner·I/P calibration
- Topic 12: Valve signature·predictive diagnostics
- Topic 14: Severe-service·cryogenic·high-temperature package
- Topic 15: SIS·ESD·PST·proof test
- Topic 16: Full package selection·lifecycle economics

## 26. 대표 오답

- Shutoff class가 모든 field condition의 leakage를 보증한다.
- Soft seat는 항상 zero leakage이다.
- Seat load는 클수록 항상 좋다.
- Gas와 liquid leakage 숫자를 직접 비교한다.
- Bubble volume은 universal constant이다.
- Packing을 계속 조이면 항상 해결된다.
- Live-loaded packing은 maintenance-free이다.
- Bellows seal이 모든 external leakage를 제거한다.
- Concentration은 mass-emission rate와 같다.
- PST가 shutoff class와 proof test를 자동 증명한다.

## 27. 고득점 답안 기준

다음 기준은 모든 문제에 일괄 적용하지 않고, 해당 pattern이 요구하는 내용만 평가한다.

| Pattern | 적용할 고득점·누락 판단 |
|---|---|
| 1 | Internal/external leakage, shutoff class의 시험조건, shop-test와 field 경계 |
| 2 | Soft/metal seat와 single/double/balanced 구조의 sealing trade-off |
| 3 | Seat load·contact stress·pressure direction; actuator sizing 자체는 요구하지 않음 |
| 4 | Gas/liquid와 volumetric·mass·bubble basis, 기준상태 환산, absolute P/T, 측정불확도 |
| 5 | Seat damage·오염·열변형·정렬 원인; 수리 절차는 별도 maintenance scope |
| 6 | Packing 구조·압축·마찰 trade-off, live loading·bellows·qualification 한계 |
| 7 | Screening/quantification method, concentration과 mass-emission rate, 검출·배경 조건 |
| 8 | 구매사양에서 shop test·설치·commissioning·maintenance acceptance workflow; 필요한 handoff만 평가 |
| 9 | As-found/as-left, detection limit·uncertainty·false pass/fail |
| 10 | 질문에서 명시한 seat·class·packing·emission·lifecycle 요구를 통합; 전체 48 Anchor를 자동 요구하지 않음 |

다른 pattern의 주요 내용을 답안에 넣지 않았다는 이유만으로 감점하지 않는다. 각 pattern의 `required_anchor_ids`가 필수 범위이고, 관련 없는 정비·표준 세부사항과 전체 ownership 목록은 선택 또는 handoff 정보다.

<!-- BEGIN CANONICAL_FACT_ANCHORS_SYNC (auto-generated by scripts/sync_topic_sheets.py; do not edit manually) -->
## Canonical Fact Anchors Snapshot (`rubrics/topic_packs/control_valve_seat_leakage_shutoff_class_packing_fugitive_emissions/fact_anchor.json`)

- **topic_id**: `control_valve_seat_leakage_shutoff_class_packing_fugitive_emissions`
- **title_ko**: 제어밸브 시트 누설, 차단 등급, 패킹 및 비산배출
- **question_type**: `COMPARE_SELECTION` | **difficulty**: `FIELD_APPLICATION` | **anchors**: `48`

- `internal_external_leakage_boundary` (`core`): Internal through-seat leakage는 닫힌 밸브의 trim을 통과하는 내부 누설이고 external atmospheric leakage는 stem·shaft packing, bonnet와 body joint를 통해 대기로 방출되는 외부 누설이다.
- `shutoff_class_purpose_scope` (`core`): ANSI/FCI 70-2의 shutoff/leakage class는 정의된 시험조건에서 제어밸브 seat tightness의 최대 허용 누설량을 기준화하여, 사용자가 적용에 적합한 rated leakage를 선정하고 제조자 시험 결과를 비교하도록 돕는다. 이 benchmark만으로 다른 현장 운전조건의 leakage를 보증하지는 않는다.
- `class_test_condition_dependency` (`core`): Fisher Control Valve Catalog 12의 ANSI/FCI 70-2 class 표는 class별 maximum leakage expression과 test medium, pressure 및 temperature 조건을 제시하며, 이를 factory acceptance test 조건으로 한정하고 very-low-leakage 결과를 다른 조건으로 외삽하면 오해를 낳을 수 있다고 경고한다.
- `shop_test_field_service_boundary` (`core`): Shop shutoff test의 결과와 field operating leakage는 fluid property, temperature, differential pressure, contamination와 cycling history가 달라 직접 동일시할 수 없다.
- `soft_metal_seat_tradeoff` (`core`): Soft seat는 낮은 시험 누설에 유리할 수 있으나 temperature, chemical compatibility, extrusion과 wear 제한이 있고 metal seat는 harsh service 내구성과 temperature 범위에 유리하지만 허용 누설과 surface condition을 함께 검토한다.
- `single_double_seat_leakage_paths` (`core`): Single-seat와 double-seat trim은 seat 수, force balance와 leakage path가 다르며 double-seat 구조는 두 접촉면의 동시 정렬과 누설 합산을 고려한다.
- `balanced_trim_additional_leakage_path` (`core`): Balanced trim은 unbalanced force를 줄이지만 balance seal·piston ring·cage clearance와 같은 additional internal leakage path를 가질 수 있다.
- `seat_contact_geometry` (`core`): Seat ring, plug, ball, disc와 seal ring의 contact geometry, alignment와 contact width는 sealing stress와 leakage path를 결정한다.
- `seat_load_contact_stress_relation` (`core`): Seating force와 seat load는 contact area를 통해 sealing contact stress를 형성하며 필요한 값은 trim geometry, pressure direction, seat material과 service condition에 의존한다.
- `insufficient_seat_load_leakage` (`core`): Seat load가 부족하면 surface irregularity와 pressure force를 극복하지 못하여 shutoff leakage가 증가할 수 있다.
- `excessive_seat_load_damage` (`core`): Control valve seating force와 travel은 valve·trim 제조사 지침에 맞춰 조정한다. Fisher HP/HPA의 지정 C-seal·bore-seal trim에서는 seat ring 접촉을 위한 초기 seating force가 seal 저항을 이겨야 하며, overtravel은 actuator seat load를 줄여 shutoff에 영향을 주거나 trim damage를 일으킬 수 있다. 이 사례를 모든 trim의 보편적인 force limit로 일반화하지 않는다.
- `pressure_direction_sealing` (`core`): Pressure direction은 pressure-assisted 또는 pressure-unbalanced sealing을 만들 수 있으므로 normal flow와 reverse-pressure condition을 분리하여 평가한다.
- `gas_liquid_test_medium_difference` (`core`): ANSI/FCI 70-2의 seat-leakage class는 시험 medium과 측정 basis를 정해 해석한다. Fisher Catalog 12는 Class V 시험 medium으로 water를, Class VI로 air를 제시하고 Class VI leakage를 port-size별 bubble 또는 volumetric basis로 표시한다. 따라서 medium·method·단위가 다른 시험 결과를 같은 수치만으로 직접 동등 비교하지 않는다.
- `test_pressure_temperature_duration_stabilization` (`core`): Leakage 시험은 test pressure, differential pressure, temperature, hold duration와 thermal·pressure stabilization 조건을 기록한다.
- `volumetric_mass_bubble_basis` (`core`): Leakage rate는 volumetric flow, mass flow 또는 bubble count basis로 표현할 수 있으며 unit와 reference condition을 명시한다.
- `size_normalization_basis` (`core`): Allowable leakage가 nominal size, port diameter, seat diameter 또는 rated capacity에 정규화될 수 있으므로 governing basis를 명시한다.
- `ideal_gas_reference_conversion` (`core`): Gas volumetric leakage를 reference condition으로 환산할 때 absolute pressure와 absolute temperature를 사용하고 gas behavior 가정을 밝힌다.
- `bubble_count_conversion` (`core`): Bubble count를 volumetric leakage로 환산하려면 representative bubble volume, counting duration, test gas와 pressure·temperature condition을 확인한다.
- `seat_damage_erosion_wire_drawing` (`core`): Emerson이 기록한 한 boiler-feedwater control-valve 사례에서는 entrained particulate에 의한 plug-tip erosion이 plug-seat 접촉을 방해해 shutoff 성능을 낮추고 추가 trim erosion을 가속했다. 이는 해당 유동·trim의 사례이며 모든 seat damage mechanism을 일반화하지 않는다.
- `cavitation_flashing_damage_handoff` (`core`): Cavitation과 flashing이 seat·trim damage를 유발할 수 있으나 유동 regime와 방지 설계의 물리 원인은 Topic 8이 소유한다.
- `foreign_material_contamination` (`core`): Foreign material, scale, polymerization product와 solid particle이 seat 사이에 끼면 일시적 또는 반복적인 shutoff leakage가 발생할 수 있다.
- `thermal_distortion_hot_leakage` (`core`): Fisher EH/EHA 제어밸브 자료는 해당 제품의 seat-ring 설계가 온도 cycling에 따른 operational stress와 distortion 및 그로 인한 leakage 가능성을 줄이고, hung cage가 seat-ring gasket load에 영향을 주지 않고 열팽창하도록 설계되었다고 설명한다. 이는 Fisher 제품 설계의 설명이며 모든 밸브가 cold shop test 후 hot service에서 누설한다는 일반 법칙은 아니다.
- `misalignment_stem_guide_wear` (`core`): Garlock packing manual은 stem runout·warping·deflection이 packing을 불균일하게 압축해 radial wear를 만들 수 있다고 설명한다. 수평 밸브에서는 stem 무게와 misalignment가 packing set의 한쪽을 더 압축할 수 있다. 이 내용은 stem-packing alignment 조건이며 seat-contact 전반의 보편 주장으로 일반화하지 않는다.
- `surface_finish_lapping_hardness_coating` (`core`): Garlock packing manual은 stem의 scratch, corrosion pitting과 거친 표면이 packing sealing surface를 손상시켜 누설과 seal wear를 늘릴 수 있다고 설명한다. 이 근거는 stem-packing 접촉면에 한정하며 valve-seat lapping·경도·coating 전체를 입증하지 않는다.
- `special_service_sealing_boundary` (`core`): Special-service sealing은 적용 서비스별 설계·시험 범위로 확인해야 한다. 예를 들어 ISO 10497 fire type test는 through-seat leakage, external leakage와 operability를 평가하고, ISO 21011은 rated temperature −40 °C 이하 cryogenic valve의 설계·제조·시험 요구사항을 다룬다. Fisher EH/EHA 자료는 temperature cycling에 따른 seat-ring distortion·leakage 위험을 줄이는 제품 설계를 설명한다. 이 예들은 서로 다른 qualification/design 범위이며 상세 package 설계는 Topic 14 소유다.
- `stem_shaft_packing_leakage_paths` (`core`): Fisher Control Valve Sourcebook은 rotary-shaft sealing의 기본 원리가 sliding-stem sealing과 같지만, rotary motion은 reciprocating sliding-stem motion처럼 packing을 packing box 밖으로 끌어내는 경향이 적다고 설명한다. Rotary service는 흔히 압력이 더 낮다는 설명도 해당 자료의 적용 관찰로 한정하며, 모든 밸브의 leakage path·wear mode 차이를 일반화하지 않는다.
- `packing_material_ring_arrangement` (`core`): Fisher sliding-stem packing 자료는 packing system을 application의 pressure·temperature envelope와 요구 성능에 맞춰 비교하고, 제품별로 single/double arrangement와 PTFE·graphite 계열 packing 및 lantern ring·spacer·anti-extrusion 부품 구성을 제시한다. 이 사례는 Fisher 제품 구성·한계에 한정되며 모든 제조사나 chemical compatibility·motion 조합의 보편 선정 규칙을 뜻하지 않는다.
- `gland_geometry_compression` (`core`): Garlock의 지정 packing 설치절차는 stem·stuffing-box 치수와 box 깊이를 측정하고 제조사 load/torque 기준으로 packing을 압축하며 gland follower를 stem 중심에 맞추도록 한다. 이 제품별 절차는 불균일한 side-loading과 stem 접촉 위험을 줄이기 위한 것이며 수치나 압축률을 모든 packing에 적용하지 않는다.
- `packing_leakage_friction_tradeoff` (`core`): Packing compression을 높이면 leakage가 감소할 수 있지만 stem·shaft friction, deadband, actuator demand와 wear가 증가할 수 있다.
- `packing_consolidation_relaxation` (`core`): Garlock Low Emission Compression Packing manual은 stem cycling에 의한 packing consolidation이 gland-load loss 가능성을 줄이는 cycle-and-adjust procedure를 설명한다. packing style·valve design·installation·운전조건에 따라 추가 consolidation이 생길 수 있어 load/torque를 확인하고 필요 시 조정하라고 한다. 이는 해당 제조사 절차이며 모든 packing의 동일한 시간·열주기 거동을 단정하지 않는다.
- `live_loaded_packing_function` (`core`): Fisher ENVIRO-SEAL live-loaded packing은 spring loading으로 packing material 수명 동안 지속 하중을 제공하도록 설계되며, 제조사는 이를 통해 packing box 조정 필요를 줄이고 일부 적용에서는 없앨 수 있다고 설명한다. 이는 해당 제품의 성능 설명이며 모든 live-loaded packing이 무정비라는 뜻은 아니다.
- `bellows_backup_packing_boundary` (`core`): Fisher ENVIRO-SEAL bellows bonnet은 stem seal을 통한 대기 방출을 줄이도록 설계되며, 해당 제품 구성도에는 bellows 위쪽의 packing이 표시된다. 적용 시 제조사가 제시한 pressure-temperature rating과 pressure·temperature·travel에 따른 cycle-life 조건을 확인하며, 이 특정 제품 자료를 모든 bellows 설계의 보편 보증으로 일반화하지 않는다.
- `low_emission_qualification_field_boundary` (`core`): ISO 15848-1의 저배출 성능은 규정된 형식시험 조건에서 평가된다. 이 결과만으로 개별 현장 설치 상태, stem 상태와 유지보수 후 성능을 자동 보증하지 않는다.
- `fugitive_emission_source_monitoring` (`core`): Fugitive emission 평가는 packing, bonnet·body joint와 accessory connection의 source, monitoring point, background와 measurement condition을 구분한다.
- `concentration_mass_emission_boundary` (`core`): Local concentration reading은 측정지점의 농도이고 mass-emission rate는 flow와 species mass를 포함하므로 동일한 물리량이 아니다.
- `screening_bagging_quantification_methods` (`core`): Sniffing·screening은 누설 source 탐지와 상대 비교에 사용하고 bagging·enclosure·flow measurement는 정량화를 위해 별도 조건과 장비가 필요하다.
- `packing_adjustment_replacement_inspection` (`core`): Packing leakage 조치는 controlled gland adjustment, packing replacement, stem·shaft surface와 packing-box inspection을 포함하며 과도한 조임을 피한다.
- `as_found_as_left_leakage` (`core`): 밸브 정비 전후 누설시험을 비교할 때는 as-found와 as-left 결과를 구분하고, 시험유체·차압·온도·측정방법·단위와 적용 누설등급 등 시험기준의 비교 가능성을 확인한다. 조건이 다르면 누설 수치 차이만으로 정비 효과를 단정하지 않는다. 기록의 필수 항목은 적용 규격과 프로젝트 절차에 따른다.
- `seat_packing_acceptance_separation` (`core`): Seat leakage acceptance와 packing fugitive-emission acceptance는 leakage path, method, unit와 governing requirement가 다르므로 별도 판정한다.
- `orientation_thermal_cycle_history` (`core`): Valve orientation, thermal state, pressure cycle, stroke cycle와 long-term service history는 seat·packing leakage의 field context이다.
- `specification_test_lifecycle_workflow` (`core`): Leakage 관리 workflow는 specification→selection→shop test→installation→commissioning→monitoring→maintenance→as-left verification 순서로 구성한다.
- `measurement_calibration_detection_uncertainty` (`core`): 미국 40 CFR Part 60 Appendix A-7 Method 21의 VOC equipment-leak screening은 instrument response factor, calibration precision과 response time을 평가한다. Calibration precision은 analyzer 투입 전 및 이후 3개월 또는 다음 사용 시점 중 늦은 때에 확인하고 calibration gas 값의 10% 이하로 하며, response time은 30초 이하로 한다. 이 기준은 Method 21에 따른 fugitive-emission screening에 한정하며 ANSI/FCI seat-leakage 시험이나 보편적 measurement-uncertainty 보고요건으로 확대하지 않는다.
- `false_pass_false_fail_background` (`core`): EPA Method 21의 Type II ‘no detectable emissions’ 판정은 먼저 local ambient VOC concentration을 측정하고 source 표면 농도와 비교한다. 주변 emission이 ambient 측정을 간섭하면 더 가까운 위치에서 배경을 측정할 수 있지만 source에서 25 cm보다 가까워서는 안 된다. 이 절차는 해당 VOC fugitive-emission screening 방법에 한정되며 seat-leakage 시험이나 온도 drift 등 모든 오판 원인의 일반 규칙으로 확대하지 않는다.
- `standard_edition_exact_citation` (`core`): Leakage class, test procedure와 emission qualification은 적용 standard, edition, amendment와 purchaser requirement를 exact citation으로 확인한다.
- `vendor_purchase_spec_alignment` (`core`): Vendor datasheet, quotation guarantee, purchase specification와 acceptance test procedure의 class, medium, pressure, unit와 direction을 일치시킨다.
- `topic1_topic3_topic10_boundary` (`core`): Actuator thrust와 fail-safe spring sizing은 Topic 1, packing friction·stiction·dynamic response는 Topic 3, balanced·unbalanced trim과 balance-seal mechanics는 Topic 10이 소유한다.
- `topic11_topic12_topic14_boundary` (`core`): Positioner·I/P calibration은 Topic 11, valve signature와 predictive diagnostics는 Topic 12, severe-service material·cryogenic·high-temperature package design은 Topic 14가 소유한다.
- `topic15_topic16_standard_boundary` (`core`): 이 Topic은 seat-leakage와 packing-emission 평가를 다룬다. SIS·ESD final-element integrity, PST와 proof-test credit는 final-element safety Topic이, control-valve package selection과 lifecycle economics는 valve selection/lifecycle Topic이 소유한다.
<!-- END CANONICAL_FACT_ANCHORS_SYNC -->
