# 신재생에너지(태양광·풍력) 계통연계 전력품질 문제, 발생 원인 및 감시·계측 방법

## Topic ID
`renewable_grid_connection_power_quality_monitoring_measurement`

## Ownership
태양광·풍력 분산형전원의 전력계통 연계 시 발생하는 전력품질 문제(전압 변동·역조류·플리커, 저관성 주파수 변동 및 그리드 코드 범위, 인버터 고조파·상호고조파·직류분 유입·공진, 3상 전압 불평형, 단독운전 방지·FRT/LVRT)와 발생 원인, PCC 전력품질 감시 핵심 계측 항목(True RMS·반주기 실효치·주파수·THD/TDD·$P_{st}/P_{lt}$·불평형률·$P/Q$/역률/직류분), 표준 측정 방법(PT/CT·로고스키/홀센서·PLL/GPS 동기 샘플링·IEC 61000-4-30/4-7/4-15), 그리고 계통 임피던스(SCR·$R/X$) 평가 및 저감·환류 대책을 소유한다.

## Boundary
- 풍력 베츠 한계·PMSG/DFIG, 태양광 MPPT(P&O·IncCond·듀티비), 연료전지 6종, ESS(BMS·PCS·PMS·인터리브드/DAB): `renewable_energy_power_conversion_wind_pv_mppt_fuel_cell_ess`
- 산업용 유도전동기 VFD 구동 고조파·EMI 및 IEC 61800-3 저감 대책: `inverter_motor_drive_harmonics_emi_causes_impacts_mitigation`
- 일반 전력전자 파형 평균값·실효값·푸리에급수 기초: `power_electronics_waveform_rms_fourier_foundations`
- 계장 전원 무결성·PE·접지·차폐·UPS·ground loop·설치 레벨 EMC 진단: `instrumentation_power_grounding_shielding_ups_ground_loop_emc`
- 고주파/신호 전송선로 특성임피던스 $Z_0$ 반사·종단: `instrument_signal_transmission_line_reflection_termination`
- 스마트 MCC 지능형 전동기 제어반 보호·진단: `smart_mcc_intelligent_motor_control_center_diagnostics`

## References
- IEEE Std 1547-2018 (*Interconnection and Interoperability of DER with EPS Interfaces*)
- IEEE Std 519-2022 (*Harmonic Control in Electric Power Systems*)
- IEEE Std 1159-2019 (*Recommended Practice for Monitoring Electric Power Quality*)
- IEC 61000-4-30 Ed.3 / IEC 61000-4-7 / IEC 61000-4-15
- IEC 61400-21 / IEC 62116
