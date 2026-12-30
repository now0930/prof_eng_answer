# 써모파일 비접촉 적외선 온도센서

- **topic_id**: `thermopile_noncontact_ir_temperature_sensor`
- **question_type**: `COMPARE_SELECTION`
- **difficulty**: `FIELD_APPLICATION`
- **anchor_count**: `5`
- **source**: repaired 2026-12-31 (removed WirelessHART copy-paste contamination)

## 요약
직렬 열전대 적층 구조(Thermopile), Stefan-Boltzmann 적외선 비접촉 원리, 접촉식(TC/RTD) 비교, 방사율·FOV·오염 오차 및 보정/선정을 다룬다.

## 핵심 Fact Anchors
- `thermopile_noncontact_ir_temperature_sensor_a01`: 써모파일(Thermopile)은 수십~수백 개의 미세 열전대(온접점: 적외선 흡수 박막, 냉접점: 실리콘 열싱크/패키지 기준온도)를 직렬로 연결해 제베크(Seebeck) 전압을 합산하여 단일 열전대 대비 감도(SNR)를 크게 높인 센서이다.
- `thermopile_noncontact_ir_temperature_sensor_a02`: 비접촉 적외선(IR) 온도 측정은 대상 표면이 방출하는 순 열복사 에너지(Stefan-Boltzmann 법칙, 절대온도 K 및 T_amb≈T_sen 조건에서 E_net ∝ ε·σ·(T_obj⁴ − T_sen⁴))를 광학창/렌즈로 흡수막에 집속시켜 온접점과 냉접점 간 미소 온도차(ΔT)와 출력 전압을 생성하는 원리이다.
- `thermopile_noncontact_ir_temperature_sensor_a03`: 열전대와 RTD는 대상과 직접 열평형이 필요한 접촉식 센서인 반면, 써모파일은 적외선 복사 기반 비접촉식이므로 회전체·이동 물체·고전압 활선·초고온/부식성·저열용량 대상 측정에 적합하나, 표면 온도만 측정하며 방사율 불확실성에 따른 오차가 크다.
- `thermopile_noncontact_ir_temperature_sensor_a04`: 주요 오차 요인은 대상 표면 방사율(ε) 오류 및 반사 배경복사, 시야각(FOV)·거리 대 스폿 비(D:S) 미준수(대상 외 배경 혼입), 렌즈/창 오염·수증기·분진 흡수, 주변 급온변에 따른 센서 열충격(T_sen 드리프트), 측정 파장대 불일치 등이다.
- `thermopile_noncontact_ir_temperature_sensor_a05`: 정확도 확보 및 현장 선정 시 대상 재질에 맞는 방사율 설정·파장 대역 필터(일반 8~14 µm, 유리/금속 특수 파장), 적절한 D:S비와 설치 거리, 퍼지 에어·오염 방지 윈도우, 내장 기준온도(T_sen) 보상 및 흑체(Blackbody) 교정을 병행한다.

## 주요 오개념 경계
- `tp_e001_ignore_emissivity` (major, ceiling 14): 광택 금속과 흑체가 방사율 보정 없이 동일 온도에서 동일 IR 출력을 낸다고 단정한다.
- `tp_e002_ignore_tsen` (major, ceiling 14): 써모파일 출력이 센서 기준온도(T_sen)와 무관하게 대상 온도에만 선형 비례한다고 주장한다.
