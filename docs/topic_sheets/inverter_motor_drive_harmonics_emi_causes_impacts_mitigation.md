# Topic Sheet: inverter_motor_drive_harmonics_emi_causes_impacts_mitigation

## 1. 메타정보
- Topic ID: `inverter_motor_drive_harmonics_emi_causes_impacts_mitigation`
- Title: 유도전동기 인버터 구동의 고조파 및 전자파 간섭(EMI) 발생 원인, 설비 영향과 저감 대책
- Question Type: `DIAGNOSIS_ACTION`
- Difficulty: `FIELD_APPLICATION`
- Importance: `HIGH`
- Primary Sources:
  - IEC 61800-3 (*Adjustable speed electrical power drive systems — Part 3: EMC requirements and specific test methods*)
  - IEEE Std 519 (*IEEE Standard for Harmonic Control in Electric Power Systems*)
  - IEC 60034-17 / IEC 60034-25 (*Rotating electrical machines — Cage induction motors fed from converters*)
  - Mohan, Undeland & Robbins, *Power Electronics: Converters, Applications, and Design* (harmonics, EMI, common-mode voltage, filters)
  - 『원리로 이해하는 전력전자공학 2판』 Chapter 6·Chapter 3 (PWM 고조파, 필터, 대칭성)

## 2. 기존 Topic 경계 및 중복 방지
- `power_electronics_converters_motor_drive_control`: 4대 변환단 개요 및 `"전력변환기 및 전동기 구동설비의 고조파, 효율, 열, EMC·보호와 시운전 고려사항을 설명하시오."` 대표 문항을 소유한다. 단독 `전력변환기`, `인버터`, `고조파`, `EMC` alias를 두지 않는다.
- `instrumentation_power_grounding_shielding_ups_ground_loop_emc`: `"VFD·motor 주변 계장 신호의 EMI 원인을 진단하고 개선방안을 제시하시오."` 및 일반 계장 전원·접지·차폐·UPS·ground loop 문항을 소유한다. 단독 `EMI`, `VFD`, `ground loop`, `shield` alias를 두지 않는다.
- `voltage_source_inverter_half_bridge_three_phase_pwm`: 하프 브리지·3상 인버터의 6-step·SPWM·SVPWM·SHE 변조 이론을 소유한다.
- `process_control_dead_time_causes_impact_compensation`: 공정제어 불감시간(Dead Time)을 소유한다.
- 주의: `fact_anchor.json`의 `keywords`/`core_terms`에는 `grading_ontology/engineering_concepts.json`의 exact alias(604종)를 단독으로 두지 않는다.

## 3. Fact Anchors (IMHE-01 ~ IMHE-07)
1. `imhe_01_harmonic_generation_rectifier_and_pwm_switching` (`must`): 인버터 구동 고조파는 입력단 비선형 6-펄스 다이오드 정류기(특성 차수 $6k\pm 1$: 5·7·11·13차 전류 고조파)와 출력단 구형파/PWM 스위칭 전압(푸리에 분해에 따른 기본파·반송파 주변/저차 고조파)에서 발생한다.
2. `imhe_02_emi_generation_high_dvdt_didt_and_common_mode` (`must`): 반도체 고속 스위칭 과도 특성(높은 $dv/dt$, $di/dt$), 기생 L·C 공진 링잉, 그리고 인버터 공통모드 전압($v_{cm}=(v_{ao}+v_{bo}+v_{co})/3\neq 0$)이 전도·방사성 EMI를 발생시킨다(접점의 물리적 스파크/아크 방전이 아님).
3. `imhe_03_coupling_paths_conducted_inductive_capacitive_radiated` (`must`): EMI는 간섭원(Source)–결합경로(Path)–피해설비(Victim) 구조에서 전도(공통 전원·접지 임피던스), 유도성(자계/$di/dt$), 용량성(전계/$dv/dt$), 방사성 결합 및 평행 배선 누화(Crosstalk)를 통해 전달된다.
4. `imhe_04_motor_and_power_system_impacts` (`must`): 고조파·EMI는 변압기·케이블·전동기의 추가 동손($P_{cu}=I^2R$, 3상 케이블 $P_{cable}=3I_{\mathrm{rms}}^2R$, $R=\rho L/A$; 표피효과·근접효과에 따른 교류 저항 증가, 모터 권선·케이블 도체 발열) 및 철손(히스테리시스 $P_h \propto fB_{\max}^n$, 와전류 $P_e \propto f^2B_{\max}^2t^2$; 모터·변압기 철심 자속 변화 발열, 적층 강판으로 와전류 저감, 일반 전력 케이블에는 철손 해당 없음), 토크 리플·진동·소음, 진상 콘덴서 병렬/직렬 공진, 장거리 케이블 반사파·전압 오버슈트에 의한 권선 분포정수 특성 기반 첫 번째 턴 부근 전압 집중 및 턴 간 절연 전계 스트레스·부분방전·절연 열화(반사파 오버슈트가 곧바로 동손·철손 증가나 정상 절연 턴 간 도전성 전류를 의미하지 않음 — 동손·철손 증가는 고주파 전류·자속 성분 증가 조건에서 발생), 공통모드 축전압·베어링 방전전류(EDM) 손상을 유발한다.
5. `imhe_05_instrumentation_comm_control_malfunction_impacts` (`must`): 계장·통신 설비에서는 아날로그 센서 신호 왜곡, 필드버스·직렬 통신 CRC 오류 및 재전송 증가(네트워크 부하 상승·가동률 저하), 제어 입력 오인식·오동작 및 불요 트립/급정거가 발생할 수 있다.
6. `imhe_06_source_and_modulation_filter_mitigation` (`must`): 발생원·변조·필터 대책으로 SPWM/SVPWM/SHE 변조(저차 고조파 이동·소거, 다만 반송파 주변 고조파 잔존), 입력 AC/DC 리액터, 다중 펄스(12/18-펄스)·AFE 정류, 수동·능동 고조파 필터(LPF/AHF), EMC 라인 필터, 출력 $dv/dt$·정현파 필터를 적용하되 공간·손실·비용 트레이드오프를 검토한다.
7. `imhe_07_wiring_shielding_grounding_emc_installation_mitigation` (`must`): EMC 적합 기기(EMI 방출·EMS 내성) 선정과 더불어 차폐 모터/신호 케이블을 주파수에 맞는 접지·360° 고주파 본딩(저주파 ground loop 방지와 고주파 EMI 차폐 구분)으로 시공하고, 전력·신호 트레이 분리·금속 격벽(세퍼레이터)·90° 직각 교차 및 보호접지(PE) 유지를 준수한다.

## 4. 오답 및 과장 판정 규칙 (IMHE-E001 ~ IMHE-E005)
- `imhe_e001_mechanical_spark_as_semiconductor_emi` (`major`, ceiling 15): IGBT/MOSFET 인버터의 EMI 발생 원인을 물리적 접점 스파크·아크 방전으로 서술한다.
- `imhe_e002_one_end_shield_only_for_all_hf_emi` (`major`, ceiling 15): 모든 고주파 VFD/EMI 차폐 케이블에서 예외 없이 무조건 한쪽 끝만 접지해야 한다고 단정한다.
- `imhe_e003_wrong_distance_decay_formula` (`major`, ceiling 15): 거리 이격에 따른 감쇠를 물리적으로 성립하지 않는 식(예: $P=k/P_t^4$)으로 설명한다.
- `imhe_e004_pe_removal_or_pwm_zero_harmonics` (`fatal`, ceiling 13): EMI/루프 제거를 위해 보호접지(PE)를 임의 해제하라고 권고하거나, SPWM을 쓰면 반송파 주변 고조파까지 포함해 모든 고조파가 완전히 0으로 사라진다고 단정한다.
- `imhe_e005_reflected_wave_loss_or_cable_iron_loss_conflation` (`major`, ceiling 15): 일반 전력 케이블에서 철손이 크게 발생한다고 단정하거나, 반사파 전압 오버슈트가 곧바로 동손·철손 증가와 동일하다고 혼동하거나, 정상 절연 상태에서 턴 사이에 직접적인 도전성 전류가 흐른다고 서술한다(고조파 영향이 통신선에만 국한되고 전동기에는 무관하다고 단정하는 경우도 포함).
