# 제어밸브 포지셔너·I/P 변환기·부스터·부속기기 및 교정


## 1. Topic 정보

- Topic ID: `control_valve_positioner_ip_converter_booster_accessories_calibration`
- Primary: `PRINCIPLE_INTERPRETATION`
- Secondary: `STRUCTURE`
- Tertiary: `PROCEDURE`
- Difficulty: `FIELD_APPLICATION`
- Importance: `CORE_MUST_PREPARE`

## 2. 핵심 Signal Chain

4–20 mA → I/P → pneumatic signal → positioner → actuator → travel → feedback
Positioner는 command와 actual travel을 비교한다.
I/P는 current를 pneumatic pressure로 변환한다.

## 3. Positioner

Positioner는 local travel-feedback controller이다.
$$e=r-y$$
Output correction은 |e|를 줄이는 negative-feedback 방향이어야 한다.
Pneumatic type은 nozzle-flapper, force balance, relay와 feedback cam을 사용할 수 있다.

## 4. I/P Converter

I/P converter는 current-to-pressure transducer이다.
Travel을 직접 측정하지 않는다.
$$x=\frac{I-I_{min}}{I_{max}-I_{min}}$$
$$P=P_{min}+x(P_{max}-P_{min})$$

## 5. Conventional Mapping

| Current | Pressure |
|---:|---:|
| 4 mA | 3 psi |
| 12 mA | 9 psi |
| 20 mA | 15 psi |

## 6. Direct·Reverse Action

Direct normalized mapping: y=x
Reverse normalized mapping: y=1-x
Positioner action, actuator action과 fail action을 분리한다.

## 7. Feedback Linkage

Lever, pivot, cam, link length, backlash와 full-travel alignment를 확인한다.

## 8. Zero·Span Calibration

1. Supply와 action을 확인한다.
2. Lower input에서 zero를 맞춘다.
3. Upper input에서 span을 맞춘다.
4. Lower endpoint를 재확인한다.
5. Intermediate point를 확인한다.

Fisher 3570 action 변경은 해당 매뉴얼의 별도 절차다. 밸브 조립체를 service에서 분리하기 전에 임시 공정제어를 확보하고, control valve를 bypass한 뒤 positioner input signal·supply pressure를 차단한다. 변경 후 adjustment procedure로 동작을 확인하고 action label을 갱신한다. 이를 모든 positioner나 manual handwheel의 공통 복귀순서로 일반화하지 않는다.

Fisher 3570은 주문된 travel·input range·action으로 출고된다. 제조사 매뉴얼은 운전조건 변경, 분해·재조립, 또는 valve travel과 요구 input range의 불일치가 있을 때 조정 필요성을 검토하고 명판 범위와 현재 조건을 대조하도록 한다. 모든 ΔP 변화나 startup/shutdown이 자동으로 재교정을 요구한다는 뜻은 아니다.

같은 매뉴얼에서 bias spring은 zero/시작점, range spring은 span/full travel, relay-nozzle 조정은 steady-state output pressure를 정한다. 이는 Fisher 3570의 조정구조이며 다른 positioner의 cam, I/P converter 또는 booster 설정을 대변하지 않는다.

같은 매뉴얼에서 bias spring은 zero/시작점, range spring은 span/full travel, relay-nozzle 조정은 steady-state output pressure를 정한다. 이는 Fisher 3570의 조정구조이며 다른 positioner의 cam, I/P converter 또는 booster 설정을 대변하지 않는다.

Positioner endpoint의 표시 travel과 밸브 nominal travel은 장치별 매뉴얼에 따라 확인한다. Masoneilan SVI II ESD는 full stroke가 nominal valve travel보다 큰 일부 valve에서 표시 100%를 nominal travel에 맞추는 STOP OP 보정을 제공한다. Fisher DVC2000은 Travel Cutoff Low가 seat load 확보에 쓰일 수 있다고 설명하고 해당 모델의 0.5% 설정을 권고한다. 이 설정값을 다른 모델에 일반화하지 않는다.

## 9. Multipoint Verification

IEC 62382:2024 Annex A.4의 control-stroke 예는 full-open·full-close 및 25·50·75% 중간점을 포함한다.
중간점은 증가·감소 방향에서 검사해 hysteresis를 확인한다. 시험점과 acceptance criteria는 project loop plan으로 정한다.

## 10. Calibration Error

$$E_{FS}=100\frac{y_{meas}-y_{cmd}}{y_{max}-y_{min}}$$
Tolerance는 site·vendor basis를 확인한다.

## 11. Hysteresis

$$H=y_{up}-y_{down}$$
IEC 62382:2024 Annex A.4 control-stroke 예는 중간 travel을 증가·감소 방향에서 비교해 hysteresis를 확인한다. Up/down 차이만으로 deadband 또는 stiction 원인을 단정하지 않는다. Deadband·stiction·hunting의 상세 진단은 Topic 3이 소유한다.

## 12. Split Range

$$x_s=\frac{I-I_{s,min}}{I_{s,max}-I_{s,min}}$$
각 segment의 own range, gap, overlap와 fail action을 확인한다.

## 13. Volume Booster

Fisher 2625·2625SST·2625NS는 제조사 자료상 설계 deadband 안에서 입력 pilot pressure와 동일한 출력압력을 내는 1:1 volume booster이다.
$$P_{out}=P_{pilot}\quad\text{within the specified deadband, for these models}$$
이는 해당 제품군의 사양이다. 다른 booster 모델의 압력비는 제조사 자료에서 확인하며, volume booster의 압력비를 보편 명제로 단정하지 않는다.
Booster는 큰 입력변화에서 높은 fill·vent flow를 공급하여 stroke speed를 높일 수 있다.
Bypass와 hunting tuning은 Topic 3으로 hand-off한다.

## 14. Filter Regulator

Supply air를 여과하고 pressure를 조절한다.

## 15. Lock-Up Relay

조건부로 actuator chamber pressure를 hold한다.
항상 fail-close를 의미하지 않는다.

## 16. Quick Exhaust

Actuator chamber를 local exhaust로 빠르게 vent한다.
Booster와 다른 장치이다.

## 17. Solenoid Valve

Electrical command에 따라 pneumatic path를 switching한다.
SIS·ESD architecture는 Topic 15가 소유한다.

## 18. Volume Tank

같은 온도·압력대역에서 저장 기체량 변화는 이상기체식 Δn=VΔP/(RT)에 비례한다.
같은 공급 질량유량·부하에서는 더 큰 용적이 저장 공기량과 잠재적 압력지원시간을 늘리지만 충전시간도 늘린다.
실제 유지시간·actuator response는 누설, 부하, 압력대역과 공급·배기 용량에 따라 달라지며 고정된 hold time을 보장하지 않는다.

## 18.1 Tubing·Fitting·Actuator Volume

충전·배기 응답은 actuator 요구 기체량과 positioner·booster·배관 경로의 실제 유량용량에 좌우된다.
제한적 경로는 압력강하와 응답지연을 만들 수 있다. Fisher VBL 매뉴얼은 booster 용량수요에 맞춘 배관과 actuator 연결부 선정을 지시한다.
Tube size, pressure drop과 stroke time은 모델 용량·배관 구성·부하조건으로 산정하며 보편값으로 단정하지 않는다.

## 19. Bench Set과 Calibration

Bench set은 actuator spring force range이다.
Positioner calibration은 command와 travel relation을 맞춘다.
같은 작업이 아니다.

## 20. Loop Test

IEC 62382 loop functional check 목적은 한 시험에서 구성 loop의 개별 및 통합 동작을 확인하는 것이다.
Electropneumatic valve에서는 실제 구성에 따라 DCS command, current, I/P·positioner/actuator pressure, travel·feedback point를 loop plan에 맞춰 확인한다.

## 21. Failure Response

IEC 62382:2024 Annex A.4는 actuator failure simulation(예: air 또는 electrical signal loss) 후 올바른 reaction을 확인하는 예를 든다.
시험 시나리오와 기대 fail position은 실제 loop 설계·acceptance criteria에 따르며 SIS validation을 대신하지 않는다.

## 22. As-Found·As-Left

Calibration 전 as-found 상태와 조정·검증 후 as-left 상태를 구분해 기록한다.
Current, pressure, travel, hysteresis 등 항목과 acceptance 기준은 장치와 적용 절차에 맞춘다.
Fisher DVC6200은 calibration 전에 signature 진단으로 as-found data를 취득할 수 있으며, NIST는 calibration report에 pre/post data를 포함하라고 권고한다.

## 23. Topic 경계

- Topic 1: thrust, bench force와 spring sizing
- Topic 3: deadband, stiction, hunting와 response
- Topic 4: actuator type과 general structure
- Topic 10: balanced trim과 balance-seal friction
- Topic 12: smart diagnostics와 valve signature
- Topic 15: SIS·ESD·PST
- Topic 16: full package workflow

## 24. 대표 오답

- Positioner와 I/P는 같은 장치이다.
- I/P가 actual travel을 측정한다.
- Positioner는 open-loop device이다.
- Direct action은 항상 fail-open이다.
- 4 mA는 0 psi이다.
- Fisher 2625·2625SST·2625NS가 제조사 명시 1:1 pressure follower가 아니라 압력비 증폭기라고 설명한다.
- Quick exhaust와 booster는 같다.
- Lock-up은 항상 fail-close이다.
- Bench set과 calibration은 같다.
- Upstroke만 확인하면 된다.

## 25. 고득점 답안 기준

1. 전체 signal chain을 제시한다.
2. Positioner와 I/P를 구분한다.
3. Negative feedback와 error를 설명한다.
4. Current-pressure mapping을 계산한다.
5. Direct·reverse action과 fail action을 분리한다.
6. Multipoint up·down calibration을 설명한다.
7. Split-range local mapping을 설명한다.
8. Booster와 accessory 기능을 구분한다.
9. Failure response와 loop test를 포함한다.
10. Topic 1·3·4·10·12·15·16 경계를 명시한다.

<!-- BEGIN CANONICAL_FACT_ANCHORS_SYNC (auto-generated by scripts/sync_topic_sheets.py; do not edit manually) -->
## Canonical Fact Anchors Snapshot (`rubrics/topic_packs/control_valve_positioner_ip_converter_booster_accessories_calibration/fact_anchor.json`)

- **topic_id**: `control_valve_positioner_ip_converter_booster_accessories_calibration`
- **title_ko**: 제어밸브 포지셔너·I/P 변환기·부스터·부속기기 및 교정
- **question_type**: `PRINCIPLE_INTERPRETATION` | **difficulty**: `FIELD_APPLICATION` | **anchors**: `40`

- `control_valve_positioner_accessory_scope` (`core`): 제어밸브 positioner·I/P·booster package를 검토할 때는 선택된 기기의 signal interface, position/pressure feedback, direct·reverse 및 split-range mapping, calibration과 failure response를 서로 연결해 확인한다. 이 확인은 모델·배관·actuator 구성별 검증이며 모든 package가 같은 architecture나 fail action을 가진다는 뜻은 아니다.
- `command_ip_positioner_actuator_feedback_chain` (`core`): Fisher 3582i 및 유사한 전공 변환 조합에서는 electrical current→I/P 변환→pneumatic positioner input→actuator pressure→stem travel feedback의 기능 chain을 구분한다. Converter의 장착 위치와 package 통합 여부는 선택한 구성별로 확인한다.
- `positioner_travel_feedback_controller` (`core`): Positioner는 command와 actual travel을 비교하여 local position error를 줄이는 feedback controller이다.
- `position_error_negative_feedback` (`core`): Position error는 e=r-y이며 positioner output은 error magnitude를 줄이는 negative-feedback 방향이어야 한다.
- `pneumatic_positioner_force_balance_mechanism` (`core`): Pneumatic positioner 설계에는 nozzle–flapper와 pneumatic relay, bellows/beam 및 travel feedback linkage를 조합한 방식이 있다. Fisher 3582가 한 사례이며, Fisher 3582i의 582i 전공변환부는 별도의 force-balanced beam·nozzle–flapper 구조를 사용한다. 이 구성을 모든 positioner에 일반화하지 않는다.
- `electropneumatic_positioner_separate_ip_boundary` (`core`): Integrated electropneumatic positioner와 separate I/P+pneumatic positioner 구조를 구분한다.
- `ip_converter_current_pressure_transduction` (`core`): I/P converter는 current-to-pressure transducer이며 valve travel feedback controller가 아니다.
- `normalized_current_command` (`core`): Normalized current command는 x=(I-Imin)/(Imax-Imin)이며 Imax>Imin domain을 갖는다.
- `ip_linear_pressure_mapping` (`core`): I/P linear mapping은 Pcmd=Pmin+x(Pmax-Pmin)이며 Pmax>Pmin domain을 갖는다.
- `conventional_4_20ma_3_15psi_endpoints` (`core`): Conventional 4–20 mA·3–15 psi range에서 4·12·20 mA는 각각 3·9·15 psi에 대응한다.
- `ip_supply_air_dependency` (`core`): I/P와 pneumatic positioner의 동작은 제품 규격에 맞는 supply-air 품질·압력과 actuator/output load에 의존한다. 허용조건과 영향 크기는 제품·package별 사양을 확인하며, air-quality 요구를 성능오차와 혼동하지 않는다.
- `positioner_direct_reverse_action` (`core`): Fisher 3582에서는 Direct·reverse action을 입력 증가에 대한 actuator casing pneumatic pressure 방향으로 구분한다. Direct-acting은 압력을 증가시키고 reverse-acting은 감소시킨다. Valve open/close 또는 fail action은 actuator·valve 구성과 따로 확인한다.
- `actuator_action_fail_action_separation` (`core`): Positioner action, actuator air action, spring action과 valve fail action을 독립적으로 구분한다.
- `travel_feedback_linkage_cam_alignment` (`core`): Fisher 3582에서는 stem travel feedback cam·shaft arm·linkage의 올바른 설치와 정렬이 positioner 동작과 calibration에 필요하다. 부적절한 cam 설치나 느슨한 linkage는 시작 travel을 맞추지 못하는 원인으로 매뉴얼에 제시되며, 정량 선형성 오차는 제품별 자료 없이 일반화하지 않는다.
- `positioner_zero_span_travel_calibration` (`core`): Fisher 3582 calibration에서는 low-input endpoint로 zero를 맞추고 high-input endpoint에서 travel을 조정하며, travel 조정 뒤 zero 조정을 반복한다. 다른 모델의 조정 절차와 intermediate test point는 해당 제품 설명서와 승인된 acceptance 기준을 따른다.
- `multipoint_upstroke_downstroke_verification` (`core`): IEC 62382:2024 Annex A.4의 control-stroke 예에서는 full-open·full-close와 중간 25·50·75% travel을 확인하고, 중간점은 증가·감소 방향 모두에서 검사해 hysteresis를 확인한다. 실제 loop의 시험점과 acceptance criteria는 project별 loop test plan에 정한다.
- `split_range_local_mapping` (`core`): Split-range 각 segment는 own local current range로 normalization하고 gap·overlap·action을 확인한다.
- `volume_booster_flow_capacity_function` (`core`): Volume booster는 actuator의 fill·vent pneumatic flow capacity를 높여 stroke speed를 개선할 수 있다.
- `booster_pressure_follower_boundary` (`core`): Fisher 2625·2625SST·2625NS volume booster는 제조사 설명상 설계 deadband 내에서 입력 pilot pressure와 동일한 출력압력을 내는 1:1 장치이다. 이는 해당 모델에 한정되며 다른 booster의 압력비는 모델 자료로 확인한다.
- `booster_bypass_hunting_topic3_handoff` (`core`): Booster bypass·sensitivity와 hunting tradeoff의 dynamic tuning은 Topic 3으로 hand-off한다.
- `filter_regulator_supply_conditioning` (`core`): Filter regulator는 구성된 filter element로 입자와 액상 응축수를 분리·배출하고 downstream pressure를 조절한다. 수증기 제거 성능이나 미세도는 장치 구성·등급에 따르며 일반화하지 않는다.
- `lockup_relay_supply_failure_holding` (`core`): Lock-up relay는 설정 조건에서 actuator chamber pressure를 hold할 수 있으며 결과는 package configuration에 의존한다.
- `quick_exhaust_rapid_vent_function` (`core`): Quick-exhaust valve는 actuator chamber air를 local exhaust port로 빠르게 vent한다.
- `solenoid_on_off_pneumatic_switching` (`core`): Solenoid valve는 electrical command에 따라 pneumatic path를 on/off 또는 switch한다.
- `volume_tank_energy_storage_response_tradeoff` (`core`): 같은 온도와 압력대역에서 volume tank의 저장 기체량 변화는 이상기체식 Δn=VΔP/(RT)에 비례한다. 따라서 동일한 공급 질량유량과 부하 조건에서는 탱크 용적이 커질수록 저장 공기량·잠재적 압력지원시간이 늘지만 충전시간도 길어진다. 실제 holding time과 actuator response는 누설, 부하, 압력대역 및 공급·배기 용량에 좌우된다.
- `tubing_output_capacity_pressure_drop` (`core`): 공압 제어밸브의 actuator 충전·배기 응답은 actuator 요구 기체량과 positioner·booster·배관·fitting의 유량용량에 좌우된다. 유한한 유량에서 제한적이거나 과소 선정된 경로는 압력강하와 응답지연을 만들 수 있으므로, Fisher VBL 매뉴얼처럼 해당 기기 용량 요구에 맞게 배관과 actuator 연결부를 선정해야 한다. 실제 소요시간·압력강하는 모델과 설치조건으로 산정하며 보편 tube size를 가정하지 않는다.
- `bench_set_calibration_boundary` (`core`): Actuator bench set은 spring force range이고 positioner calibration은 command-travel relation 조정이므로 서로 다른 작업이다.
- `seat_endpoint_overtravel_mechanical_stop` (`core`): Positioner endpoint 설정은 장치별 지침에 따른다. Masoneilan SVI II ESD는 full stroke가 nominal valve travel보다 큰 경우 표시 100%를 nominal travel에 맞추는 STOP OP 보정을 제공한다. Fisher DVC2000은 Travel Cutoff Low가 seat load 확보에 쓰일 수 있다고 설명하고 해당 모델의 0.5% 설정을 권고한다. 이 기능·수치를 다른 모델에 일반화하지 않는다.
- `command_pressure_travel_loop_test` (`core`): IEC 62382:2024의 loop functional check는 한 시험에서 loop의 모든 구성요소를 exercise하여 개별·통합 동작을 확인한다. Electropneumatic valve loop에서는 적용 구성에 따라 DCS command, loop current, I/P·positioner pressure, actuator pressure, travel 및 feedback point를 loop plan대로 교차 확인한다.
- `hysteresis_deadband_stiction_topic3_handoff` (`core`): IEC 62382:2024 Annex A.4의 control-stroke 예는 중간 travel을 증가·감소 방향에서 비교해 hysteresis를 확인한다. Up/down 차이만으로 deadband 또는 stiction 원인을 단정하지 않으며, 상세 진단과 개선은 Topic 3에서 다룬다.
- `air_quality_leakage_nozzle_restriction_failure` (`important`): Air leakage, moisture, oil, particulate와 nozzle restriction은 positioner·I/P failure 원인이 될 수 있다.
- `loss_signal_air_power_failure_response` (`important`): IEC 62382:2024 Annex A.4의 control-stroke 예는 actuator failure simulation(예: instrument air 또는 electrical signal loss) 후 올바른 reaction을 확인하도록 한다. 어떤 failure를 시험할지와 기대 fail position은 loop·actuator·accessory 구성 및 project criteria에 따라 정한다.
- `operating_pressure_case_calibration_validity` (`important`): Fisher 3570 positioner는 주문된 travel·input signal range·action으로 출고되며, 제조사는 operating condition 변경, 분해·재조립 또는 valve travel과 요구 input range 불일치 시 조정이 필요하다고 설명한다. 조정 전 nameplate의 input range와 valve travel을 현재 조건과 대조한다. 이는 모든 startup·shutdown 또는 ΔP 변화가 calibration을 무효화한다는 뜻은 아니다.
- `maintenance_bypass_manual_operation_boundary` (`important`): Fisher 3570의 action 변경 절차는 valve assembly를 service에서 분리하기 전 임시 process control을 두고, control valve를 bypass하며 positioner input signal과 supply pressure를 차단하도록 한다. 변경 후에는 adjustment procedure에 따라 동작을 확인하고 action label을 갱신한다. 이는 3570 모델 절차이며 보편적인 manual-handwheel 복귀 순서는 아니다.
- `as_found_as_left_traceability` (`important`): Positioner calibration·diagnostic 작업에서는 조정 전 상태(as-found)와 조정·검증 후 상태(as-left)를 구분해 기록한다. Fisher DVC6200 문서는 calibration 전 signature 진단으로 as-found data를 확보할 수 있다고 설명하고, NIST는 calibration report에 pre/post calibration data를 포함할 것을 권고한다. 현재·압력·travel·hysteresis 항목과 acceptance 기준은 기기 및 적용 절차에 맞추며 보편적 고정 record set이라고 단정하지 않는다.
- `vendor_action_cam_relay_setting_crosscheck` (`important`): Fisher 3570의 제조사 설정은 주문된 travel·input range·action을 따른다. 이 모델에서 bias spring은 zero/시작점, range spring은 input range에 대한 전체 travel/span, relay-nozzle 조정은 steady-state output pressure를 정한다. 조정 전 명판의 input range와 valve travel을 현재 조건과 대조한다. 이는 보편적 cam·I/P·booster 설정을 뜻하지 않는다.
- `smart_diagnostics_topic12_handoff` (`core`): Smart-positioner diagnostics, valve signature, friction trend와 predictive maintenance는 Topic 12로 hand-off한다.
- `sis_esd_pst_topic15_handoff` (`core`): SIS·ESD solenoid architecture, partial-stroke test와 SIL validation은 Topic 15로 hand-off한다.
- `package_workflow_topic16_handoff` (`core`): Full valve package, datasheet, vendor bid, installation과 lifecycle workflow는 Topic 16으로 hand-off한다.
- `final_signal_pressure_travel_fail_action_verification` (`important`): 설치·수리 후 end-to-end loop functional check는 실제 configuration에서 command부터 signal/electrical·pneumatic path, valve travel·feedback까지 개별 및 통합 기능을 확인하며, 설계된 failure reaction은 계획된 시험과 acceptance criteria에 따라 확인한다. 이 절차는 SIS validation을 대신하지 않는다.
<!-- END CANONICAL_FACT_ANCHORS_SYNC -->
