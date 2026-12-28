# Topic Sheet: nonisolated_dc_dc_converter_buck_boost_cuk_design

## 1. 메타정보
- Topic ID: `nonisolated_dc_dc_converter_buck_boost_cuk_design`
- Title: 비절연형 DC-DC 컨버터(Buck·Boost·Buck-Boost·Cuk) 동작 원리와 설계
- Question Type: `PRINCIPLE_INTERPRETATION`
- Difficulty: `DESIGN_EVALUATION`
- Importance: `HIGH`
- Primary Sources:
  - 『원리로 이해하는 전력전자공학 2판』 제4장 4.1~4.5(비절연형 DC-DC 컨버터 및 강압형 설계)
  - Erickson & Maksimovic, *Fundamentals of Power Electronics* (volt-second balance, charge balance, CCM/DCM conversion ratios, reactive element sizing)
  - Mohan, Undeland & Robbins, *Power Electronics: Converters, Applications, and Design*

## 2. 기존 Topic 경계 및 중복 방지
- `power_electronics_converters_motor_drive_control`: 4대 변환단 개요 및 전동기 구동 문항을 소유한다. 본 Topic은 **비절연형 DC-DC 토폴로지(Buck·Boost·Buck-Boost·Cuk), Volt-Second / Current-Second 평형, CCM/DCM 이득식, 인덕터·커패시터 리플 및 부품 정격 설계**를 소유한다.
- `renewable_energy_power_conversion_wind_pv_mppt_fuel_cell_ess`: 태양광 MPPT 및 ESS 양방향 DAB/인터리브드 시스템 연계를 소유한다.
- 주의: `fact_anchor.json`의 `keywords`/`core_terms`에는 `grading_ontology/engineering_concepts.json`의 exact alias를 단독으로 두지 않는다.

## 3. Fact Anchors (DCDC-01 ~ DCDC-07)
1. `dcdc_01_topology_classification_and_steady_state_assumptions` (`must`): 비절연형 DC-DC 컨버터는 변압기 절연 없이 스위치·인덕터·다이오드·커패시터로 강압(Buck, $V_o<V_i$), 승압(Boost, $V_o>V_i$), 승강압(Buck-Boost·Cuk)을 수행한다. 기본 이득식은 이상적 소자, 주기적 정상상태, 연속 도통모드(CCM) 가정 아래 유도하며 불연속 도통모드(DCM)에서는 휴지 구간을 별도 반영해야 한다.
2. `dcdc_02_inductor_capacitor_volt_second_and_current_second_balance` (`must`): $v_L=L\,di_L/dt$와 $i_C=C\,dv_C/dt$에서 정상상태 한 주기 동안 인덕터 평균전압은 0(Volt-Second 평형: $\int_0^T v_L(t)\,dt=0$), 커패시터 평균전류는 0(Current-Second / Ampere-Second 평형)이 성립하며 이를 이용해 전압이득을 일관되게 유도한다.
3. `dcdc_03_buck_converter_ccm_and_dcm_voltage_gain` (`must`): 강압형(Buck)은 ON 시 $v_L=V_i-V_o$, OFF 시 $v_L=-V_o$이므로 이상적 CCM 전압이득은 $V_o/V_i=D$($0<D<1$)이다. DCM(전류 도통 비율 $D_a$, $0<D<D_a<1$)에서는 $V_o/V_i=D/D_a$로 같은 $D$에서 CCM보다 크게 나타난다.
4. `dcdc_04_boost_converter_ccm_and_dcm_voltage_gain` (`must`): 승압형(Boost)은 ON 시 $v_L=V_i$, OFF 시 $v_L=V_i-V_o$이므로 이상적 CCM 전압이득은 $V_o/V_i=1/(1-D)$($0<D<1$)이다. DCM($0<D<D_a<1$)에서는 $V_o/V_i=D_a/(D_a-D)$이며 실제 회로에서는 소자 손실·정격·안정성 때문에 $D\to 1$에서도 무한 승압이 불가능하다.
5. `dcdc_05_buck_boost_and_cuk_converter_polarity_and_gain` (`must`): 기본 Buck-Boost와 Cuk 컨버터는 출력 극성이 반전되며 이상적 CCM 전압이득은 $V_o/V_i=-D/(1-D)$이다($D<0.5$ 강압, $D>0.5$ 승압). Cuk 컨버터는 입력·출력 측에 각각 인덕터를 두고 중간 커패시터($C_1$, 평균전류 0)로 에너지를 전달한다.
6. `dcdc_06_buck_inductor_ripple_ratio_and_ccm_bcm_design` (`must`): 강압형 설계에서 전류 리플률 $r=\Delta I_L/I_L$($I_L=I_o$, CCM: $r<2$, BCM: $r=2$)로부터 $I_{max}=I_o(1+r/2)$, $I_{min}=I_o(1-r/2)$, $L=(V_i-V_o)D/(rI_Lf_{sw})$를 산정하며, CCM 유지를 위해 해당 운전점에서 $L>L_{BCM}=R(1-D)/(2f_{sw})$임을 검증한다.
7. `dcdc_07_output_capacitor_ripple_and_component_ratings` (`important`): 강압형 이상적 CCM 출력 커패시터 리플은 $\Delta v_C=\Delta I_L/(8Cf_{sw})$로 $C\ge\Delta I_L/(8\Delta v_{C,\text{허용}}f_{sw})$를 산정하며, 실제 선정 시 커패시터 ESR 추가 리플·리플전류·정격전압·수명, 인덕터 포화($I_{max}$) 및 발열($I_{L,rms}=I_o\sqrt{1+r^2/12}$), 스위치·다이오드 차단전압·피크/실효 전류를 모두 검토한다.

## 4. 오답 및 과장 판정 규칙 (DCDC-E001 ~ DCDC-E004)
- `dcdc_e001_buck_boost_gain_inverted` (`fatal`, ceiling 12): Buck의 CCM 이득을 $1/(1-D)$로, Boost의 CCM 이득을 $D$로 서로 뒤바꾸어 서술한다.
- `dcdc_e002_ccm_formula_unchanged_in_dcm` (`fatal`, ceiling 13): DCM(불연속 도통모드)에서도 CCM 전압이득 식이 변화 없이 그대로 정확히 성립한다고 주장한다.
- `dcdc_e003_buck_boost_noninverting_or_stepup_below_half` (`major`, ceiling 14): 기본 Buck-Boost 출력이 항상 비반전(동극성)이라거나 $D<0.5$에서 승압, $D>0.5$에서 강압된다고 반대로 서술한다.
- `dcdc_e004_infinite_boost_or_ignore_esr_saturation` (`major`, ceiling 14): 실제 Boost 컨버터에서 $D\to 1$이면 손실 없이 무한대 출력전압을 얻을 수 있다거나, 실제 설계에서 인덕터 포화·커패시터 ESR 리플을 고려할 필요가 없다고 주장한다.
