# 유도전동기 인버터 구동의 고조파 및 전자파 간섭(EMI) 발생 원인, 설비 영향과 저감 대책

## Topic ID
`inverter_motor_drive_harmonics_emi_causes_impacts_mitigation`

## Ownership
산업용 유도전동기 인버터(VFD) 구동 시 발생하는 고조파(입력단 비선형 6-펄스 정류 $6k\pm 1$ vs 영상분 $3n$ 구분 + 출력단 구형파/PWM 스위칭) 및 전자파 간섭(높은 $dv/dt$, $di/dt$, 기생 공진, 공통모드 전압), 결합경로(전도·유도·용량·방사·누화), 전동기·전력계통·계장·통신 설비 영향(동손·철손 및 모터/케이블 구분, 정상분 토크 리플·영상분 $3n$ 중성선 과전류/변압기 과열, 반사파 서지 권선 절연 열화·부분방전과 손실 인과 구분, 베어링 전식/EDM), 발생원·변조·입력/출력/EMI 전용 필터(CM/DM 초크, $dv/dt$·사인파 필터)·배선/360° 차폐 본딩/접지 저감 대책 및 국제 규격(`IEEE 519`, `IEC 61800-3`, `IEC 60034-17/25`) 정량 기준을 소유한다.

## Boundary
- 4대 변환단 개요 및 전동기 구동(V/f·벡터제어): `power_electronics_converters_motor_drive_control`
- 일반 계장 전원·접지·차폐·UPS·ground loop·VFD 주변 계장 진단: `instrumentation_power_grounding_shielding_ups_ground_loop_emc`
- 하프 브리지/3상 전압원 인버터 변조 이론(6-step·SPWM·SVPWM·SHE): `voltage_source_inverter_half_bridge_three_phase_pwm`

## References
- IEC 61800-3 (*Adjustable speed electrical power drive systems — EMC requirements*)
- IEEE Std 519 (*Harmonic control in electric power systems*)
- IEC 60034-17 / IEC 60034-25 (*Converter-fed induction motors*)
- Mohan, Undeland & Robbins, *Power Electronics: Converters, Applications, and Design*
- 『원리로 이해하는 전력전자공학 2판』 Chapter 3·Chapter 6
- [전력계통 고조파가 유도전동기에 미치는 영향과 IEEE 519-2022의 THD·TDD 관리 기준](https://now0930.pe.kr/wordpress/harmonics-induction-motor-ieee519-thd-tdd-20270101/) (제공 학습 자료; 고조파 대칭분 및 THD/TDD/PCC 설명 보강, 개별 표준 수치는 원 표준 재확인 필요)
