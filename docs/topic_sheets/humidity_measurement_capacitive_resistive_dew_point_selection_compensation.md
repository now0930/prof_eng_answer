# 습도계측의 원리, 선정 및 보상 — Capacitive·Resistive·Dew Point

## 0. Topic identity

- Topic ID: `humidity_measurement_capacitive_resistive_dew_point_selection_compensation`
- Official criterion: `IC-2027-W-2-1`
- Official scope label: 습도 계측
- Question Type: `PRINCIPLE_INTERPRETATION`
- Difficulty: `FIELD_APPLICATION`
- Selection importance: `NORMAL`
- Historical frequency: 근거가 없어 사용하지 않음
- Grading mode: LLM semantic review 중심
- Deterministic fatal keyword rule: 사용하지 않음

## 1. 출제 의도

이 Topic은 습도센서 종류를 나열하는 문제가 아니다.

핵심 흐름은 다음과 같다.

`Water vapor state → RH / Absolute humidity / Dew point → Capacitive / Resistive / Chilled mirror principle → Temperature compensation → Condensation / Hysteresis / Drift → Selection / Calibration`

## 2. 습도 물리량

### 2.1 Water-vapor partial pressure

공기 중 수증기는 partial pressure `P_w`로 표현할 수 있다.

같은 온도에서 가능한 최대 수증기분압을 saturation vapor pressure `P_ws(T)`로 본다.

### 2.2 Relative Humidity

Relative humidity는 다음과 같이 정의한다.

`RH[%] = 100 × P_w / P_ws(T)`

핵심은 `P_ws`가 **temperature function**이라는 점이다.

수증기량이 거의 일정해도:

- 공기를 가열하면 `P_ws(T)`가 증가하여 RH가 감소할 수 있다.
- 공기를 냉각하면 RH가 증가하고 saturation에 접근한다.

따라서 RH sensor의 온도는 측정오차와 직접 연결된다.

### 2.3 Absolute Humidity

Absolute humidity는 단위체적당 수증기 질량으로 정의할 수 있다.

`ρ_v = m_v / V`

이상기체 근사에서는,

`ρ_v = P_w / (R_v T)`

RH와 absolute humidity를 동일한 물리량으로 취급하지 않는다.

## 3. Dew Point와 Frost Point

Dew point `T_d`는 현재 moisture content와 pressure에서 공기를 냉각할 때 liquid water condensation이 시작되는 온도다.

Ambient temperature가 dew point에 가까워질수록 condensation risk가 커진다.

### 3.1 Frost point

0°C 이하에서는 응축상이 ice인 경우 frost point라는 표현을 사용한다.

Subzero dry gas에서는 dew point/frost point 정의와 instrument output convention을 확인한다.

### 3.2 Pressure dew point

Compressed air/gas에서는 measurement pressure를 명확히 한다.

Pressure가 바뀌면 동일한 water-vapor amount라도 condensation condition이 달라질 수 있으므로 pressure dew point와 atmospheric-equivalent dew point를 혼동하지 않는다.

## 4. Capacitive Humidity Sensor

대표적인 capacitive RH sensor는 porous electrode 사이에 hygroscopic polymer dielectric을 둔다.

수분이 polymer에 흡수되면 dielectric constant가 변하고 capacitance가 변한다.

`Water absorption → ε_r change → C change → electronics → RH`

정확한 capacitance 식과 polymer constant는 sensor geometry와 material에 따라 달라진다.

### 4.1 Temperature compensation

Capacitive RH measurement에는 temperature 영향이 두 경로로 들어온다.

1. RH 정의 자체의 `P_ws(T)`
2. Polymer/electronics의 temperature coefficient

따라서 colocated temperature sensor와 factory calibration coefficient를 이용한 compensation이 중요하다.

### 4.2 Error source

- Hysteresis
- Long-term drift
- Chemical contamination
- Dust/filter loading
- Condensation
- Sensor self-heating
- Response time

제품별 recovery와 chemical resistance를 확인한다.

## 5. Resistive Humidity Sensor

Resistive humidity sensor는 hygroscopic material의 water uptake에 따른 electrical resistance 또는 impedance 변화를 이용한다.

여자 방식은 소자 사양을 따른다. HDK HIS-08V가 포함된 HIS-08 계열은 AC 구동과 DC 인가 제한이 명시된 제품 예다. [HDK 응용자료 §3-3, §4](https://www.hdk.co.jp/pdf/tece/appe_krh1901003.pdf)

가능한 sensing material:

- Polymer
- Salt/electrolytic film
- Ceramic

`Water adsorption → ionic/electronic conduction change → R/Z change`

재료와 구조에 따라 AC excitation으로 impedance를 측정하여 polarization과 electrode degradation을 줄이는 경우가 있다.

AC frequency와 circuit 조건은 제조사 사양을 따른다.

### 5.1 대표 제한

- Nonlinearity
- Temperature dependence
- High-RH recovery
- Condensation
- Contamination
- Aging/drift

Capacitive 방식과 resistive 방식을 동일한 transduction principle로 설명하지 않는다.

## 6. Chilled-Mirror Dew-Point Hygrometer

Chilled mirror는 dew point의 정의 자체에 가까운 직접적 측정을 한다.

1. Gas sample을 mirror 위로 흘린다.
2. Mirror를 냉각한다.
3. Reflected light 변화를 감지한다.
4. Condensation onset 또는 evaporation-condensation equilibrium을 제어한다.
5. Mirror temperature를 dew/frost point로 읽는다.

### 6.1 장점

- 높은 accuracy/reference measurement에 유리
- Sensor material의 empirical RH calibration에 덜 의존

### 6.2 제한

- Mirror contamination
- Optical fouling
- Cleaning 필요
- Sampling system 영향
- Frost/dew phase 판별
- Cost와 maintenance

## 7. Psychrometric Method

Dry-bulb와 wet-bulb의 온도차를 이용한다.

Wet bulb는 물이 증발하면서 냉각되는 equilibrium temperature다.

영향요인:

- Air velocity
- Wick condition
- Water purity
- Radiation
- Pressure

**Wet-bulb temperature를 dew point와 동일시하지 않는다.**

## 8. Condensation과 Sensor Temperature

습도센서의 실제 표면온도가 중요하다.

### 8.1 Sensor가 차가운 경우

Sensor surface가 ambient보다 차가우면 local RH가 높아지고 dew point 아래에서는 condensation이 생길 수 있다.

### 8.2 Sensor가 따뜻한 경우

Self-heating 또는 warmed sensor는 local RH를 낮출 수 있다.

따라서 local sensor RH와 actual process RH를 구분한다.

### 8.3 Warmed probe

High humidity에서 condensation risk가 큰 경우 sensor head를 dew point보다 높게 유지하는 warmed probe 기술을 사용할 수 있다.

이 경우 actual RH 계산에는 별도의 ambient/process temperature가 필요하다.

## 9. Low-Humidity Measurement

Very low humidity에서는 RH 값 자체가 작고 temperature error의 상대적 영향이 커질 수 있다.

따라서 다음 방식이 더 적합할 수 있다.

- Dew point
- Frost point
- Trace moisture
- ppm moisture

선정은 required range, uncertainty, pressure와 contamination 조건으로 결정한다.

## 10. 선정 기준

### 10.1 Measurand

- RH
- Dew/frost point
- Absolute humidity
- Trace moisture

측정하고 싶은 물리량부터 구분한다.

### 10.2 Range / Accuracy

- Normal RH
- High humidity
- Very dry gas
- Required uncertainty
- Response time
- Long-term stability

### 10.3 Process condition

- Temperature
- Pressure
- Air velocity
- Condensation
- Chemical vapor
- Dust/oil
- Cleanliness
- Sampling line

### 10.4 Installation

- Duct insertion depth
- Representative location
- Thermal gradient
- Wall/pipe conduction
- Airflow
- Filter
- Cable/interface
- Enclosure

### 10.5 Hazardous area

Hazardous-area protection/certification 상세는 별도 Topic이 소유한다.

## 11. 대표 오차와 보상

### 11.1 Temperature error

- RH definition
- Sensor material temperature coefficient
- Self-heating
- Thermal gradient

대책:

- Colocated temperature measurement
- Temperature compensation
- Proper thermal placement

### 11.2 Hysteresis

Adsorption와 desorption path가 다를 수 있다.

Calibration에서 상승/하강 humidity history를 고려한다.

### 11.3 Drift

- Polymer aging
- Chemical exposure
- Contamination
- Electronics drift

대책:

- Periodic calibration
- Filter/protection
- Replaceable probe
- Field check

### 11.4 Condensation

Condensation 후 recovery time과 contaminated condensate 영향을 고려한다.

필요한 경우 warmed probe, proper location, heating 또는 dew-point margin을 사용한다.

## 12. Calibration

가능한 reference:

- Humidity generator
- Reference hygrometer
- Salt solution
- Chilled-mirror reference

Field check와 full calibration을 구분한다.

중요 조건:

- Equilibration time
- Temperature stability
- Chamber uniformity
- Traceability
- Multiple points
- As-found / As-left record

한 점 field check가 모든 hysteresis와 drift를 제거한다고 보지 않는다.

## 13. 기존설비 적용 시 실무 고려

Retrofit에서는 sensor accuracy만 비교하지 않는다.

- Existing duct/process location
- Airflow
- Condensation history
- Chemical exposure
- Existing cable
- 4-20 mA / voltage / digital interface
- DCS/PLC scaling
- Calibration access
- Shutdown
- Spare
- Replaceable filter/probe
- Lifecycle cost

법규·안전·위험장소 요구사항은 비용만으로 무시할 수 없다.

## 14. 근거와 범위

대표 기술근거는 다음 원리와 일치한다.

- Vaisala: `RH = P_w/P_ws(T)` 정의, dew point와 pressure/temperature/condensation 영향, chilled-mirror 원리, high-humidity warmed-probe 적용
- Sensirion: hygroscopic polymer dielectric의 water absorption/desorption에 따른 capacitance 변화와 integrated temperature measurement
- Honeywell/Vaisala 자료: moisture-sensitive resistive material의 resistance/impedance 변화와 capacitive polymer 방식의 구분

제품별 RH accuracy, exact sensing range, recovery time, heater temperature, calibration interval과 chemical-resistance 수치는 일반 법칙으로 사용하지 않는다.

## 15. Grading boundary

이 Topic의 핵심 연결은 다음이다.

1. RH, absolute humidity, dew/frost point를 구분한다.
2. Capacitive sensor의 dielectric-capacitance 변환을 설명한다.
3. Resistive sensor의 hygroscopic resistance/impedance 변환을 설명한다.
4. Chilled-mirror dew-point principle을 설명한다.
5. Temperature, condensation, hysteresis, drift를 선정·보상·calibration과 연결한다.

다음 기존 Topic과 ownership을 분리한다.

- `passive_sensor_resistive_capacitive_inductive_transduction`
- `rtd_temperature_sensor_principle_pt100_wiring_compensation`
- `thermistor_temperature_sensor_ntc_ptc_characteristics_measurement_linearization`
- `thermocouple_temperature_sensor_seebeck_reference_junction_compensation`
- `calibration_error_accuracy_precision`
- `hazardous_area_explosion_protection_intrinsic_safety_equipment_selection`

<!-- BEGIN CANONICAL_FACT_ANCHORS_SYNC (auto-generated by scripts/sync_topic_sheets.py; do not edit manually) -->
## Canonical Fact Anchors Snapshot (`rubrics/topic_packs/humidity_measurement_capacitive_resistive_dew_point_selection_compensation/fact_anchor.json`)

- **topic_id**: `humidity_measurement_capacitive_resistive_dew_point_selection_compensation`
- **title_ko**: 습도계측의 원리, 선정 및 보상 — Capacitive·Resistive·Dew Point
- **question_type**: `PRINCIPLE_INTERPRETATION` | **difficulty**: `FIELD_APPLICATION` | **anchors**: `22`

- `humidity_water_vapor_partial_pressure` (`core`): 기체 혼합물에서 수증기는 partial pressure P_w로 표현할 수 있으며 습도계측의 RH, dew point, mixing ratio 계산은 수증기 분압과 포화수증기압의 관계를 바탕으로 해석한다.
- `relative_humidity_definition` (`core`): Relative humidity는 같은 온도에서 실제 수증기 분압 P_w를 포화수증기압 P_ws(T)로 나눈 비이며 RH[%] = 100·P_w/P_ws(T)로 정의한다. 포화수증기압은 온도함수이므로 RH는 온도에 강하게 의존한다.
- `rh_temperature_dependence` (`core`): 수증기량이 거의 변하지 않아도 공기온도가 올라가면 P_ws(T)가 증가하여 RH가 낮아질 수 있고, 냉각하면 RH가 증가하여 100%에 접근할 수 있다. 따라서 RH sensor는 sensor temperature와 process temperature의 차이에 민감하다.
- `absolute_humidity_definition` (`important`): Absolute humidity는 단위 체적당 수증기 질량 ρ_v = m_v/V이며 이상기체 근사에서는 ρ_v = P_w/(R_v T)이다(T는 절대온도). Relative humidity(RH)는 같은 온도에서 수증기 분압과 포화수증기압의 비로 RH = P_w/P_ws(T) × 100%이다. 두 물리량은 서로 다르며 온도와 수증기 분압 또는 체적 변화에 따라 모두 달라질 수 있다. 변화 방향은 무엇을 일정하게 유지하는지에 따라 판단한다.
- `dew_point_definition` (`core`): Dew point T_d는 현재 수증기 함량과 압력조건에서 기체를 냉각할 때 liquid water condensation이 시작되는 온도다. Ambient temperature가 dew point에 가까워질수록 condensation risk가 증가한다.
- `frost_point_distinction` (`important`): 0°C 이하의 매우 건조한 조건에서는 응축상이 ice인지 liquid water인지에 따라 frost point와 dew point를 구분할 수 있다. Subzero moisture specification에서는 사용한 정의와 계산 기준을 확인해야 한다.
- `pressure_dew_point_effect` (`core`): Dew point는 pressure condition의 영향을 받으므로 compressed gas에서는 pressure dew point와 atmospheric-equivalent dew point를 혼동하지 않는다. 압력변화 시 같은 moisture content라도 condensation condition이 달라질 수 있다.
- `capacitive_polymer_principle` (`core`): Capacitive humidity sensor는 porous electrode 사이의 hygroscopic polymer dielectric이 수분을 흡수·방출하면 dielectric constant가 변하고 이에 따라 capacitance가 변하는 원리를 이용한다. 이 capacitance를 전자회로가 RH 신호로 변환한다.
- `capacitive_sensor_temperature_compensation` (`core`): Capacitive RH sensor는 polymer response, electronics와 RH 정의 자체가 temperature의 영향을 받으므로 colocated temperature sensing과 calibration coefficient를 이용한 temperature compensation이 중요하다.
- `capacitive_sensor_hysteresis_drift` (`important`): Polymer capacitive sensor는 adsorption/desorption path 차이에 따른 hysteresis, long-term drift, chemical exposure, contamination과 repeated condensation의 영향을 받을 수 있어 calibration interval과 recovery characteristic을 확인한다.
- `resistive_humidity_principle` (`core`): Resistive humidity sensor는 습기에 민감한 sensing element의 resistance 또는 impedance 변화를 측정한다. 제조사·기술 자료의 polymer 또는 conductive-salt 구조에서는 수증기 흡수에 따른 ionic conduction 변화가 저항성 응답을 만든다. 재료별 구조와 응답특성을 모든 resistive sensor에 일반화하지 않는다.
- `resistive_sensor_ac_measurement` (`important`): 저항식 습도 센서의 여자 방식은 소자 사양에 따른다. HDK는 HIS-08V가 포함된 HIS-08 계열 저항식 소자에 AC 구동을 지정하고 DC 인가를 제한한다. 구동 파형·주파수와 판독 회로는 해당 제품 지침을 확인한다.
- `resistive_sensor_limits` (`important`): TI의 resistive-humidity 설계세미나는 ESI SRHR-233C 예시(T=25°C)에서 저항식 소자의 impedance-RH 응답이 비선형이고 usable humidity range가 제한적임을 보여준다. 따라서 range와 transfer curve는 해당 sensor 모델 자료에서 확인하며, 이 예시를 모든 resistive sensor의 condensation·contamination·temperature recovery 특성으로 일반화하지 않는다.
- `chilled_mirror_principle` (`core`): Chilled-mirror hygrometer는 mirror를 냉각하면서 reflected light 변화를 관찰해 condensation onset을 검출하고 evaporation-condensation equilibrium에서 mirror temperature를 dew/frost point로 읽는 직접적 측정원리를 사용한다.
- `chilled_mirror_maintenance` (`important`): Michell Optidew 사용설명서는 운전조건과 오염물 부착 가능성에 따라 mirror 및 optics window의 주기적 세정이 필요할 수 있다고 한다. 오염 경고 시 세정과 DCC/광학 보정 절차를 수행하며, 심한 오염은 고장 상태와 standby를 유발할 수 있다. 세정 주기와 절차는 제품 및 공정 조건에 따른다.
- `psychrometric_wet_dry_bulb` (`important`): Psychrometric method는 dry-bulb와 wetted wet-bulb의 증발냉각 차이를 이용하고, airflow·wick·water purity·pressure를 고려한 psychrometric relation으로 humidity를 구한다. Wet-bulb temperature를 dew point와 동일시하지 않는다.
- `condensation_sensor_temperature_error` (`core`): Sensor surface가 주변공기보다 차가워 local RH가 높아지거나 dew point 이하로 내려가면 condensation이 발생할 수 있다. 반대로 self-heating이나 warm surface는 local RH를 낮춰 실제 process RH와 차이를 만들 수 있다.
- `high_humidity_warmed_probe` (`important`): High-RH와 condensation risk 환경에서는 warmed probe 또는 heated sensor head로 sensing surface를 dew point보다 높게 유지하고 별도 ambient temperature를 이용해 actual RH를 계산하는 방식이 사용될 수 있다.
- `low_humidity_dew_point_selection` (`core`): Very low humidity에서는 RH 값이 작고 temperature sensitivity와 RH calibration uncertainty의 영향이 커질 수 있어 dew point/frost point 또는 trace-moisture 방식이 더 적합할 수 있다. 선정은 required range와 uncertainty에 따라 결정한다.
- `selection_environment_process` (`core`): 습도계기 선정은 필요한 humidity parameter/range와 process 온도·압력, condensation/contaminant 조건, installation 및 response 요구를 특정 모델의 사양·옵션에 대조한다. 제조사 자료는 application마다 요구가 다르고 모든 조건에 맞는 단일 기기가 없다고 설명한다. 구체적인 range, recovery 및 설치 제약은 제품별이며 hazardous-area 인증은 별도 적용기준으로 확인한다.
- `calibration_traceability_field_check` (`core`): 습도센서는 salt solution, humidity generator, reference hygrometer 또는 chilled mirror 등 적합한 reference와 비교하여 calibration할 수 있으며 field check와 full calibration의 목적을 구분하고 traceability와 equilibration time을 관리한다.
- `humidity_lifecycle_maintainability_selection` (`important`): 최종 선정은 sensor replacement, filter cleaning, calibration access, spare, contamination recovery, DCS/PLC interface, shutdown, hazardous-area requirement와 lifecycle cost까지 포함해야 현장 적용성이 높다.
<!-- END CANONICAL_FACT_ANCHORS_SYNC -->
