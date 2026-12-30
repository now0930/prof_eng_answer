# 제어밸브의 데드밴드·스틱션·응답시간 및 포지셔너 동특성

## 1. Topic 개요
제어밸브는 Controller output을 실제 유량과 공정변수 변화로 변환하는 Final Control Element다.

핵심 문제는 명령이 정상이어도 밸브가 위치를 재현하지 못하는 경우다.

대표 원인은 Deadband, backlash, static friction, stiction, stick-slip, 공압 용량 부족, 부적절한 positioner gain이다.

## 2. 신호 전달 경로
`Controller output → I/P 또는 positioner → actuator pressure → stem/shaft travel → valve capacity → flow → PV`

원인 진단은 command, travel, pressure와 PV를 동시에 확인해야 한다.

## 3. Deadband
밸브 travel을 출력으로 관측할 때 deadband는 입력 방향을 반전한 뒤 출력 변화가 시작되지 않는 입력 신호 범위다.

방향 반전 시 linkage 유격 또는 마찰 때문에 두드러질 수 있다.

Dead time은 시험 step 입력을 시작한 때부터 첫 관측 가능한 응답까지의 시간이다. 그러므로 deadband는 신호 크기 범위, dead time은 시간 간격으로 구분하고 시험에서 입력·출력 변수를 명시한다.

## 4. Backlash와 Hysteresis
Backlash는 기계 연결부의 방향 반전 유격이다.

Hysteresis는 동일 입력에서도 접근 방향에 따라 출력이 달라지는 현상이다.

Deadband, backlash와 hysteresis를 동일한 개념으로 사용하지 않는다.

## 5. Static Friction과 Stiction
Static friction은 정지 상태에서 움직임을 시작하기 위해 극복해야 하는 마찰이다.

Control valve stiction 양상에서는 정지마찰을 극복할 구동력이 형성되기 전 밸브 travel이 정지할 수 있고, 저항을 넘으면 travel이 갑자기 변할 수 있다. 이 관찰만으로 모든 지연·급변의 원인을 stiction으로 단정하지 않는다.

Packing 압축, stem alignment, guide friction, deposits, actuator thrust margin과 supply pressure를 확인한다.

## 6. Stick-Slip
Stiction의 stick-slip travel 양상은 입력 변화 중 travel이 정지해 있다가 정지마찰을 넘은 뒤 급변하는 slip-jump 국면이 반복되는 비선형 응답이다. 단일 jump만으로 반복주기나 PV 변동을 단정하지 않는다.

Controller output은 부드럽게 변해도 travel은 `정지 → jump → 정지 → jump` 형태가 될 수 있다.

모든 oscillation을 stick-slip으로 단정하지 않는다.

## 7. Limit Cycle 형성 경로
1. PV가 setpoint에서 벗어난다.
2. Controller output이 변한다.
3. 밸브는 deadband 또는 stiction 때문에 움직이지 않는다.
4. Output이 더 누적된다.
5. 밸브가 갑자기 이동한다.
6. PV가 목표를 지나칠 수 있다.
7. 반대 방향 보정이 반복된다.

기계적 원인은 PID tuning만으로 제거되지 않을 수 있다.

## 8. Valve Response Time
Response time은 command 변화 후 유효 이동과 목표 접근에 필요한 시간이다.

- Dead time: 명령 후 측정 가능한 이동이 시작되기 전 지연
- Dynamic time: 이동 시작 후 목표 변화에 접근하는 시간

측정 시작점과 종료점을 시험 절차에 명시한다.

## 9. Opening과 Closing 비대칭
Spring force, actuator area, supply/exhaust capacity, fluid force와 friction 방향 때문에 opening과 closing 응답이 다를 수 있다.

시험 결과를 방향별로 기록한다.

## 10. Small-Step Test
Small-step은 실제 제어 영역에서 작은 command 변화의 재현성을 확인한다.

평가 항목은 movement 시작, dead time, 최소 travel, overshoot, repeatability와 방향 반전 deadband다.

## 11. Large-Step Test
Large-step은 stroke speed와 pneumatic capacity를 확인한다.

Supply pressure droop, chamber pressure, output saturation, opening/closing 비대칭과 overshoot를 확인한다.

Large-step이 빨라도 small-step 제어가 좋은 것은 아니다.

## 12. Direction Reversal Test
증가 step 후 감소 step으로 방향을 반전한다.

Command 변화량과 travel 시작점을 비교해 deadband, backlash와 hysteresis를 확인한다.

## 13. Step Sensitivity
Step sensitivity는 작은 command 변화가 실제 travel을 만드는 능력이다.

Sensor resolution, positioner algorithm, friction, backlash와 noise의 영향을 받는다.

Resolution과 완전히 같은 개념이 아니다.

## 14. Positioner의 역할
Positioner는 command와 실제 valve position의 오차를 이용해 actuator pressure를 조절한다.

마찰과 supply pressure 변화에 대한 위치 추종을 개선할 수 있다.

Mechanical backlash를 제거하지 않으며 부족한 actuator thrust를 대신하지 않는다.

## 15. Positioner Gain
Gain이 너무 낮으면 느린 응답과 큰 position error가 발생할 수 있다.

Gain이 너무 높으면 overshoot, hunting, air consumption과 wear가 증가할 수 있다.

최적 gain은 actuator volume, pneumatic path와 valve load에 따라 달라진다.

## 16. Pneumatic Supply와 Tubing
- Supply pressure 부족: force와 충전속도 저하
- Long tubing: 전달 지연 증가
- Small tubing: 충·배기 유량 제한
- Relay/spool capacity 부족: large actuator response 저하
- Filter blockage와 contamination: 응답과 신뢰성 저하

## 17. Volume Booster
Volume booster는 actuator의 공급·배기 공기 유량을 증가시킨다.

Position feedback을 유지해야 한다.

Bypass 또는 gain 조정이 부적절하면 hunting이 발생할 수 있다.

Booster는 deadband, backlash 또는 thrust 부족을 해결하지 않는다.

## 18. Hunting
Hunting은 목표 위치 주변에서 밸브가 반복 이동하는 현상이다.

과도한 positioner gain, booster 조정, feedback noise, linkage looseness, 공압 압축성과 상위 loop interaction을 검토한다.

## 19. Overshoot
빠른 response만 강조하면 목표 위치를 초과할 수 있다.

Dead time, stroke speed, overshoot, small-step stability와 air consumption 사이의 균형이 필요하다.

## 20. 진단 Trend
권장 trend:
1. Setpoint
2. PV
3. Controller output
4. Positioner command
5. Valve travel
6. Supply pressure
7. Actuator chamber pressure
8. Flow 또는 주요 process value

| 관찰 | 가능한 원인 |
|---|---|
| Output 변화, travel 정지 | deadband, stiction, supply 문제 |
| Travel jump | stiction, gain 과다 |
| Travel 정상, PV oscillation | process 또는 sensor 문제 |
| Large-step만 느림 | pneumatic capacity 부족 |
| Small-step만 불량 | friction, deadband, resolution |
| Pressure와 travel 동시 hunting | positioner 또는 booster tuning |

## 21. 개선 절차
1. SP, PV, output, travel을 함께 확인한다.
2. Travel 정지, jump와 방향 반전 deadband를 확인한다.
3. Supply와 chamber pressure를 확인한다.
4. Packing, linkage, alignment와 guide를 점검한다.
5. Positioner calibration, feedback와 gain을 확인한다.
6. Tubing, relay capacity와 actuator volume을 확인한다.
7. 필요한 경우 volume booster를 조건부 검토한다.
8. 동일 시험으로 전후 결과를 비교한다.

## 22. 개선 후 검증
- Deadband
- Minimum reproducible step
- Dead time
- Dynamic time
- Opening/closing stroke time
- Overshoot
- Hunting
- Air consumption
- PV variability
- Product quality
- Energy consumption

## 23. 기술사 답안 구조
1. 배경과 Final Control Element 문제
2. Command-pressure-travel-flow-PV 경로
3. Deadband, stiction와 stick-slip
4. Response time과 시험
5. Positioner와 pneumatic capacity
6. Booster 적용 조건
7. 개선 절차
8. 동일 시험과 공정 성과 검증

## 24. 핵심 Fact Anchor
1. Command-travel-flow-PV 전달 경로
2. Deadband의 방향 반전 불감 영역
3. Deadband와 dead time 구분
4. Backlash
5. Hysteresis
6. Static friction
7. Stiction의 sticking 후 jump
8. Stick-slip
9. Stiction과 limit cycle
10. Oscillation의 다원인 진단
11. Dead time과 dynamic time
12. Opening/closing 비대칭
13. Small-step 시험
14. Large-step 시험
15. Reversal 시험
16. Step sensitivity
17. Positioner feedback
18. Positioner와 backlash 한계
19. Positioner와 actuator thrust 한계
20. Positioner gain trade-off
21. Supply·tubing·spool capacity
22. Volume booster 조건
23. Hunting 다원인 진단
24. 동일 시험과 process result 검증

## 25. 치명적 오류
1. Deadband와 dead time은 같다.
2. Stiction은 단순 느린 응답이다.
3. Hysteresis와 deadband는 완전히 같다.
4. Resolution과 step sensitivity는 같다.
5. 모든 oscillation은 stiction 때문이다.
6. Positioner는 mechanical backlash를 제거한다.
7. Positioner는 부족한 actuator thrust를 대신한다.
8. Positioner gain은 높을수록 항상 좋다.
9. Volume booster는 항상 안정성을 높인다.
10. Volume booster는 deadband를 제거한다.
11. Response time은 dead time만 의미한다.
12. Response time은 stroke time만 의미한다.
13. Small-step과 large-step은 같은 시험이다.
14. PID tuning으로 mechanical stiction을 제거한다.

## 26. 조건부 주장
- Positioner는 항상 2차 시스템을 만든다.
- Positioner integral action은 항상 꺼야 한다.
- 모든 loop에 동일 gain 범위를 적용한다.
- 특정 비율의 loop 문제가 항상 valve 때문이다.
- 특정 packing이 모든 stiction을 해결한다.
- Booster가 모든 느린 response를 해결한다.

## 27. Routing Keywords
강한 조합:
- control valve deadband stiction
- 제어밸브 데드밴드 스틱션
- valve stick slip
- valve response time dead time dynamic time
- valve step response test
- step sensitivity control valve
- positioner dynamic performance
- valve hunting volume booster
- pneumatic tubing valve response

단독 사용 금지:
- valve
- control valve
- friction
- response
- time
- positioner
- gain
- hunting
- dynamic
- performance

## 28. 권장 문제
1. 제어밸브의 데드밴드와 스틱션을 설명하고 개선방안을 제시하시오.
2. Stick-slip이 공정변동을 유발하는 과정을 설명하시오.
3. 응답시간을 dead time과 dynamic time으로 구분하시오.
4. Small-step과 large-step 응답시험을 비교하시오.
5. Step sensitivity 시험의 목적을 설명하시오.
6. Positioner가 밸브 동특성에 미치는 영향을 설명하시오.
7. 공압 공급계통이 응답속도에 미치는 영향을 설명하시오.
8. Volume booster의 적용 목적과 주의사항을 설명하시오.
9. Valve hunting의 원인과 개선방안을 설명하시오.
10. Final Control Element 성능이 공정변동성에 미치는 영향을 설명하시오.

<!-- BEGIN CANONICAL_FACT_ANCHORS_SYNC (auto-generated by scripts/sync_topic_sheets.py; do not edit manually) -->
## Canonical Fact Anchors Snapshot (`rubrics/topic_packs/control_valve_deadband_stiction_response_time_positioner_dynamic_performance/fact_anchor.json`)

- **topic_id**: `control_valve_deadband_stiction_response_time_positioner_dynamic_performance`
- **title_ko**: 제어밸브의 데드밴드·스틱션·응답시간 및 포지셔너 동특성
- **question_type**: `DIAGNOSIS_ACTION` | **difficulty**: `FIELD_APPLICATION` | **anchors**: `24`

- `final_control_element_variability_path` (`core`): 제어기 출력은 positioner·actuator·valve travel·유량을 거쳐 공정변수에 전달되므로 Final Control Element의 비선형성과 지연은 공정변동성을 증가시킬 수 있다.
- `deadband_definition_direction_reversal` (`core`): Deadband는 입력이 변해도 출력 또는 밸브 위치가 반응하지 않는 입력 구간이며 방향 반전 시 linkage 유격과 마찰 때문에 두드러질 수 있다.
- `deadband_not_dead_time` (`core`): 밸브 travel을 관측 출력으로 하는 시험에서 deadband는 입력 방향을 반전한 뒤에도 관측 출력 변화가 시작되지 않는 입력 신호 범위이며, dead time은 step 입력을 시작한 때부터 첫 관측 가능한 응답이 나올 때까지의 시간이다. 따라서 deadband는 신호 크기 범위, dead time은 시간 간격이며 시험의 입력·출력 변수를 명시해 서로 구분한다.
- `backlash_mechanical_clearance` (`important`): Backlash는 linkage·gear·연결부의 기계적 유격으로 방향이 바뀔 때 반대 접촉면이 맞물릴 때까지 출력축이 움직이지 않을 수 있다.
- `hysteresis_direction_dependent_output` (`important`): Hysteresis는 동일 입력에서도 증가 방향과 감소 방향 등 접근 이력에 따라 출력이 달라지는 현상이다.
- `static_friction_starting_force` (`important`): Static friction은 정지 상태에서 stem 또는 shaft의 움직임을 시작하기 전에 극복해야 하는 마찰력이다.
- `stiction_stick_then_jump` (`core`): Control valve stiction 양상에서는 정지마찰을 극복할 구동력이 형성되기 전 밸브 travel이 정지할 수 있고, 저항을 넘으면 travel이 갑자기 변할 수 있다. 이는 밸브·positioner·actuator의 해당 구성에서 관찰되는 동작이며, 모든 지연이나 갑작스러운 움직임의 원인을 stiction으로 단정하지 않는다.
- `stick_slip_repeated_motion` (`core`): Control valve stiction의 stick-slip travel 양상에서는 입력이 변하는 동안 stem/travel이 일정 구간 정지해 있다가 정지마찰을 넘으면 slip-jump로 급변하는 국면이 나타나며, 이 정지·급변이 반복될 수 있다. 단일 jump만으로 반복주기나 공정변동을 단정하지 않는다.
- `stiction_limit_cycle_path` (`core`): Stiction이 있는 밸브는 제어 입력이 변해도 정지해 있다가 마찰 한계를 넘으면 위치가 jump할 수 있고, 특정 공정·제어기 동특성 조합에서는 폐루프 process-variable oscillation 또는 limit cycle을 유발할 수 있다. Deadband만으로 limit cycle이 항상 생긴다고 일반화할 수 없으며, PI loop에서 plant integrator가 없는 경우 순수 deadband/backlash는 limit cycle을 만들지 않는 조건도 보고되어 있다.
- `oscillation_requires_differential_diagnosis` (`important`): Emerson/Fisher Control Valve Handbook은 hunting을 외부 자극이 사라진 뒤에도 지속되는 유의한 진동으로 정의하고, 안정한계 부근의 운전을 나타낼 수 있다고 설명한다. 제어밸브에서는 control system 또는 valve positioner의 불안정으로 actuator loading pressure가 진동하는 형태로 나타날 수 있다. 이는 가능한 원인 중 하나를 제시하며 모든 현장 진동의 원인을 확정하지 않는다.
- `response_time_dead_dynamic_separation` (`core`): Valve response time은 command 변화 후 움직임 시작 전 dead time과 움직임 시작 후 목표 변화에 접근하는 dynamic time으로 구분할 수 있다.
- `opening_closing_response_asymmetry` (`important`): Emerson/Fisher Control Valve Handbook Figure 2.4는 Valve A의 같은 크기 step에서 opening과 closing 응답시간을 각각 측정하며, 2% step의 예에서는 Td가 각각 0.25 s와 0.50 s, T63이 0.34 s와 0.74 s로 다르다. 따라서 이 사례에서는 응답방향을 구분해 보고해야 한다. 수치는 해당 valve assembly와 시험조건의 예이며 보편적 비대칭 크기나 원인을 뜻하지 않는다.
- `small_step_test_control_resolution` (`core`): Small-step response 시험은 실제 제어에 가까운 작은 input step에 대한 valve stem/shaft 응답을 측정해 작은 신호에서의 deadband, resolution 및 response 특성을 평가한다. 100% full-stroke time 시험은 전체 stroke 속도를 평가하며, 일반적인 작은 제어변화에 대한 성능을 대신하지 않는다.
- `large_step_test_pneumatic_capacity` (`core`): 100% full-stroke step test는 지정된 방향의 입력 변화에 대해 valve assembly가 전체 travel을 완료하는 시간을 측정한다. 결과는 시험한 stroke direction과 step 조건으로 보고하고, 공압 공급·배기 제한이나 saturation의 원인은 travel과 actuator pressure/supply condition을 함께 조사해 진단한다. Full-stroke time만으로 그 원인이나 작은 신호 성능을 확정할 수 없다.
- `reversal_test_deadband_hysteresis` (`important`): IEC 60534-4의 dead-band test는 약 25%, 50%, 75% rated travel 위치에서 입력 방향을 반전시켜 stem/shaft 움직임을 반전시키는 데 필요한 operating-signal 변화를 측정한다. 표준은 dead band와 hysteresis를 별도 정의하므로 두 값을 같은 용어로 취급하지 않는다. 이는 정해진 시험 구성의 시험이며 모든 process-loaded 성능을 직접 보증하지 않는다.
- `step_sensitivity_not_resolution_only` (`important`): IEC 60534-9은 valve resolution을 같은 방향 입력에서 출력 움직임이 관찰되는 최소 입력 step으로 정의하고, instrument resolution은 valve resolution의 1/3 이하(권장 1/10 이하)로 구별해 제시한다. 따라서 측정기 신호 분해능과 밸브 자체의 step-movement 특성을 같은 값으로 취급하지 않는다.
- `positioner_closed_loop_position_feedback` (`core`): Positioner는 command와 실제 stem 또는 shaft position의 차이를 이용해 actuator pressure를 조절하는 위치 피드백 장치이다.
- `positioner_cannot_remove_mechanical_backlash` (`important`): Fisher 3660 positioner는 feedback lever와 range spring으로 stem 움직임을 positioner에 되돌려 pressure 출력을 조절한다. 별도로 Fisher 1052 actuator는 clamped shaft lever와 single-pivot linkage로 actuator–valve lost motion을 줄인다. 따라서 positioner feedback/tuning과 기계적 linkage lost motion은 서로 다른 문제이며, 해당 자료는 positioner 조정이 유격을 물리적으로 제거한다고 말하지 않는다. 이 설명은 문서화된 Fisher 구성에 한정된다.
- `positioner_cannot_replace_actuator_thrust` (`important`): Positioner는 actuator에 전달되는 pressure를 조절하지만 actuator 자체의 가용 thrust를 대체하지 않는다. Fisher 685SR sizing 사례는 서비스 하중·unbalance·seat load·packing friction으로 필요한 valve thrust를 산정하고, 공급압력·actuator 크기·spring 조건에서의 가용 thrust와 비교한다. 가용 thrust가 부족하면 더 큰 actuator를 선정해 sizing을 반복해야 한다. 수치는 해당 밸브·액추에이터·서비스 조건에 한정된다.
- `positioner_gain_speed_stability_tradeoff` (`core`): Fisher FIELDVUE DVC6200 SIS의 travel tuning set은 C에서 가장 느린 응답, M에서 가장 빠른 응답을 제공한다. 제조사는 밸브 조립체가 불안정하면 response를 낮추고 sluggish하면 response를 높이도록 안내하며, 사전 설정값은 초기값이므로 실제 valve·actuator 응답을 확인해 조정해야 한다. 이는 해당 제품의 튜닝 지침이며 모든 positioner의 gain–air-consumption 관계를 일반화하지 않는다.
- `pneumatic_supply_tubing_spool_capacity` (`core`): Fisher FIELDVUE DVC6200 SIS의 공압 연결·용량 요구는 relay 구성별로 다르다. 제조사는 Low Bleed Relay에 3/8 in tubing을 권장하고, High Cv relay에는 port connection size 이상 tubing을 권장하며, relay별 출력용량과 허용 공급압력도 별도로 규정한다. 이 제품별 사양만으로 모든 positioner의 배관 길이·내경과 응답시간 관계를 일반화하지 않는다.
- `volume_booster_flow_capacity_feedback_condition` (`core`): Fisher VBL은 positioner와 함께 throttling valve actuator의 stroking speed를 높이며, 큰 입력 변화에는 booster가 공급·배기 포트를 열어 고유량을 전달한다. 안정성을 위해 integral bypass를 조정해 큰 변화에는 booster가 동작하고 작은 positioner 신호는 bypass를 통해 전달되도록 한다. 제조사는 부적절한 구성의 positioner saturation 가능성도 명시한다. 이는 Fisher VBL의 제품별 동작·조정 지침이다.
- `hunting_multicausal_diagnosis` (`core`): Hunting은 외부 자극이 사라진 뒤에도 지속되는 유의한 진동으로 안정한계 부근 운전을 나타낼 수 있다. 제어밸브에서는 control system 또는 positioner의 불안정이 actuator loading pressure 진동으로 나타날 수 있으므로, 관측된 hunting만으로 특정 원인을 단정하지 않고 controller output·actuator pressure·travel·PV의 추세를 비교해 원인을 좁힌다.
- `improvement_verify_same_test_and_process_result` (`important`): IEC 60534-9은 응답시험의 valve·actuator·positioner 구성과 결과에 영향을 주는 조건을 기록하고, baseline·small-step·response-time 시험 및 측정 변수를 정한다. 개선 전후 비교에서는 해당 configuration과 시험조건을 비교 가능하게 유지해야 한다. 실제 PV variability·품질·에너지·air consumption은 공정별로 선정할 application KPI이며, 표준이 모든 현장에 공통으로 요구하는 목록은 아니다.
<!-- END CANONICAL_FACT_ANCHORS_SYNC -->
