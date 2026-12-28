# Topic Sheet: voltage_source_inverter_half_bridge_three_phase_pwm

## 1. 메타정보
- Topic ID: `voltage_source_inverter_half_bridge_three_phase_pwm`
- Title: 전압원 인버터(VSI): 단상 하프 브리지와 3상 인버터(6-Step·SPWM·SVPWM·SHE)
- Question Type: `PRINCIPLE_INTERPRETATION`
- Difficulty: `DESIGN_EVALUATION`
- Importance: `HIGH`
- Primary Sources:
  - 『원리로 이해하는 전력전자공학 2판』 제6장(6.1~6.2, 6.4: 인버터 개요, 단상 하프 브리지, 3상 전압원 인버터)
  - Mohan, Undeland & Robbins, *Power Electronics: Converters, Applications, and Design* (VSI/CSI, SPWM, overmodulation, SVPWM, SHE)
  - Rashid, *Power Electronics: Circuits, Devices, and Applications*

## 2. 기존 Topic 경계 및 중복 방지
- `power_electronics_converters_motor_drive_control`: 4대 변환단 개요 및 전동기 구동 V/f·벡터제어 문항을 소유한다. 특히 `"전압원 인버터와 전류원 인버터의 차이, PWM의 기능 및 주요 설계 고려사항을 설명하시오."` 대표 문항을 침범하지 않는다.
- `renewable_energy_power_conversion_wind_pv_mppt_fuel_cell_ess`: 계통 연계 신재생/ESS 시스템 수준 통합을 소유한다.
- 주의: `fact_anchor.json`의 `keywords`/`core_terms`에는 `grading_ontology/engineering_concepts.json`의 exact alias를 단독으로 두지 않는다.

## 3. Fact Anchors (VSI-01 ~ VSI-07)
1. `vsi_01_vsi_csi_dc_link_and_half_bridge_operation` (`must`): 전압원 인버터(VSI)는 큰 DC 링크 커패시터로 일정 전압을, 전류원 인버터(CSI)는 큰 인덕터로 일정 전류를 유지한다. 단상 하프 브리지는 균형 분할 DC 링크에서 ±$V_{dc}/2$를 출력하며, 상·하단 동시 도통(암 단락) 방지를 위해 데드타임을 두고 유도성 부하에서는 역병렬 다이오드 경로와 커패시터 중점 전압 균형을 고려한다.
2. `vsi_02_rl_load_response_and_time_constant` (`must`): RL 부하($v=Ri+L\,di/dt$)에 일정 전압 $V$ 인가 시 전류는 $i(t)=V/R+[i(0)-V/R]e^{-t/\tau}$(시정수 $\tau=L/R$)로 지수적으로 변하며 전압 반전 시에도 인덕터 전류는 불연속으로 바뀌지 않는다. 구형파 각 반주기는 직전 구간 말미 전류를 초기값으로 구간별 해석한다.
3. `vsi_03_square_wave_vs_spwm_modulation_and_overmodulation` (`must`): 하프 브리지 구형파는 기본파 피크가 $4(V_{dc}/2)/\pi$로 고정되며 THD가 높다(약 48.3%). SPWM은 진폭 변조비 $m_a$와 주파수 변조비 $m_f$로 펄스 폭을 조절해 선형 영역($0<m_a\le 1$)에서 기본파 피크가 $(V_{dc}/2)m_a$가 되고 스위칭 고조파는 반송파 주파수 주변에 집중된다. 과변조($m_a>1$)에서는 선형성이 깨지고 저차 고조파가 증가할 수 있다.
4. `vsi_04_three_phase_six_step_conduction_and_voltage_relations` (`must`): 3상 6-스텝(180° 도통)은 60°마다 스위칭 상태를 전환해 출력 크기가 DC 링크에 고정되고 기본 주파수를 조절한다. 극전압 실효값($V_{dc}/2$), 선간전압 실효값($\sqrt{2/3}\,V_{dc}$), 선간전압 기본파 실효값($\frac{\sqrt{6}}{\pi}V_{dc}$)을 구분하며, 중성점이 떠 있는 대칭 Y부하 상전압은 $V_{an}=V_{ao}-V_{no}$($V_{no}=(V_{ao}+V_{bo}+V_{co})/3$)이다.
5. `vsi_05_space_vector_pwm_svpwm_synthesis` (`must`): SVPWM은 3상 전압을 정지 $\alpha\beta$ 평면 벡터로 표현하고 기준 벡터가 속한 구역의 인접 두 유효 벡터(6개 유효 벡터 중 선택)와 영벡터(000, 111) 인가 시간을 $T_s=T_x+T_y+T_z$로 배분해 샘플링 구간 평균 전압을 합성한다.
6. `vsi_06_selective_harmonic_elimination_she_and_triplen_boundary` (`must`): SHE(선택적 고조파 소거)는 반파/1/4주기 대칭성 아래 독립 스위칭 각 $K$개로 기본파와 $K-1$개 특정 고조파 조건의 비선형 연립방정식을 풀어 각도를 설계한다. 대칭 3상 선간전압에서 3배수 고조파가 상쇄되므로 보통 5·7·11·13차부터 소거 대상으로 삼되, 극전압($V_{ao}$)의 3배수 성분까지 사라지는 것은 아니며 SHE를 SVPWM의 단순 확장으로 보지 않는다.
7. `vsi_07_vsi_current_control_methods` (`important`): 전류 피드백을 통해 전압원 인버터가 부하 전류를 지령에 추종하도록 제어하는 대표 기법으로 히스테리시스 전류제어, 삼각파 비교 전류제어, 부하 모델 기반 예측 전류제어가 있다.

## 4. 오답 및 과장 판정 규칙 (VSI-E001 ~ VSI-E004)
- `vsi_e001_vsi_csi_dclink_inverted` (`fatal`, ceiling 12): VSI가 DC 링크 인덕터로 일정 전류를, CSI가 DC 링크 커패시터로 일정 전압을 유지한다고 반대로 서술한다.
- `vsi_e002_no_deadtime_shoot_through_safe` (`fatal`, ceiling 13): 하프 브리지 상·하단 스위치를 데드타임 없이 동시 턴온해도 DC 링크 단락(암 단락)이 발생하지 않는다고 주장한다.
- `vsi_e003_overmodulation_linear_low_harmonic` (`major`, ceiling 14): SPWM 과변조($m_a>1$) 영역에서도 기본파 전압이 $m_a$에 선형 비례하며 저차 고조파가 항상 감소한다고 단정한다.
- `vsi_e004_she_is_svpwm_or_pole_triplen_zero` (`major`, ceiling 14): SHE가 SVPWM의 단순 정밀 확장이라거나 대칭 3상에서 3배수 고조파가 극전압($V_{ao}$)에서도 항상 사라진다고 단정한다.
