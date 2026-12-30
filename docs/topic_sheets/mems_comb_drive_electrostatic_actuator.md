# MEMS 빗살 구동 정전 구동기

- **topic_id**: `mems_comb_drive_electrostatic_actuator`
- **question_type**: `PRINCIPLE_INTERPRETATION`
- **difficulty**: `FIELD_APPLICATION`
- **anchor_count**: `5`
- **source**: repaired 2026-12-31 (removed WirelessHART copy-paste contamination)

## 요약
정전기력 구동 원리, 힘의 평형·Pull-in 한계, 빗살(Comb-drive) 구조·횡방향 일정 힘 특성, 장점 및 Stiction·설계 고려사항을 다룬다.

## 핵심 Fact Anchors
- `mems_comb_drive_electrostatic_actuator_a01`: MEMS 정전 구동기(Electrostatic Actuator)는 서로 마주보는 미세 전극 사이에 전압(V)을 인가할 때 저장 정전에너지 변화율(F = (1/2)·V²·(∂C/∂x))로 발생하는 정전기력을 이용해 미세 구조물을 변위시키는 구동기이다.
- `mems_comb_drive_electrostatic_actuator_a02`: 구동 변위는 정전기력(F_e)과 미세 현가 빔(Flexure)의 기계적 복원력(F_k = k·x)이 평형을 이루는 점에서 결정된다. 평행판 간극 구동형은 간극 감소에 따라 정전기력이 비선형 급증해 초기 간극의 약 1/3 지점에서 구조물이 급격히 붙어버리는 Pull-in 불안정 현상이 발생한다.
- `mems_comb_drive_electrostatic_actuator_a03`: 빗살 구동(Comb-drive) 구조는 고정 전극과 가동 전극의 미세 핑거가 교차 맞물려(Interdigitated) 이동 방향(x)에 대해 정전용량이 변위에 선형이므로 변화율(가동 핑거 수 N·양면 간극 기준 ∂C/∂x = 2N·ε·h/g)이 일정하며, 변위에 무관한 일정 정전기력(F = N·ε·(h/g)·V², 전압 제곱 비례)과 긴 스트로크를 얻을 수 있다.
- `mems_comb_drive_electrostatic_actuator_a04`: 정전 구동 방식은 CMOS/실리콘 미세공정 집적화가 용이하고, 정적 유지 시 전류가 거의 흐르지 않아 초저전력이며, 미세 질량 덕분에 빠른 응답속도(고주파 공진 구동 가능)와 정밀 위치 제어에 유리하다.
- `mems_comb_drive_electrostatic_actuator_a05`: 설계 한계 및 신뢰성 고려사항은 횡방향 Pull-in, 표면 부착(Stiction: 습도·반데르발스·모세관력), 비교적 높은 구동 전압(수십 V), 미세 전극 간격(g)·에칭 공차, 공기 감쇠/공진 특성, 오염·입자·허메틱 패키징 요구이다.

## 주요 오개념 경계
- `mems_e001_polarity_repulsion` (major, ceiling 14): 일반 정전 구동기는 인가 전압 극성만 반전하면 인력이 척력으로 바뀐다고 단정한다.
- `mems_e002_no_pull_in` (major, ceiling 14): 평행판 정전 구동기가 Pull-in 없이 초기 간극의 100% 끝까지 안정 제어된다고 주장한다.
