# Topic Sheet: renewable_grid_connection_power_quality_monitoring_measurement

## 1. 메타정보
- Topic ID: `renewable_grid_connection_power_quality_monitoring_measurement`
- Title: 신재생에너지(태양광·풍력) 계통연계 전력품질 문제, 발생 원인 및 감시·계측 방법
- Question Type: `DIAGNOSIS_ACTION`
- Difficulty: `FIELD_APPLICATION`
- Importance: `HIGH`
- Primary Sources:
  - IEEE Std 1547-2018 (*IEEE Standard for Interconnection and Interoperability of Distributed Energy Resources with Associated Electric Power Systems Interfaces*)
  - IEEE Std 519-2022 (*IEEE Standard for Harmonic Control in Electric Power Systems*)
  - IEEE Std 1159-2019 (*IEEE Recommended Practice for Monitoring Electric Power Quality*)
  - IEC 61000-4-30 Ed.3 (*Testing and measurement techniques — Power quality measurement methods*)
  - IEC 61000-4-7 (*Testing and measurement techniques — General guide on harmonics and interharmonics measurements and instrumentation*)
  - IEC 61000-4-15 (*Testing and measurement techniques — Flickermeter — Functional and design specifications*)
  - IEC 61400-21 (*Measurement and assessment of power quality characteristics of grid connected wind turbines*)
  - IEC 62116 (*Utility-interconnected photovoltaic inverters — Test procedure of islanding prevention measures*)

## 2. 기존 Topic 경계 및 중복 방지
- `renewable_energy_power_conversion_wind_pv_mppt_fuel_cell_ess`: 풍력 베츠 한계/PMSG/DFIG, 태양광 MPPT(P&O·IncCond·듀티비), 연료전지 6종, ESS(BMS·PCS·PMS·인터리브드/DAB)를 소유한다. 단독 `신재생에너지`, `태양광`, `풍력`, `ESS` alias를 두지 않는다.
- `inverter_motor_drive_harmonics_emi_causes_impacts_mitigation`: 산업용 유도전동기 VFD 구동 고조파·EMI 및 IEC 61800-3 기반 저감 대책을 소유한다. 단독 `고조파`, `IEEE 519`, `THD`, `TDD`, `EMI`, `인버터` alias를 두지 않는다.
- `power_electronics_waveform_rms_fourier_foundations`: 일반 전력전자 파형의 평균값·실효값·푸리에급수 기초 이론을 소유한다.
- `instrumentation_power_grounding_shielding_ups_ground_loop_emc`: 계장 전원 무결성, 보호접지(PE)·차폐·UPS·ground loop·설치 레벨 EMC 진단을 소유한다.
- `instrument_signal_transmission_line_reflection_termination`: 고주파/계장 신호 전송선로의 특성임피던스 $Z_0$ 반사·종단을 소유한다.
- `smart_mcc_intelligent_motor_control_center_diagnostics`: 스마트 MCC 지능형 전동기 제어반 보호·진단을 소유한다.
- 주의: `fact_anchor.json`의 `keywords`/`core_terms`에는 `grading_ontology/engineering_concepts.json`의 exact alias(예: `인버터`, `주파수`, `전압 강하·상승`, `전후 측정`)를 단독으로 두지 않는다.

## 3. Fact Anchors (RGPQ-01 ~ RGPQ-07)
1. `rgpq_01_voltage_variation_reverse_power_flow_and_flicker` (`must`): 태양광 일사량 급변(구름 이동)과 풍력 풍속·타워섀도·스위칭 변동으로 출력이 간헐적으로 변하고, $R/X$ 비가 큰 배전선로에 역조류가 유입되면 $\Delta V \approx (PR+QX)/V$에 따라 정상상태 전압 상승·변동, 순시 전압강하/상승(Sag/Swell) 및 플리커($P_{st}, P_{lt}$)가 발생한다.
2. `rgpq_02_frequency_variation_low_inertia_and_grid_code_limits` (`must`): 인버터 기반 신재생에너지(IBR) 비중 증가로 계통 등가 회전관성이 낮아지면 수급 불균형 시 주파수 변화율(RoCoF)과 편차가 커진다. 상용 교류 전력계통 주파수는 그리드 코드상 정격 60/50 Hz 주변의 매우 좁은 범위(예: 국내 정상 운전 60±0.2 Hz 수준)로 엄격히 유지되며 ±10% 같은 넓은 범위가 아니다.
3. `rgpq_03_inverter_harmonics_interharmonics_dc_injection_and_resonance` (`must`): 계통연계 PCS/인버터의 PWM 스위칭, 데드타임 및 비선형 제어로 저차 특성 고조파(평형 3상 기준 5·7·11·13차 등)·스위칭 대역 고조파·상호고조파와 직류분 전류 유입이 발생하며, 계통 임피던스·LCL 필터·진상 콘덴서와 결합해 병렬/직렬 공진, 변압기 직류편자·과열, 보호계전기 오동작을 유발할 수 있다.
4. `rgpq_04_voltage_unbalance_and_grid_protection_islanding_frt` (`must`): 단상 태양광의 특정 상 편중 또는 상별 출력·부하 비대칭은 3상 전압 불평형(역상분/정상분 비 $V_2/V_1$)을 유발한다. 계통 고장·정전 시 안전을 위한 단독운전(Islanding) 방지 보호, 전압강하 시 무효전력을 지원하며 연계를 유지하는 FRT/LVRT, 역률 및 유효·무효전력(Volt-VAR) 제어가 필수적이다.
5. `rgpq_05_pq_monitoring_parameters_rms_thd_tdd_flicker_unbalance_power` (`must`): PCC 전력품질 감시의 핵심 계측 항목은 ① 전압·전류 True RMS(순시 Sag/Swell/정전 감시용 반주기 $U_{\mathrm{rms}(1/2)}$ 포함), ② 계통 주파수 및 편차, ③ 고조파·상호고조파 스펙트럼과 전압 THD 및 전류 TDD(최대수요부하전류 $I_L$ 기준, 순간 기본파 기준 THD와 구분), ④ 단기·장기 플리커($P_{st}, P_{lt}$), ⑤ 3상 전압 불평형률($V_2/V_1$), ⑥ 유효전력($P$)·무효전력($Q$)·역률(PF)·직류분 유입이다.
6. `rgpq_06_pq_measurement_methods_sensors_fft_window_sync_standards` (`must`): 측정 체인은 광대역 PT(VT)/CT·로고스키 코일·홀센서 → 안티앨리어싱 필터 → PLL 또는 GPS/PTP 시간동기화 동시 고속 ADC 샘플링 → IEC 61000-4-30 Class A 집계(10/12주기 기본 윈도, 150/180주기·10분·2시간), IEC 61000-4-7(200 ms = 60 Hz 12주기 / 50 Hz 10주기 DFT/FFT 스펙트럼 분석 및 누설 억제), IEC 61000-4-15 디지털 플리커미터 규격에 따른 표준 분석으로 구성된다.
7. `rgpq_07_grid_impedance_vs_rf_reflection_and_pcc_monitoring_mitigation` (`important`): 60/50 Hz 송배전 계통연계는 고주파 전송선로 반사계수 정합($\Gamma=(Z_L-Z_0)/(Z_L+Z_0)$)이 아니라 단락용량/SCR, 선로 임피던스($R/X$ 비), PCC 전압 상승/강하 및 고조파 임피던스 공진으로 평가한다. 계측 결과는 Volt-VAR/Volt-Watt 인버터 제어, LCL·AHF 필터, STATCOM/SVC/ESS 협조 및 IEEE 519·IEEE 1547 기준 적합 검증으로 환류한다.

## 4. 오답 및 과장 판정 규칙 (RGPQ-E001 ~ RGPQ-E004)
- `rgpq_e001_grid_frequency_tolerance_overwide` (`major`, ceiling 15): 상용 60/50 Hz 전력계통의 정상 주파수 유지 범위를 ±5% 또는 ±10%(예: 60 Hz±10%)로 잘못 서술한다.
- `rgpq_e002_power_grid_rf_impedance_reflection_conflation` (`major`, ceiling 15): 60/50 Hz 신재생 계통연계 전력품질을 고주파/신호 전송선로의 특성임피던스 정합 및 반사계수 $\Gamma=(Z_L-Z_0)/(Z_L+Z_0)$ 일치 문제로 혼동한다.
- `rgpq_e003_tdd_thd_denominator_or_definition_inverted` (`major`, ceiling 15): TDD와 THD의 분모 정의를 역전하거나 경부하에서 TDD가 THD보다 왜형률을 과대평가한다고 서술한다.
- `rgpq_e004_renewable_no_grid_code_or_no_anti_islanding_needed` (`fatal`, ceiling 13): 정전·고장 시 단독운전 방지 보호나 그리드 코드/계통 동기화 없이 분산형 태양광·풍력이 계통을 계속 가압해도 안전하다고 단정한다.

<!-- BEGIN CANONICAL_FACT_ANCHORS_SYNC (auto-generated by scripts/sync_topic_sheets.py; do not edit manually) -->
## Canonical Fact Anchors Snapshot (`rubrics/topic_packs/renewable_grid_connection_power_quality_monitoring_measurement/fact_anchor.json`)

- **topic_id**: `renewable_grid_connection_power_quality_monitoring_measurement`
- **title_ko**: 신재생에너지(태양광·풍력) 계통연계 전력품질 문제, 발생 원인 및 감시·계측 방법
- **question_type**: `DIAGNOSIS_ACTION` | **difficulty**: `FIELD_APPLICATION` | **anchors**: `7`

- `rgpq_01_voltage_variation_reverse_power_flow_and_flicker` (`must`): 태양광 일사량 급변(구름 이동)과 풍력 풍속·타워섀도·스위칭 변동으로 출력이 간헐적으로 변하고, R/X 비가 큰 배전선로에 역조류가 유입되면 ΔV≈(PR+QX)/V 관계에 따라 정상상태 전압 상승·변동, 순시 전압강하/상승(Sag/Swell) 및 플리커(Pst, Plt)가 발생한다.
- `rgpq_02_frequency_variation_low_inertia_and_grid_code_limits` (`must`): 인버터 기반 신재생에너지(IBR) 비중 증가로 계통 등가 회전관성이 낮아지면 수급 불균형 시 주파수 변화율(RoCoF)과 편차가 커진다. 상용 교류 전력계통 주파수는 그리드 코드상 정격 60/50 Hz 주변의 매우 좁은 범위(예: 국내 정상 운전 60±0.2 Hz 수준)로 유지되며 ±10% 같은 넓은 범위가 아니다.
- `rgpq_03_inverter_harmonics_interharmonics_dc_injection_and_resonance` (`must`): 계통연계 PCS/인버터의 PWM 스위칭, 데드타임 및 비선형 제어로 저차 특성 고조파(평형 3상 기준 5·7·11·13차 등)·스위칭 대역 고조파·상호고조파와 직류분 전류 유입이 발생하며, 계통 임피던스·LCL 필터·진상 콘덴서와 결합해 병렬/직렬 공진, 변압기 직류편자·과열 및 보호계전기 오동작을 유발할 수 있다.
- `rgpq_04_voltage_unbalance_and_grid_protection_islanding_frt` (`must`): 단상 태양광의 특정 상 편중 또는 상별 출력·부하 비대칭은 3상 전압 불평형(역상분/정상분 비 V2/V1)을 유발한다. 계통 고장·정전 시 인명·설비 안전을 위한 단독운전(Islanding) 방지 보호, 전압강하 시 무효전력을 지원하며 연계를 유지하는 FRT/LVRT, 역률 및 유효·무효전력(Volt-VAR) 제어가 필수적이다.
- `rgpq_05_pq_monitoring_parameters_rms_thd_tdd_flicker_unbalance_power` (`must`): PCC 전력품질 감시의 핵심 계측 항목은 전압·전류 True RMS(순시 Sag/Swell/정전 감시용 반주기 Urms(1/2) 포함), 계통 주파수 및 편차, 고조파·상호고조파 스펙트럼과 전압 THD 및 전류 TDD(최대수요부하전류 IL 기준, 순간 기본파 기준 THD와 구분), 단기·장기 플리커(Pst, Plt), 3상 전압 불평형률(V2/V1), 유효전력(P)·무효전력(Q)·역률(PF)·직류분 유입이다.
- `rgpq_06_pq_measurement_methods_sensors_fft_window_sync_standards` (`must`): 전력품질 측정 체인은 광대역 PT(VT)/CT·로고스키 코일·홀센서, 안티앨리어싱 필터, PLL 또는 GPS/PTP 시간동기화 동시 고속 ADC 샘플링, 그리고 IEC 61000-4-30 Class A 집계(10/12주기 기본 윈도, 150/180주기·10분·2시간), IEC 61000-4-7(200 ms: 60 Hz 12주기/50 Hz 10주기 DFT/FFT 스펙트럼 분석 및 누설 억제), IEC 61000-4-15 디지털 플리커미터 규격 기반 분석으로 구성된다.
- `rgpq_07_grid_impedance_vs_rf_reflection_and_pcc_monitoring_mitigation` (`important`): 60/50 Hz 송배전 계통연계는 고주파 전송선로 반사계수 정합(Γ=(ZL-Z0)/(ZL+Z0))이 아니라 단락용량/SCR, 선로 임피던스(R/X 비), PCC 전압 상승/강하 및 고조파 임피던스 공진으로 평가한다. 계측 결과는 Volt-VAR/Volt-Watt 인버터 제어, LCL·AHF 필터, STATCOM/SVC/ESS 협조 및 IEEE 519·IEEE 1547 기준 적합 검증으로 환류한다.
<!-- END CANONICAL_FACT_ANCHORS_SYNC -->
