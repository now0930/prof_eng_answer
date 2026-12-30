# 회전속도 계측의 원리, 선정 및 오차 — Encoder·Proximity·Tachometer

## 0. Topic identity

- Topic ID: `speed_rotation_measurement_encoder_proximity_tachometer_selection_error`
- Official criterion: `IC-2027-W-2-1`
- Official scope label: 속도·회전수 계측
- Question Type: `PRINCIPLE_INTERPRETATION`
- Difficulty: `FIELD_APPLICATION`
- Selection importance: `NORMAL`
- Historical frequency: 근거가 없어 사용하지 않음
- Grading mode: LLM semantic review 중심
- Deterministic fatal keyword rule: 사용하지 않음

## 1. 출제 의도

이 Topic은 encoder·proximity·tachometer의 이름을 나열하는 문제가 아니다.

핵심 흐름은 다음과 같다.

`회전 → pulse/voltage 변환 → frequency/time 측정 → RPM 계산 → direction/resolution 선정 → mounting/electrical error 관리`

## 2. 회전속도와 기본 관계

회전속도 n[rpm]과 각속도 ω[rad/s]는 다음 관계를 갖는다.

`ω = 2πn / 60`

Pulse 방식에서는 **1회전당 controller가 실제로 세는 유효 count 수 N_eff**가 중요하다.

Pulse frequency가 f[Hz]이면,

`n = 60f / N_eff`

고정 측정창 Δt 동안 m count를 세면,

`n = 60m / (N_eff·Δt)`

연속 count 사이의 period가 T_c이면,

`n = 60 / (N_eff·T_c)`

N_eff는 단순 catalog PPR과 항상 동일하다고 가정하지 않는다. PPR/CPR 정의, rising/falling edge, quadrature x1/x2/x4 decoding을 확인한다.

## 3. Incremental encoder

Incremental encoder는 shaft 회전에 따라 반복 pulse train을 만든다.

- Optical type: code disk/scale와 photodetector
- Magnetic type: magnetic pole/pattern과 magnetic sensor

Pulse count는 relative position, pulse frequency는 speed에 사용한다.

전원 제거 후 controller의 누적 count가 사라지면 incremental encoder 자체만으로 absolute multi-turn position을 복원하지 못한다.

### 3.1 A/B quadrature

A와 B는 약 90 electrical degree 위상차를 갖는다.

어느 channel이 lead/lag하는지 비교하여 rotation direction을 판별한다.

- x1: 한 기준 edge만 count
- x2: 두 edge 또는 두 channel 활용
- x4: A/B의 rising/falling edge 모두 활용

정확한 decoding 의미는 controller 문서를 확인한다.

### 3.2 Z / Index

Z 또는 index는 일반적으로 1 revolution reference pulse다.

주 용도:

- Homing
- Revolution reference
- Pulse count verification

Z 하나를 multi-turn absolute position과 동일시하지 않는다.

## 4. Absolute encoder

Absolute encoder는 각 angular position에 대응하는 unique digital word를 출력한다.

Single-turn 또는 multi-turn 정보를 제공할 수 있으며, speed는 successive position sample의 차이를 sample interval로 나누어 계산할 수 있다.

Speed feedback에는 다음을 함께 본다.

- Position resolution(bits)
- Update rate
- Communication latency
- Wrap-around handling
- Maximum shaft speed

## 5. Resolution: PPR, CPR, Effective Count

Encoder resolution은 제조사에 따라 PPR, CPR 또는 bit로 표기된다.

같은 PPR이라도 controller가 quadrature edge를 몇 배로 count하는지에 따라 유효 count/rev가 달라질 수 있다.

따라서 답안에서는 다음을 구분한다.

1. Encoder catalog resolution
2. Output cycle/pulse definition
3. Controller decode mode
4. Effective counts per revolution, N_eff

고해상도는 저속 resolution에 유리할 수 있으나 같은 RPM에서 pulse frequency를 증가시킨다.

`f = n·N_eff / 60`

따라서 encoder output frequency와 PLC/high-speed counter input frequency의 허용범위를 확인한다.

## 6. 저속·고속 측정방식

### 6.1 Fixed counting window

일정 시간창에서 pulse 수를 세는 방식이다.

장점:
- 구현이 단순
- 고속에서 많은 count를 얻기 쉬움

문제:
- 저속에서는 count 수가 작아져 1 count가 만드는 RPM step이 커짐
- update time과 resolution 사이 trade-off

### 6.2 Period / Reciprocal measurement

pulse 간 시간을 timer로 측정한다.

장점:
- 저속에서 적은 pulse로도 속도 추정 가능

문제:
- timer resolution
- edge jitter
- signal noise
- 매우 고속에서 짧은 period 측정한계

## 7. Proximity / Gear-tooth speed sensing

### 7.1 Inductive proximity

Inductive proximity sensor는 sensing face의 교번 electromagnetic field에 metal target이 접근할 때 eddy-current loss 또는 oscillator 상태가 변하는 원리를 사용한다.

Gear tooth, bolt, flag 등 반복 target을 pulse로 검출할 수 있다.

회전당 Z개의 동일한 유효 event가 있고 1 event당 1 pulse를 얻으면,

`n = 60f / Z`

Missing tooth, unequal pattern 또는 multiple-edge counting이 있으면 Z 대신 실제 effective events/rev를 사용한다.

### 7.2 Variable-reluctance magnetic pickup

Ferromagnetic tooth가 pole piece를 지나가면 magnetic reluctance와 flux가 변하고 Faraday induction에 의해 voltage pulse가 발생한다.

특징:

- Passive pickup
- 별도 excitation이 필요 없는 구조 가능
- Speed가 높을수록 signal amplitude가 커지는 경향
- Air gap 증가 시 signal이 약해질 수 있음
- 매우 낮은 speed 또는 zero speed 검출에는 제약 가능

Inductive proximity switch와 VR pickup의 동작원리를 동일시하지 않는다.

## 8. Proximity 설치오차

Proximity speed sensing은 다음에 영향을 받는다.

- Air gap
- Target material
- Target size/thickness
- Tooth geometry
- Shaft runout/eccentricity
- Mounting vibration
- Sensor switching frequency
- Cable/noise
- Target damage 또는 missing tooth

Nominal sensing distance만 보지 말고 assured operating/release distance와 실제 target 조건을 확인한다.

## 9. Tachometer / Tachogenerator

### 9.1 DC tachogenerator

Permanent-magnet DC tachogenerator는 회전에 의해 speed-proportional DC voltage를 만든다.

정상범위에서 근사적으로,

`V_t ≈ K_t·n`

여기서 K_t는 tachogenerator sensitivity다.

회전방향이 반전되면 일반적인 DC tacho는 output polarity도 반전될 수 있다.

대표 오차:

- Linearity
- Temperature coefficient
- Brush/commutator ripple
- Loading
- Bearing/coupling 상태
- Calibration drift

K_t와 허용오차 수치를 모든 제품의 공통값으로 암기하지 않는다.

### 9.2 Digital tachometer

Digital tachometer는 별도의 pulse sensor를 입력으로 사용할 수 있다.

- Encoder pulse
- Proximity pulse
- Optical target pulse

따라서 tachometer라는 명칭만으로 transducer 원리가 tachogenerator라고 단정하지 않는다.

## 10. 선정 기준

### 10.1 Speed range

- Starting/creeping speed
- Normal speed
- Maximum speed
- Overspeed
- Acceleration
- Required response time

저속에서는 pulse scarcity와 VR amplitude를, 고속에서는 frequency limit와 mechanical speed limit를 확인한다.

### 10.2 측정기능

- Speed only
- Direction
- Relative position
- Absolute position
- Homing/index
- Overspeed detection

Speed만 필요하면 one-channel pickup도 가능하지만 direction/position이 필요하면 quadrature 또는 absolute encoder가 유리할 수 있다.

### 10.3 Resolution and bandwidth

필요한 angular resolution과 speed resolution을 정하고 controller update period와 control bandwidth를 함께 본다.

해상도만 높이고 receiver frequency limit를 초과하지 않는다.

### 10.4 Mechanical installation

- Shaft diameter
- Solid/hollow shaft
- Coupling
- Radial/axial load
- Runout
- Misalignment
- Torsional vibration
- Maximum mechanical RPM
- IP/environment

### 10.5 Electrical interface

- Supply voltage
- HTL/TTL/RS-422 등 output
- Sink/source interface
- Differential/single-ended
- PLC high-speed counter
- Cable length
- Shield/ground
- Receiver threshold
- Isolation

## 11. 대표 오차와 진단

### 11.1 Count / Timer error

- Fixed-window quantization
- Timer resolution
- Clock accuracy
- Edge jitter
- Missed/double pulse

### 11.2 Encoder signal error

- Duty/symmetry
- A/B phase error
- Index alignment
- Frequency limit exceed
- Electrical noise

### 11.3 Mechanical error

- Coupling slip
- Loose mounting
- Runout/eccentricity
- Shaft vibration
- Misalignment
- Excess shaft load

### 11.4 Proximity error

- Air-gap drift
- Tooth geometry
- Target damage
- Sensor contamination
- Switching-frequency limit

### 11.5 Tachogenerator error

- Linearity
- Temperature
- Brush/commutator ripple
- Loading
- Calibration drift

## 12. 기존설비 적용 시 실무 고려

Retrofit에서는 새 sensor의 resolution만 비교하지 않는다.

- 기존 shaft/coupling modification
- Guard와 설치공간
- Sensor bracket 강성
- Air-gap adjustment
- 기존 PLC high-speed input
- Input voltage/interface
- Cable 재사용 가능성
- Shutdown 시간
- Spare
- Calibration/diagnostic equipment
- Maintenance skill
- Lifecycle cost

법규·기계적 안전·위험장소 요구사항은 비용만으로 무시할 수 없다. 그 외 개선은 risk와 shutdown, 기존 interface, lifecycle benefit을 고려해 단계적으로 적용한다.

## 13. 근거와 범위

대표 기술근거는 다음 원리와 일치한다.

- Dynapar: incremental encoder의 PPR/resolution, A/B quadrature direction, Z/index reference, maximum frequency와 RPM/PPR 관계
- Pepperl+Fuchs: inductive proximity의 target/air-gap 의존성과 speed sensing 적용
- Baumer / Johannes Hübner Giessen: permanent-magnet DC tachogenerator의 speed-proportional voltage 원리

제품별 PPR, sensing distance, maximum RPM, K_t와 정확도 수치는 일반 법칙으로 사용하지 않는다.

## 14. Grading boundary

이 Topic의 핵심 연결은 다음이다.

1. RPM·angular velocity·pulse frequency 관계를 설명한다.
2. Encoder incremental/absolute와 quadrature/index를 구분한다.
3. Proximity/gear-tooth/VR pickup의 pulse 발생원리를 설명한다.
4. Tachogenerator의 speed-proportional voltage 원리를 설명한다.
5. Low/high speed, resolution, frequency limit와 mounting/electrical error를 연결한다.

다음 기존 Topic과 ownership을 분리한다.

- `lvdt_rvdt_differential_transformer_demodulation_displacement_angle_error`
- `passive_sensor_resistive_capacitive_inductive_transduction`
- `physical_ai_robot_sensor_fusion_digital_twin_autonomous_manufacturing_safety_control`
- `calibration_error_accuracy_precision`
- `hazardous_area_explosion_protection_intrinsic_safety_equipment_selection`
- `industrial_network_realtime_determinism_time_synchronization_fault_recovery_resilience`

<!-- BEGIN CANONICAL_FACT_ANCHORS_SYNC (auto-generated by scripts/sync_topic_sheets.py; do not edit manually) -->
## Canonical Fact Anchors Snapshot (`rubrics/topic_packs/speed_rotation_measurement_encoder_proximity_tachometer_selection_error/fact_anchor.json`)

- **topic_id**: `speed_rotation_measurement_encoder_proximity_tachometer_selection_error`
- **title_ko**: 회전속도 계측의 원리, 선정 및 오차 — Encoder·Proximity·Tachometer
- **question_type**: `PRINCIPLE_INTERPRETATION` | **difficulty**: `FIELD_APPLICATION` | **anchors**: `22`

- `speed_angular_frequency_relation` (`core`): 회전속도는 회전수, 각속도 또는 pulse frequency로 표현할 수 있다. 회전속도 n[rpm]과 각속도 ω[rad/s]의 관계는 ω = 2πn/60이며, pulse 방식에서는 1회전당 유효 count 수를 확인해야 한다.
- `pulse_frequency_speed_equation` (`core`): 회전당 유효 count 수를 N_eff, 측정 pulse frequency를 f[Hz]라 하면 n[rpm] = 60f/N_eff로 계산한다. N_eff는 encoder PPR뿐 아니라 edge counting과 x1/x2/x4 decoding 정의를 반영해야 한다.
- `counting_window_speed_equation` (`core`): 고정 측정창 Δt 동안 m개의 유효 count를 세면 n = 60m/(N_eff·Δt)로 계산할 수 있다. N_eff와 Δt가 일정하면 한 count가 만드는 절대 RPM step은 60/(N_eff·Δt)로 일정하며, 저속에서는 상대 quantization error 또는 상대 분해능의 영향이 커질 수 있다.
- `period_measurement_low_speed` (`important`): 저속에서는 연속 유효 pulse 사이의 시간 T_c를 측정하여 n = 60/(N_eff·T_c)로 계산하는 reciprocal/period 방식이 fixed-window count 방식보다 유리할 수 있다. 단, timer resolution과 jitter의 영향을 검토해야 한다.
- `incremental_encoder_principle` (`core`): Incremental rotary encoder는 optical 또는 magnetic pattern의 회전에 따라 pulse train을 발생시키며 기준점에서 누적한 pulse 수 또는 주파수로 상대 위치와 속도를 계산한다. Encoder 자체는 절대위치를 직접 부호화하지 않는다. 전원 차단 중 미계측 축 이동은 저장된 count만으로 복원할 수 없으므로 count 연속성, homing 또는 별도 절대위치 확인이 필요하다.
- `quadrature_direction_principle` (`core`): Quadrature incremental encoder는 A와 B 두 channel을 약 90 electrical degree 위상차로 출력하며 어느 channel이 선행하는지로 회전방향을 판별한다. x1/x2/x4 decoding에 따라 유효 count/rev가 달라질 수 있다.
- `index_z_channel_role` (`important`): Incremental encoder의 Z 또는 index channel은 일반적으로 1회전당 기준 pulse를 제공하여 homing, revolution reference 또는 count verification에 사용할 수 있다. Z pulse만으로 다회전 absolute position을 제공하는 것은 아니다.
- `absolute_encoder_principle` (`core`): Absolute encoder는 각 angular position에 대응하는 고유 digital word를 출력한다. 속도는 연속 position sample의 변화량과 sample interval로 계산할 수 있으며 resolution, update rate, communication latency를 함께 고려한다.
- `encoder_resolution_ppr_cpr_definition` (`core`): Encoder resolution은 PPR, CPR 또는 bit 수로 표현될 수 있지만 제조사와 controller가 PPR/CPR를 정의하는 방식이 다를 수 있다. 따라서 catalog의 cycle/pulse 정의와 controller의 edge-decoding mode를 확인해 N_eff를 확정해야 한다.
- `encoder_frequency_limit_selection` (`core`): Encoder와 receiving counter/PLC의 최대 output/input frequency를 확인한다. 최고 속도 n[rpm]에서 채널당 pulse/rev P_ch이면 물리 pulse frequency f_ch=n·P_ch/60 [Hz], 유효 count/rev N_eff이면 decoded count rate=n·N_eff/60 [count/s]이다. 동일 회전속도에서 물리 PPR 증가에 따라 pulse frequency가 증가하며 decoding 배율 변경은 count rate를 바꾼다. 각 장치 사양의 단위와 조건에 맞춰 선정한다.
- `inductive_proximity_principle` (`core`): Inductive proximity sensor는 sensing face의 교번 전자기장에 금속 target이 접근할 때 발생하는 eddy-current loss 또는 oscillator 변화로 target 존재를 검출한다. Gear tooth나 flag를 반복 검출하면 passage frequency에서 회전속도를 계산할 수 있다.
- `gear_tooth_speed_equation` (`core`): 회전당 Z개의 동일한 tooth 또는 target event가 있고 각 event당 1 pulse를 얻는다면 평균 event frequency f에 대해 n = 60f/Z이다. 실제 missing-tooth, multiple-edge counting 또는 target pattern에서는 전체 회전 평균에 회전당 유효 event 수 Z_eff를 적용한다. 비등간격 event의 국부 period로 속도를 계산할 때는 실제 각도 간격을 반영한다.
- `magnetic_pickup_variable_reluctance` (`important`): Variable-reluctance magnetic pickup은 ferromagnetic tooth가 pole piece를 지나갈 때 magnetic flux가 변하여 유도전압을 발생시키는 passive speed pickup이다. 출력 amplitude는 속도, air gap, target geometry에 영향을 받아 저속 검출성이 제한될 수 있다.
- `proximity_airgap_target_error` (`core`): Inductive gear-tooth speed sensing의 reliable detection은 target material·size, tooth-to-gap geometry와 sensor별 installation distance에 좌우된다. Shaft runout 또는 vibration이 operating air gap을 변화시키면 detection margin과 signal characteristics가 달라질 수 있으므로, 제조사의 assured sensing range와 target 조건을 따른다. 구체적 영향과 한계는 sensor·설치별이며 보편적인 dropout 한계는 단정하지 않는다.
- `tachogenerator_voltage_speed_principle` (`core`): Permanent-magnet DC tachogenerator는 회전에 의해 생성되는 DC voltage가 정상 동작범위에서 회전속도에 대체로 비례하도록 설계된 analog speed transducer다. V_t ≈ K_t·n의 sensitivity로 표현할 수 있다.
- `tachogenerator_direction_loading_error` (`important`): 제조사 자료에 따르면 permanent-magnet DC tachogenerator의 출력전압은 속도에 대체로 비례하고, 특정 TDP 모델에서는 지정 회전방향을 바꾸면 polarity가 반전된다. 부하전류는 단자전압을 낮출 수 있고 magnet temperature coefficient는 drift를 만들며, brush/commutator와 기계적 부착 오차는 ripple 또는 harmonic을 더할 수 있다. 크기·보상·허용부하·장착 한계는 모델별 data sheet와 교정 절차로 확인한다.
- `digital_tachometer_instrument_boundary` (`important`): Digital tachometer는 encoder·proximity·optical pickup 등의 pulse를 계수하거나 period를 측정해 RPM을 표시하는 instrument일 수 있다. Tachometer라는 명칭만으로 sensing principle이 tachogenerator라고 단정하지 않는다.
- `selection_speed_range_low_high` (`core`): Encoder 기반 속도계측/감시에서는 적용의 최소·최대 속도범위, pulse/event frequency, resolution, measurement/control response와 적용 가능한 overspeed·acceleration limit를 sensor·signal-conditioning·receiver 전체 사양에 대조한다. 저속 resolution은 counts/rev와 평가방법에, 고속 한계는 encoder/receiver frequency 또는 기계적 rating에 좌우될 수 있다. Startup/creep 동작과 VR pickup amplitude는 기술·모델별이며 보편적 RPM 임계값은 없다.
- `selection_direction_position_resolution` (`core`): 속도만 필요한지, 회전방향·relative position·absolute position까지 필요한지에 따라 one-channel pulse, quadrature incremental 또는 absolute encoder를 구분한다. 필요한 angular resolution과 control bandwidth도 함께 선정한다.
- `mechanical_mounting_coupling_error` (`core`): 제조사 범위의 shaft encoder 및 DC tachogenerator 설치에서는 축 정렬·runout·radial/axial load를 해당 제품의 허용치 안에 관리해야 한다. EPC는 hollow-bore encoder의 shaft runout 또는 bore misalignment가 정확도와 bearing life를 저하시키고 vibration을 더할 수 있다고 명시한다. Hübner TDP 1,2는 zero-play flexible coupling, 정밀 중심맞춤과 shaft radial/axial force 회피를 요구하며 angular/parallel misalignment가 추가 harmonic을 만든다고 한다. 이 효과와 한계는 제품별이며 coupling slip이나 보편적인 torsional-vibration 오류를 주장하지 않는다.
- `electrical_interface_noise_error` (`important`): Pulse speed signal은 output type, supply level, cable length, shielding, grounding, common-mode noise와 receiver threshold의 영향을 받는다. Differential line driver나 proper termination이 필요한 경우 controller interface까지 포함해 검토한다.
- `lifecycle_maintainability_selection` (`important`): 속도 피드백용 엔코더는 요구 분해능, 출력형식, 최대 신호주파수, 장착 및 환경과 수신기 조건에 맞춰 선정한다. 고분해능 선택은 구성에 따라 비용이나 같은 회전속도에서의 펄스 처리 부담을 늘릴 수 있다. 채널의 물리 펄스율과 복호 계수율은 각각 해당 한계와 비교하고 입력 필터는 실제 펄스폭에 맞춘다.
<!-- END CANONICAL_FACT_ANCHORS_SYNC -->
