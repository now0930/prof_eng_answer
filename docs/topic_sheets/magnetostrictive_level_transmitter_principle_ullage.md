# 자기변형식 레벨계(Magnetostrictive Level Measurement) — 원리·GWR 비교·Interface·기술사 답안

## 0. Topic identity

- Topic ID: `magnetostrictive_level_transmitter_principle_ullage`
- Question Type: `PRINCIPLE_INTERPRETATION`
- Difficulty: `FIELD_APPLICATION`
- Selection importance: `NORMAL`
- Reference: https://now0930.pe.kr/wordpress/magnetostrictive-level-transmitter-principle-ullage-topic-pack/, 원서 20.5.4 Magnetostrictive level measurement

## 1. 개요 및 구성

- 자기변형(Magnetostriction) 원리를 적용한 Float형 Time-of-Flight 연속 레벨 측정기(전통적인 반사 Echo 방식과 달리 Float 위치에서 기계파가 생성됨).
- 주요 구성:
  - Sensing Head: Interrogation Pulse 인가 및 상부 수신 Torsional Stress Pulse 검출·타이밍 계측
  - Waveguide: 전류 펄스가 흐르는 금속 도파봉이자 비틀림 탄성파 전파 매질
  - Magnetic Float: 영구자석을 내장하고 액면 또는 계면 위치를 추종(기계적 연결 없는 비접촉 자기 결합)
  - Dampener: Waveguide 하단으로 전파되는 기계적 파동 흡수

## 2. 측정 원리 및 신호 전달

- Interrogation Pulse(전류 펄스) → Waveguide 주위 자기장 형성 + Float 영구자석 자기장 상호작용 → Float 위치에서 Torsional Stress Pulse(비틀림 탄성파/응력 펄스) 발생 → 양방향 전파(하부는 Dampener가 흡수, 상부는 Sensing Head가 검출) → Time of Flight(Δt) 측정 → Ullage 산출.

## 3. Ullage–Level 환산 및 파동 속도·안정성

- Ullage: `d = v * Δt` (상부 Sensing Head에서 Float까지의 직접 계측 거리)
- Level: `L = H - d` (탱크 기준 높이 H 및 설치 영점·프로브 기준 길이·하부 비측정 구간·제조사 보정값 반영)
- 참고 전파 속도 v는 약 2,850 m/s(~3×10³ m/s) 수준으로 전자파(~3×10⁸ m/s)보다 크게 느려, 동일 시간 오차 Δt에서 거리 환산 오차(Δd = v * Δt) 감소 및 시간 간격 카운트·실효 공간 분해능에 유리하다(타이머 자체 클럭 성능이 좋아지는 것은 아님).
- 전파 매질이 공정 유체가 아닌 동일 금속 Waveguide이므로 공정 유체 조성 변화 영향이 작고 압력·온도 조건에서 교정 안정성이 높다.

## 4. Dual Float 계면 측정 및 GWR·초음파 비교

- Float 밀도를 두 액체 사이로 선정해 Interface Level 측정 가능.
- Light Float(상부 액면 → Total Level) + Heavy Float(액-액 계면 → Interface Level) 조합으로 동시 측정 및 디지털 통신(HART, FOUNDATION Fieldbus, Profibus 등 제품 사양에 따름) 연계 가능.
- GWR(probe 전자파 전파·반사, 유전율 εr 및 층/반사 조건 검토) 및 초음파식(기체·증기 매질 음속의 온도·압력·조성 영향)과 대비.

## 5. 한계(Mechanical Interference / Float Binding) 및 오개념 교정

- 가장 큰 한계: 작은 Float–Waveguide 간극에서 Suspended Solids, Sludge, Fouling 축적 시 Float Binding / Sticking(추종 불량·측정 오차), 외부 자기장·강자성체 간섭, 긴 프로브의 전파 지연 및 갱신 주기.
- 오개념 교정: (1) 기계적 토크 연결 아님, (2) Ullage는 상부 Head 기준 계측 구조에 따른 것(전자회로 격리 목적이 주된 이유 아님), (3) 느린 속도는 타이머 분해능 향상이 아니라 거리 오차(Δd = v * Δt) 감소·시간 간격 확대 효과.