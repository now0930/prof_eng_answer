# 정류기 전원 인덕턴스와 커뮤테이션 중첩

## Topic ID
`rectifier_source_inductance_commutation_overlap`

## Ownership
단상 반파·전파 다이오드 정류기 부하별 파형(R, R-L 소호각 $\beta$, 커패시터 필터 충전 펄스, 큰 L 연속전류), SCR 위상제어 브리지(점호각 $\alpha$), AC-AC 변환기(AC 전압제어기·사이클로컨버터), 전원측 인덕턴스에 의한 커뮤테이션 중첩(중복각 $\mu$) 및 평균 출력전압 저하·대책·동시 파형 측정을 소유한다.

## Boundary
- 4대 전력변환단 개요 및 유도전동기 구동: `power_electronics_converters_motor_drive_control`
- 전력반도체 스위치 개별 소자 특성(SOA, $Q_{rr}$, SiC/GaN): `power_semiconductor_switching_device_characteristics`
- 기존 복사 오염 내용을 전면 제거하고 본 Topic에 맞게 복구·보강했다.

## References
- 『원리로 이해하는 전력전자공학 2판』 Chapter 3 (3.1~3.7)
- Mohan, Undeland & Robbins, *Power Electronics: Converters, Applications, and Design*
- Rashid, *Power Electronics: Circuits, Devices, and Applications*
