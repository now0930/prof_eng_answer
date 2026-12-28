# Topic Sheet: renewable_energy_power_conversion_wind_pv_mppt_fuel_cell_ess

## 1. 메타정보
- Topic ID: `renewable_energy_power_conversion_wind_pv_mppt_fuel_cell_ess`
- Title: 신재생에너지 전력변환 시스템(풍력·태양광 MPPT·연료전지·ESS)
- Question Type: `PRINCIPLE_INTERPRETATION`
- Difficulty: `FIELD_APPLICATION`
- Importance: `HIGH`
- Primary Sources:
  - 『원리로 이해하는 전력전자공학 2판』 제9장(9.2~9.5: 풍력, 태양광, 연료전지, ESS)
  - Mohan, Undeland & Robbins, *Power Electronics: Converters, Applications, and Design* (grid-tied inverters, renewable energy interfaces)
  - IEEE 1547 (conceptual grid synchronization & protection boundary; no edition-specific mandate)
  - IEC 62933 series (conceptual ESS BMS/PCS/PMS hierarchy terminology)

## 2. 기존 Topic 경계 및 중복 방지
- `power_electronics_converters_motor_drive_control`: 일반 변환단 및 유도전동기 구동 문항을 소유한다.
- `voltage_source_inverter_half_bridge_three_phase_pwm`: 하프 브리지/3상 인버터의 6-step·SPWM·SVPWM·SHE 변조 이론을 소유한다. 본 Topic은 **풍력·태양광 MPPT·연료전지·ESS 구성(BMS/PCS/PMS)·양방향 컨버터와 계통 연계 통합**을 소유한다.
- `nonisolated_dc_dc_converter_buck_boost_cuk_design`: 일반 Buck·Boost·Buck-Boost·Cuk 정상상태 해석 및 L·C 리플 설계를 소유한다.
- 주의: `fact_anchor.json`의 `keywords`/`core_terms`에는 `grading_ontology/engineering_concepts.json`의 exact alias를 단독으로 두지 않는다.

## 3. Fact Anchors (REP-01 ~ REP-07)
1. `rep_01_wind_power_betz_limit_tsr_and_pitch_control` (`must`): 바람의 가용 동력은 $P=\frac{1}{2}\rho A v^3$, 터빈 기계 출력은 $P_m=\frac{1}{2}C_p\rho A v^3$이며 이상적 운동량 이론의 베츠 한계는 $C_p\le 16/27\approx 59.3\%$이다. 가변속 터빈은 주속비(TSR) 최적화를 위해 회전속도를 제어하고 정격 이상에서는 피치 제어 등으로 출력을 제한한다.
2. `rep_02_wind_generator_pmsg_dfig_and_power_conversion` (`must`): PMSG(영구자석 동기발전기)는 회전자 자계용 여자 전원이 불필요하며 다극 저속 구성 시 기어박스를 생략·단축한 직접구동으로 해상·대형 설계에 유리할 수 있으나, 크기·무게·자석 비용과 비교해야 한다(항상 기어리스인 것은 아니다). DFIG 등과 구분되며 PMSG는 정류·DC-DC 단계와 계통 측 인버터를 거쳐 연계할 수 있다.
3. `rep_03_pv_characteristics_and_mppt_po_inccond` (`must`): 태양전지 I-V/P-V 특성은 일사량과 온도에 의존하며(부분 음영 시 다중 국소 최대점 발생 가능), MPPT는 $P=VI$ 최대점을 추종한다. P&O는 전압 섭동 후 전력 증감 방향으로 이동(최대점 진동·급변 일사량 추종 오차 주의)하고, IncCond는 $dP/dV=I+V(dI/dV)=0$, 즉 $I/V+dI/dV=0$($V>0$) 부호로 증감 방향을 판정하며 구현 시 $\Delta I/\Delta V$와 허용 오차를 사용한다.
4. `rep_04_mppt_converter_stage_and_duty_ratio_control` (`must`): MPPT 알고리즘이 계산한 전압 기준값($V_{ref}$) 또는 듀티비(Duty Ratio) 지령은 DC-DC 컨버터 단계(또는 단일 단계 계통연계 인버터)에서 태양전지 동작점을 미세 조정하는 실제 조작 인자로 연결되며, 듀티비와 PV 전압의 증감 방향은 토폴로지와 제어 구조에 따라 달라진다.
5. `rep_05_fuel_cell_electrochemistry_types_and_power_conditioning` (`must`): 연료전지는 연료·산화제의 전기화학 반응($2H_2+O_2\to 2H_2O$)으로 전기와 열을 단방향 생산하며 활성화·저항·물질전달 손실로 부하 증가 시 출력전압이 감소한다. 전해질에 따라 AFC·PAFC·MCFC·SOFC·PEMFC·DMFC 6종으로 구분되며, 변동 DC 전압을 승압형 등 DC-DC 변환기와 인버터(리플 저감용 인터리브드 적용 가능)로 조정·연계한다.
6. `rep_06_ess_bms_pcs_pms_hierarchy_and_roles` (`must`): 배터리 ESS는 계층적 3요소로 구성된다. BMS는 셀 전압·전류·온도 감시, SOC/SOH 추정, 셀 밸런싱 및 과충전/과방전/열 보호를 수행하고, PCS는 PMS 지령을 받아 양방향 AC↔DC 전력변환과 유효·무효전력/전압·주파수 제어를 수행하며, PMS(현장에 따라 EMS)는 BMS 허용 한계와 운전 목표를 바탕으로 충·방전 스케줄·지령을 총괄한다('PMC'는 표준 약어가 아님).
7. `rep_07_ess_bidirectional_dc_dc_and_grid_tie_inverter_integration` (`important`): ESS 양방향 DC-DC 단계에서 비절연 인터리브드 구조는 전류 리플 저감에, 절연형 DAB(듀얼 액티브 브리지)는 전기적 절연과 양방향 전력 전달에 유리하다. 풍력·태양광·ESS는 PWM 및 3상 전압원 인버터를 통해 계통과 연계되며 계통 동기화와 보호 조건을 만족해야 한다.

## 4. 오답 및 과장 판정 규칙 (REP-E001 ~ REP-E004)
- `rep_e001_exceed_betz_limit` (`fatal`, ceiling 12): 풍력 터빈이 베츠 한계(16/27, 약 59.3%)를 초과하여 바람 에너지를 추출할 수 있다고 단정한다.
- `rep_e002_pcs_pms_inverted_or_pmc` (`fatal`, ceiling 13): PCS와 PMS 역할을 뒤바꾸어 PCS가 상위 스케줄러/지령자라거나 표준 약어 PMS를 PMC로 혼동하고 제어 대상과 제어기를 역전한다.
- `rep_e003_bms_voltage_only_no_protection` (`major`, ceiling 14): BMS가 셀 전압(및 합산 전압)만 감시하면 충분하고 전류·온도·SOC/SOH 추정, 셀 밸런싱 및 과충전·과방전·열 보호는 포함되지 않는다고 축소한다.
- `rep_e004_fuel_cell_bidirectional_or_pmsg_always_gearless` (`major`, ceiling 14): 일반 연료전지를 이차전지처럼 충·방전 양방향 저장장치로 서술하거나 모든 PMSG는 예외 없이 항상 기어리스 구조이며 비용·크기 제약이 없다고 단정한다.
