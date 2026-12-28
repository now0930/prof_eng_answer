# 신재생에너지 전력변환 시스템(풍력·태양광 MPPT·연료전지·ESS)

## Topic ID
`renewable_energy_power_conversion_wind_pv_mppt_fuel_cell_ess`

## Ownership
풍력발전(베츠 한계 59.3%, TSR, 피치 제어, PMSG/DFIG), 태양광 특성 및 MPPT(P&O, IncCond, DC-DC 듀티비 제어), 연료전지 전기화학 반응·6종(AFC~SOFC)·단방향 DC-DC/인버터 연계, ESS 계층 구조(BMS·PCS·PMS) 및 양방향 DC-DC(인터리브드·DAB)·계통 연계 인버터 통합을 소유한다.

## Boundary
- 일반 변환단 개요 및 전동기 구동: `power_electronics_converters_motor_drive_control`
- 비절연형 Buck·Boost·Buck-Boost·Cuk 정상상태 설계: `nonisolated_dc_dc_converter_buck_boost_cuk_design`
- 하프 브리지/3상 전압원 인버터 변조 심화: `voltage_source_inverter_half_bridge_three_phase_pwm`

## References
- 『원리로 이해하는 전력전자공학 2판』 Chapter 9 (9.2~9.5)
- Mohan, Undeland & Robbins, *Power Electronics: Converters, Applications, and Design*
- IEEE 1547 / IEC 62933 (conceptual grid-tie and ESS hierarchy terminology)
