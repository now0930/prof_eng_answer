# PSD 위치감응검출기 원리와 응용

- **topic_id**: `psd_position_sensitive_detector_principle_applications`
- **question_type**: `PRINCIPLE_INTERPRETATION`
- **difficulty**: `FIELD_APPLICATION`
- **anchor_count**: `10`
- **source**: repaired 2026-12-31 (removed WirelessHART copy-paste contamination)

## 요약
측면 광전효과 기반 PSD(Position Sensitive Detector)의 구조, 정규화 위치 산출식, 비교, 삼각측량 응용, 신호처리 및 오차 보정을 다룬다.

## 핵심 Fact Anchors
- `psd_position_sensitive_detector_principle_applications_a01`: PSD(Position Sensitive Detector)는 균일한 저항층을 갖는 반도체 광센서로, 빛 스폿이 입사한 지점에서 발생한 광전류가 측면 광전효과(Lateral Photoeffect)에 의해 입사 위치에서 각 단자까지의 저항에 반비례하여 양단 전극으로 분배되는 원리를 이용한다.
- `psd_position_sensitive_detector_principle_applications_a02`: 1차원/2차원 PSD는 p-i-n 또는 p-n 반도체 접합 위 균일한 저항층(p층/n층)과 양단 전극으로 구성되며, 역바이어스 인가 시 접합 정전용량을 낮춰 응답 속도와 선형성을 개선할 수 있으나 암전류가 증가한다.
- `psd_position_sensitive_detector_principle_applications_a03`: 길이 L인 1차원 PSD에서 양단 전류를 I1, I2라 하면 광스폿 중심 위치는 x = (L/2)·(I2 − I1)/(I1 + I2)로 계산되며, 분모(총 광전류 합)로 정규화하므로 일정 선형 범위 내에서는 입사 광량 변동이나 표면 반사율 변화에 크게 의존하지 않는다.
- `psd_position_sensitive_detector_principle_applications_a04`: 2차원 PSD는 단일 저항층의 4변 전극을 쓰는 Tetra-lateral 구조(제작 용이·소형이나 모서리 핀쿠션 왜곡이 큼)와 상하 직교 저항층을 분리한 Duo-lateral 구조(선형성과 분해능이 우수하고 왜곡이 작으나 공정 복잡·비용 상승)로 구분된다.
- `psd_position_sensitive_detector_principle_applications_a05`: PSD는 분할 포토다이오드(QPD: 갭 불감대 존재, 빔이 소자 중앙 부근일 때만 유효)나 CCD/CMOS(픽셀 주사 지연, 다중 스폿·형상 분석 가능)와 달리 갭 없는 연속 측정과 매우 빠른 아날로그 응답을 제공하나, 단일 광점 무게중심만 검출해 다중 스폿이나 강한 배경광 분리에 취약하다.
- `psd_position_sensitive_detector_principle_applications_a06`: 산업용 레이저 변위계는 발광 소자의 빔을 대상물에 투사하고 반사광을 수광 렌즈로 PSD 위에 결상시켜 광스폿 이동량(Δx)으로부터 삼각측량(Triangulation) 관계로 대상물 거리·변위·두께·진동을 비접촉 측정한다.
- `psd_position_sensitive_detector_principle_applications_a07`: 신호처리 회로는 저잡음 트랜스임피던스 증폭기(TIA)로 미세 광전류를 전압으로 변환한 뒤 합·차 연산 및 나눗셈(아날로그 제산기 또는 고속 ADC+DSP)을 수행하고, 배경광 억제를 위해 변조 레이저 광원과 동기 검파(Lock-in / 대역통과)를 적용한다.
- `psd_position_sensitive_detector_principle_applications_a08`: 주요 오차 요인은 외란광·배경광 오프셋, 암전류 및 온도 드리프트, 시트 저항 불균일과 전극 가장자리 비선형성, 대상물 경사·스페클·다중반사에 의한 빔 형상 비대칭(Centroid 편향), 수광 렌즈 수차 등이다.
- `psd_position_sensitive_detector_principle_applications_a09`: 오차 저감을 위해 파장 선택 광학 대역통과 필터(Bandpass Filter)·차광 후드·변조 동기 검파를 병행하고, 기준 변위기(레이저 간섭계 등)를 이용한 다점 교정 후 룩업 테이블(LUT) 또는 다항식 보정으로 가장자리 비선형성을 제거한다.
- `psd_position_sensitive_detector_principle_applications_a10`: PSD는 고속 레이저 변위계, 광축·빔 정렬, 회전축 진동·런아웃, 미소 각도/처짐(Autocollimator) 계측에 널리 활용되며, 선정 시 요구 분해능·유효 수광면·응답 대역폭·광원 파장 감도·환경광·온도 범위 및 대상 표면 특성을 확인한다.

## 주요 오개념 경계
- `psd_e001_multi_spot_separation` (major, ceiling 14): PSD가 동시 입사한 여러 광스폿을 이미지 센서처럼 개별 좌표로 분리 출력한다고 단정한다.
- `psd_e002_immune_to_background_light` (major, ceiling 14): 총전류 정규화 때문에 비균일 배경광이나 암전류가 유입돼도 위치 오차가 0이라고 주장한다.
