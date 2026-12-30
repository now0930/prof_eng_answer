# 전자기기 오차·Noise·Drift·Tolerance·Aging·Power 영향 및 대책

## 1. Topic identity

- Topic ID: `electronics_error_noise_drift_tolerance_aging_power_mitigation`
- Criterion: `IC-2027-W-1-4`
- Lane: `SOFTWARE_LLM_LANE_A`
- Primary Question Type: `PRINCIPLE_INTERPRETATION`
- Difficulty: `FIELD_APPLICATION`
- Historical frequency: 사용하지 않음

## 2. 출제 의도

이 Topic은 센서 하나의 오차를 설명하는 문제가 아니다.

다양한 계측전자에 공통인 오차 분석 원리를 다룬다. 아래는 가능한 신호 경로의
예시이며, 모든 장치가 같은 블록이나 순서를 갖는다는 뜻은 아니다.

`Sensor/interface → analog stage(s) → reference/power and/or ADC → output`

실제 회로에 존재하고 성능에 기여하는 오차·잡음 항목을 식별한다. 예를 들어
offset, gain, linearity, noise, drift, component tolerance, aging, power/reference
sensitivity, ADC quantization 등이 있으나 적용 항목은 구성과 조건에 따라 다르다.
각 항목은 회로 전달관계에 따라 공통 입력 또는 출력 기준점으로 환산해 결합한다.

원인에 맞는 mitigation을 적용한 뒤 줄어든 항목과 잔류 불확도를 다시 검증한다.

## 3. Error Classification

전자오차는 최소 다음을 구분한다.

### Systematic error

반복 가능한 방향성을 갖는 오차.

예:

- Offset
- Gain error
- Linearity error
- Reference scale error

### Random error

순간값이 불규칙하게 변하는 확률적 성분.

대표적으로 noise가 있다.

### Drift

Temperature, time, supply, self-heating, operating condition 등의 변화에 따라 parameter가 변한다.

오차 종류를 모두 “noise”라고 표현하면 대책도 잘못 선택하게 된다.

## 4. Offset Error

Offset error는 zero 또는 기준 입력에서 일정한 출력 bias가 나타나는 성분이다.

주요 회로 원인:

- Amplifier input offset
- Bias current × source resistance
- Reference mismatch
- Leakage
- Unbalanced interface

Calibration 또는 auto-zero 구조로 보정할 수 있지만 원인과 장기 drift를 같이 봐야 한다.

## 5. Gain Error

Gain error는 이상적 transfer slope와 실제 slope의 차이다.

원인:

- Resistor ratio
- Amplifier gain accuracy
- Reference scale
- ADC full-scale path

Offset을 제거해도 gain error는 남을 수 있다.

## 6. Linearity Error

Linearity error는 offset과 gain을 제거한 뒤에도 transfer characteristic이 이상적인 관계에서 벗어나는 성분이다.

따라서 zero/span 두 점 calibration만으로 완전히 제거되지 않을 수 있다.

## 7. Random Noise

Random noise는 측정값의 순간 분산을 증가시킨다.

전자회로 noise source 예:

- Thermal noise
- Shot noise
- Amplifier input noise
- Reference noise
- Conversion noise
- External coupling

Noise는 amplitude만 볼 것이 아니라 measurement bandwidth와 함께 봐야 한다.

## 8. Noise Bandwidth

Noise spectral density가 존재하면 측정 bandwidth가 넓을수록 integrated noise가 커질 수 있다.

Bandwidth를 줄이면 noise는 감소할 수 있다.

그러나:

- Response time 증가
- Transient attenuation
- Phase delay

가 발생할 수 있다.

따라서 signal bandwidth를 먼저 정의한다.

## 9. SNR / Dynamic Range

SNR은 유효신호와 noise의 상대 크기를 본다.

Dynamic range는 큰 신호와 작은 신호를 모두 유효하게 다룰 수 있는 범위를 본다.

ADC bit 수만 높인다고 front-end noise floor가 자동으로 낮아지지 않는다.

## 10. Drift

Drift는 일정 component가 operating condition에 따라 변하는 현상이다.

원인 예:

- Temperature
- Self-heating
- Supply variation
- Humidity/contamination 영향
- Time
- Mechanical/thermal stress history

Offset drift와 gain drift를 구분할 수 있다.

## 11. Temperature Coefficient

Temperature coefficient는 온도 변화에 대한 parameter 민감도이다.

전체 회로에서는 다음이 누적될 수 있다.

- Resistor ratio tempco
- Reference tempco
- Amplifier offset drift
- Gain drift
- Sensor-interface network drift

따라서 component 하나의 tempco가 아니라 sensitivity와 error budget으로 본다.

## 12. Tolerance

Tolerance는 component nominal value의 제조 편차다.

예:

- Resistor value tolerance
- Reference initial accuracy
- Amplifier gain tolerance

Tolerance는 drift와 다르다.

`Tolerance = initial manufacturing spread`

`Drift = condition/time dependent change`

## 13. Tolerance Propagation

Component tolerance는 circuit sensitivity를 통해 output error로 변환된다.

방법:

- Worst-case analysis
- Statistical analysis
- Sensitivity analysis

목표는 모든 숫자를 나열하는 것이 아니라 dominant contributor를 찾는 것이다.

## 14. Aging

Aging은 장기 사용 또는 보관 중 parameter가 변하는 현상이다.

초기 tolerance와 다르다.

또한 단기 temperature drift와도 구분한다.

Aging은:

- Reference long-term stability
- Resistor long-term drift
- Capacitor change
- Contact/interface degradation

등을 통해 calibration stability를 악화시킬 수 있다.

## 15. Power Supply Variation

Local electronics의 supply 상태도 error source다.

- Supply variation
- Ripple
- Regulator noise
- Reference movement
- Excitation variation

이 disturbance가 amplifier/reference/ADC/sensor excitation을 통해 output으로 전달되는 sensitivity를 평가한다.

## 16. PSRR

PSRR은 supply disturbance가 circuit output 또는 input-referred error로 전달되는 정도를 나타낸다.

PSRR은 frequency와 operating condition에 따라 달라질 수 있다.

따라서 nominal 단일 수치가 모든 주파수의 supply disturbance 제거를 보장한다고 설명하면 안 된다.

## 17. Reference Error

Reference는 scale을 결정하는 핵심 component가 될 수 있다.

주요 error:

- Initial accuracy
- Temperature coefficient
- Noise
- Load sensitivity
- Aging

ADC reference 또는 bridge excitation과 연결되면 gain/scale error로 직접 전파될 수 있다.

## 18. ADC Quantization

ADC는 연속값을 유한 code로 변환한다.

Quantization은 discretization error다.

그러나 ADC total accuracy에는 다음도 포함된다.

- Offset
- Gain
- INL
- DNL
- Reference error
- Noise

따라서 quantization 또는 bit 수만으로 accuracy를 판단하지 않는다.

## 19. Resolution vs Accuracy

Resolution:

`얼마나 작은 code step을 구분할 수 있는가`

Accuracy:

`실제 변환값이 true value에 얼마나 가까운가`

고해상도 ADC가 반드시 고정확도 ADC는 아니다.

## 20. Sampling / Aliasing

Sampling system에서는 signal bandwidth에 적합한 sampling과 anti-alias filtering이 필요하다.

Aliasing은 대역 밖 신호가 잘못된 저주파 성분으로 보이는 현상이다.

이는 quantization noise와 다른 mechanism이다.

## 21. Filtering

Filter는 noise mitigation에 유효하다.

하지만 cutoff/order 선정에 따라:

- Noise reduction
- Response delay
- Phase distortion
- Transient loss

trade-off가 생긴다.

Filter는 deterministic offset/gain error를 자동 보정하지 않는다.

## 22. Calibration

Calibration은 traceable reference와 비교하여 반복 가능한 systematic error를 추정하고 보정한다.

주로:

- Offset
- Gain
- Scale

보정에 유효하다.

그러나 calibration 한 번으로:

- Random noise
- Future drift
- Aging

이 영구 제거되지는 않는다.

## 23. Calibration Interval

Calibration interval은 다음을 기준으로 정한다.

- Stability history
- Drift trend
- Required uncertainty/accuracy
- Environment
- Usage criticality
- Maintenance cost

모든 device에 동일한 fixed interval을 적용하는 방식은 부적절하다.

## 24. Circuit-Level Mitigation

원인에 따라 다음을 사용할 수 있다.

- Low-noise amplifier
- Low-drift reference
- Matched resistor network
- Ratiometric architecture
- Differential measurement
- Auto-zero / chopper
- Decoupling
- Local filtering
- PCB return-current control
- Sensitive-node protection

모든 방법에는 cost, bandwidth, complexity trade-off가 있다.

## 25. PCB / Local Layout

Local electronics layout은 coupling error에 영향을 준다.

- Return current path
- Analog/digital partition
- Decoupling
- Reference routing
- High-impedance node protection
- Short sensitive loop

하지만 plant grounding topology와 field shield termination은 별도 Topic이다.

## 26. Error Budget

각 contributor를 공통 기준으로 환산한다.

예:

`Input-referred error`

또는

`Output-referred error`

그 뒤:

- Offset
- Gain
- Noise
- Tolerance
- Temperature drift
- Reference
- ADC
- Supply sensitivity

를 결합한다.

목적은 total error만 구하는 것이 아니라 dominant contributor를 찾는 것이다.

## 27. Worst-case vs RSS

모든 error를 한 방식으로 더하지 않는다.

Deterministic limit 또는 완전히 correlated contribution은 worst-case가 보수적일 수 있다.

독립적인 random contributor는 RSS 같은 statistical combination을 사용할 수 있다.

전제는 correlation과 distribution을 확인하는 것이다.

## 28. Diagnosis

전자오차가 발생하면 먼저 “noise”라고 단정하지 않는다.

확인 순서 예:

- Zero
- Span
- Signal level
- Temperature trend
- Supply/reference
- Bandwidth
- Time trend
- Channel correlation

이 데이터를 사용해 offset/gain/noise/drift/power path를 분리한다.

## 29. Mitigation Hierarchy

대책은 원인에 맞게 조합한다.

`Source reduction → Sensitivity/coupling reduction → Conditioning/filtering → Calibration/compensation → Monitoring/recalibration`

하나의 대책이 모든 error mechanism을 제거한다고 가정하지 않는다.

## 30. Residual Verification

대책 후 다시 확인한다.

- Zero/span
- Noise level
- Temperature sensitivity
- Supply sensitivity
- Repeatability
- Long-term trend

Residual error가 requirement와 error budget을 만족해야 한다.

## 31. Ownership Boundary

### Topic 1 — Power/Grounding/EMC

`instrumentation_power_grounding_shielding_ups_ground_loop_emc`

소유:

- Plant power quality
- Grounding topology
- Shield termination
- Ground loop
- Field EMC diagnosis

Topic 5 소유:

- Local regulator/reference
- PSRR
- PCB-level coupling contributor
- Electronics error chain

### Topic 3 — Environmental Qualification

`instrumentation_environmental_emc_emi_temperature_humidity_vibration_qualification`

소유:

- Qualification setup
- Stress
- Monitoring
- Pass/fail evidence

Topic 5 소유:

- Temperature drift mechanism
- Aging/error mechanism

### Topic 4 — Hardware Lifecycle

`control_hardware_lifecycle_panel_architecture_component_selection_production_verification`

소유:

- Architecture
- Component selection governance
- Design verification
- Manufacturing
- Production verification

Topic 5 소유:

- Component/circuit error mechanism
- Error budget
- Mitigation rationale

### Sensor-specific Topics

각 센서의 sensing principle과 sensor-specific compensation은 해당 Topic이 소유한다.

Topic 5는 여러 센서 interface에 공통인 electronics error를 소유한다.

### Metrology / Calibration Topics

Accuracy, precision, repeatability, uncertainty와 traceability의 일반 정의는 metrology Topic이 소유한다.

Topic 5는 그 결과에 기여하는 circuit-level error source를 소유한다.

## 32. 고득점 답안 조건

고득점 답안은 다음을 포함한다.

- Systematic/random/drift 구분
- Offset/gain/linearity 구분
- Noise-bandwidth 관계
- Tolerance/drift/aging 구분
- Supply/reference/PSRR
- ADC resolution ≠ accuracy
- Error budget
- Worst-case vs RSS
- Filtering/calibration 역할과 한계
- Residual verification
- Adjacent Topic ownership boundary

## 33. Fixed-number policy

다음은 universal fixed number를 사용하지 않는다.

- PSRR
- Drift
- Tolerance
- Filter cutoff
- Calibration interval

Device, frequency, environment, requirement와 source data에 따라 달라진다.

Historical frequency는 근거가 없으므로 사용하지 않는다.

<!-- BEGIN CANONICAL_FACT_ANCHORS_SYNC (auto-generated by scripts/sync_topic_sheets.py; do not edit manually) -->
## Canonical Fact Anchors Snapshot (`rubrics/topic_packs/electronics_error_noise_drift_tolerance_aging_power_mitigation/fact_anchor.json`)

- **topic_id**: `electronics_error_noise_drift_tolerance_aging_power_mitigation`
- **title_ko**: 전자기기 오차·Noise·Drift·Tolerance·Aging·Power 영향 및 대책
- **question_type**: `PRINCIPLE_INTERPRETATION` | **difficulty**: `FIELD_APPLICATION` | **anchors**: `36`

- `eem_scope_chain` (`core`): 아날로그 측정 신호체인의 성능을 평가할 때에는 실제 구성에 존재하는 센서·아날로그 단계·reference·ADC 등의 관련 오차와 잡음 기여를 식별하고, 회로 전달관계에 따라 공통 기준점(입력 또는 출력)으로 환산·결합해 전체 성능 요구와 비교한다. 보정·보상·신호처리로 줄일 수 있는 항목과 잔류 불확도는 신호체인 구조와 적용 조건에 따라 구분한다.
- `eem_error_classification` (`core`): 전자오차는 반복 가능한 systematic error와 확률적 random error, 조건 또는 시간에 따라 변하는 drift 계열로 구분해야 하며 서로 다른 오차를 하나의 'noise'로 묶으면 원인과 대책을 잘못 선택할 수 있다.
- `eem_offset_error` (`core`): Offset error는 입력이 기준값 또는 zero일 때 출력에 일정하게 더해지는 bias 성분으로, 증폭기 input offset, bias current에 의한 voltage drop, reference mismatch와 같은 회로원인으로 발생할 수 있다.
- `eem_gain_error` (`core`): Gain error는 이상적인 transfer slope와 실제 slope의 차이로 입력 크기에 비례해 오차가 커지며 resistor ratio, amplifier gain accuracy, reference scale과 ADC full-scale path가 원인이 될 수 있다.
- `eem_linearity_error` (`core`): Linearity error는 offset과 gain을 제거한 뒤에도 실제 transfer가 이상적인 직선 또는 정의된 특성에서 벗어나는 성분으로, 단순 zero/span calibration만으로 완전히 제거되지 않을 수 있다.
- `eem_random_noise` (`core`): Random noise는 순간값이 불규칙하게 변하는 확률적 성분이며 thermal noise, shot noise, amplifier/input noise, reference noise, conversion noise와 외부 결합 성분이 측정 bandwidth 안으로 들어오면 분산과 repeatability를 악화시킨다.
- `eem_noise_bandwidth` (`core`): Noise의 영향은 spectral density뿐 아니라 측정 bandwidth에 의존하므로 bandwidth를 줄이면 적분 noise를 낮출 수 있지만 response time과 dynamic signal 보존 사이의 trade-off를 고려해야 한다.
- `eem_snr_dynamic_range` (`core`): Signal-to-noise ratio와 dynamic range는 작은 유효신호가 전자 noise floor에 묻히지 않는지 평가하는 지표이며 단순 ADC bit 수만 높인다고 front-end noise floor가 자동으로 낮아지는 것은 아니다.
- `eem_drift_definition` (`core`): VIM의 계측학적 의미에서 instrumental drift는 측정량이나 인식된 영향량 변화 때문이 아니라 계측기의 계량특성 변화 때문에 지시값이 시간에 따라 연속 또는 점진적으로 변하는 현상이다. 전자부품 자료가 온도에 따른 offset 변화를 ‘drift’로 표기할 수도 있으므로, 검토 시 시간변화와 온도·전원 등 영향량 의존성을 구분하고 각 사양의 조건을 함께 밝혀야 한다.
- `eem_temperature_coefficient` (`core`): Temperature coefficient는 온도 변화에 따른 component parameter 또는 circuit output 변화 민감도를 나타내며 resistor ratio, reference, amplifier offset/gain과 sensor-interface network의 temperature drift가 전체 error budget에 누적될 수 있다.
- `eem_tolerance_definition` (`core`): Tolerance는 제조 시점의 component nominal value 주변 허용 편차 또는 분포를 의미하며, drift처럼 동일 component가 운전 중 시간·온도에 따라 변하는 현상과 동일하지 않다.
- `eem_tolerance_propagation` (`core`): 여러 component tolerance가 output에 미치는 영향은 circuit sensitivity를 따라 전파되므로 worst-case 또는 통계적 방법으로 error budget을 구성하고 dominant contributor를 식별해야 한다.
- `eem_aging_definition` (`core`): Aging은 장기 사용·보관·stress 이력에 따라 component parameter가 시간에 걸쳐 변화하는 현상으로 초기 tolerance와 단기 temperature drift를 통과한 후에도 장기 calibration stability를 악화시킬 수 있다.
- `eem_aging_reliability_boundary` (`important`): Voltage-reference의 장기 출력 drift는 부품이 즉시 기능고장하지 않더라도 시스템 accuracy를 제한할 수 있다. 따라서 장기 parametric drift를 catastrophic failure와 구분하고, 실제 정확도 요구·부품 안정성·환경에 따라 부품 선정과 교정/유지관리 필요성을 판단하되 보편적인 교정주기를 단정하지 않는다.
- `eem_power_supply_sensitivity` (`core`): Local electronics의 supply variation, ripple, regulator noise 또는 ground/reference movement는 amplifier, reference, ADC와 sensor excitation을 통해 출력에 전달될 수 있으므로 supply sensitivity와 rejection을 error path로 평가해야 한다.
- `eem_psrr` (`core`): PSRR은 power-supply 변화가 회로 output 또는 input-referred error로 전달되는 정도를 나타내는 지표이며 주파수와 operating condition에 따라 달라질 수 있어 하나의 고정 수치만으로 모든 조건의 supply 영향이 제거된다고 볼 수 없다.
- `eem_reference_error` (`core`): Voltage/current reference의 initial accuracy, temperature coefficient, noise, load sensitivity와 aging은 gain/scale error와 drift의 공통원인이 될 수 있어 ADC reference와 excitation reference를 독립적인 error contributor로 관리한다.
- `eem_adc_quantization` (`core`): ADC quantization은 연속 입력을 유한 code로 표현하면서 생기는 discretization 성분이며 resolution을 결정하는 요소 중 하나지만 offset, gain, INL/DNL, reference error, noise를 포함한 전체 accuracy와 동일하지 않다.
- `eem_adc_resolution_accuracy` (`core`): ADC resolution은 구분 가능한 code step의 크기 또는 bit 수와 관련되고 accuracy는 실제 변환값이 true value에 얼마나 가까운지를 포함하므로 고해상도 ADC가 반드시 고정확도를 의미하지 않는다.
- `eem_adc_aliasing_boundary` (`important`): Sampling system에서는 Nyquist 조건과 anti-alias filtering이 필요하며 aliasing은 대역 밖 신호가 잘못된 저주파 성분으로 접혀 들어오는 오류로 단순 quantization noise와 구분한다.
- `eem_filter_noise_mitigation` (`core`): Analog/digital filtering은 관심 대역 밖 noise를 줄일 수 있지만 cutoff와 order를 과도하게 제한하면 response delay, phase distortion 또는 유효 transient 손실이 생길 수 있어 signal bandwidth 기준으로 설계해야 한다.
- `eem_filter_not_offset_fix` (`core`): Filter는 random 또는 out-of-band noise 저감에는 유효하지만 steady offset, gain error, deterministic reference error를 원인 제거 없이 자동 보정하지 못하므로 오차 유형별 대책을 구분해야 한다.
- `eem_calibration_systematic` (`core`): Calibration은 traceable reference와 비교하여 반복 가능한 offset/gain/scale error를 추정·보정하는 데 유효하지만 random noise, future drift와 aging을 영구 제거하는 수단은 아니다.
- `eem_calibration_interval` (`core`): Calibration interval은 stability history, drift rate, required uncertainty, environment, usage criticality와 maintenance cost를 근거로 정해야 하며 모든 전자기기에 동일한 고정 주기를 적용할 수 없다.
- `eem_auto_zero_ratiometric` (`important`): Auto-zero/chopper 증폭기는 특정 설계에서 offset과 offset drift를 낮출 수 있지만 chopping 주파수 성분의 switching artifact를 만들 수 있다. Ratiometric 측정은 센서 출력과 ADC 기준에 공통으로 작용하는 excitation/reference 변동을 적절한 비율 구조에서 상쇄할 수 있으나, Vsupply와 Vref가 다르면 별도 오차가 생길 수 있다. Differential amplifier의 matched resistor network는 저항비·온도추종을 통해 CMRR을 개선할 수 있다. 각 방법은 적용 회로와 신호 대역·오차항을 확인해 선택한다.
- `eem_layout_local_mitigation` (`core`): PCB 수준의 noise mitigation은 회로 토폴로지에 맞는 부품 배치·return-current 경로 관리·저임피던스 전원/ground와 적절한 decoupling을 통해 coupling과 supply ripple을 줄이는 방식으로 설계한다. Analog/digital partition이나 ground split은 모든 보드에 일률 적용하지 않고 전류·신호경로·기기 권고를 확인한다. 고임피던스 입력은 누설이 유의한 조건에서 청결·절연과 적절한 guard 구조를 검토한다.
- `eem_ground_emc_boundary` (`core`): Facility/panel grounding topology, shield termination, ground-loop mechanism, cable coupling과 field EMC troubleshooting은 `instrumentation_power_grounding_shielding_ups_ground_loop_emc` Topic이 소유하며, 본 Topic은 PCB/local electronics 내부 error contributor와 local mitigation을 소유한다.
- `eem_environment_qualification_boundary` (`core`): Temperature·humidity·vibration·EMC qualification의 test setup, stress severity, monitoring과 qualification evidence는 `instrumentation_environmental_emc_emi_temperature_humidity_vibration_qualification` Topic이 소유하며, 본 Topic은 temperature/drift/aging 등이 전자오차를 만드는 mechanism을 소유한다.
- `eem_hardware_lifecycle_boundary` (`core`): Hardware architecture, component-selection governance, design verification, manufacturing과 production verification은 `control_hardware_lifecycle_panel_architecture_component_selection_production_verification` Topic이 소유하며, 본 Topic은 그 설계결정에 필요한 electronic error mechanism과 error budget을 소유한다.
- `eem_sensor_specific_boundary` (`core`): RTD, thermocouple, strain gauge/load cell, LVDT/RVDT, piezoelectric sensor 등 각 센서의 sensing principle과 sensor-specific compensation은 해당 센서 Topic이 소유하며, 본 Topic은 여러 센서 interface에 공통으로 나타나는 electronics error chain을 다룬다.
- `eem_metrology_boundary` (`core`): Accuracy, precision, repeatability, uncertainty와 calibration traceability의 일반 정의는 metrology/calibration Topic의 범위이고, 본 Topic은 그 결과에 기여하는 circuit-level offset/gain/noise/drift/tolerance/aging source를 구체적으로 분석한다.
- `eem_error_budget` (`core`): Error budget은 offset, gain, linearity, tolerance, temperature drift, noise, reference, ADC와 power sensitivity 등 contributor를 동일한 input-referred 또는 output-referred 기준으로 환산하여 total error와 dominant source를 평가한다.
- `eem_rss_worstcase` (`core`): 서로 완전히 상관된 deterministic limit는 worst-case 합산이 보수적일 수 있고 독립적인 random contributor는 RSS와 같은 통계적 결합이 적절할 수 있으므로 오차의 상관성과 분포를 확인하지 않고 모든 항을 동일 방식으로 합산하지 않는다.
- `eem_diagnosis_chain` (`important`): 아날로그 계측에서 예상과 다른 오프셋 또는 잡음이 보이면 원인을 곧바로 특정 오차로 단정하지 않는다. DAQ 입력 단자의 실제 신호를 독립 계측기로 확인하고, 입력 설정·배선·센서·샘플링 조건 및 교정 상태를 점검해 신호원과 계측 경로의 문제를 단계적으로 분리한다. 구체적인 점검 항목과 허용 기준은 장치와 측정 조건에 따른다.
- `eem_mitigation_hierarchy` (`core`): 아날로그 측정 신호체인의 오차·잡음 대책은 확인된 기여항목과 회로 구조에 맞춰 선택한다. Calibration·compensation·signal processing은 일부 오차를 줄일 수 있지만 모든 오차를 제거하지는 않으며, 잔류 성분은 전체 성능·불확도 평가에 포함한다. 하나의 보편적인 대책 순서를 가정하지 않는다.
- `eem_residual_verification` (`core`): 측정시스템을 특성화하거나 요구사항 적합성을 확인할 때에는 표준값과 지시값을 비교하고, 적용되는 영향량·운전조건과 분해능·반복성을 함께 고려해야 한다. 보정·개선 후 잔류 성능의 검증 범위와 측정불확도 기록 방식은 시스템의 용도와 적용 기준에 맞춰 정한다.
<!-- END CANONICAL_FACT_ANCHORS_SYNC -->
