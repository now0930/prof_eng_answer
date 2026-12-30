# 센서 선형화와 전달함수 근사

- **topic_id**: `sensor_linearization_transfer_function_approximation`
- **question_type**: `PRINCIPLE_INTERPRETATION`
- **difficulty**: `FIELD_APPLICATION`
- **anchor_count**: `5`
- **source**: repaired 2026-12-31 (removed WirelessHART copy-paste contamination)

## 요약
센서 정/동적 전달함수, 최소자승 선형 근사, 구간별 선형화·Lookup Table, 비선형 함수(다항식/로그/스플라인) 근사 및 선정·과적합/외삽 오차를 다룬다.

## 핵심 Fact Anchors
- `sensor_linearization_transfer_function_approximation_a01`: 센서 전달함수는 입력 물리량(압력·온도·유량 등)과 출력 전기신호 사이의 입출력 관계를 수학적으로 표현한 것으로, 정상상태 곡선을 다루는 정적 특성(감도·비선형성)과 시간·주파수 응답을 다루는 동적 특성(시정수·공진)으로 구분된다.
- `sensor_linearization_transfer_function_approximation_a02`: 선형 근사는 기준 동작점 주변의 1차 테일러 전개 또는 전역 1차식(E = A·s + B)으로 입출력을 근사하며, 잔차 제곱합을 최소화하는 최소자승법(Least Squares)으로 최적 기울기(A)와 절편(B)을 구하되 동작 범위가 넓어지면 끝단 오차가 증가한다.
- `sensor_linearization_transfer_function_approximation_a03`: 구간별 선형 근사(Piecewise Linearization)와 룩업 테이블(Lookup Table + 선형 보간)은 전체 입력 범위를 다수 구간으로 분할해 구간별 기울기·절편 또는 교정 점을 저장하며, 임베디드 MCU에서 실시간 연산 부하를 낮추면서 복잡한 비선형성을 효과적으로 보정한다.
- `sensor_linearization_transfer_function_approximation_a04`: 비선형 근사는 물리식(예: NTC 써미스터 Steinhart-Hart·β식, 열전대 ITS-90 다항식, 차압 유량 제곱근) 또는 지수·로그·다항식·스플라인(Spline: 구간 경계 연속성 확보)을 활용해 적은 파라미터로 넓은 범위의 곡률을 정밀하게 모델링한다.
- `sensor_linearization_transfer_function_approximation_a05`: 근사 기법 선정 시 요구 정확도, 교정 비용, MCU 계산량·메모리, 실시간성, 과적합(Overfitting: 잡음 추종·진동), 외삽 오차(Extrapolation: 교정 범위 밖 급격한 발산) 및 역함수 단조성/유일성 확보 여부를 종합 검토한다.

## 주요 오개념 경계
- `lin_e001_high_order_extrapolation` (major, ceiling 14): 다항식 차수를 높여 교정점 오차를 0으로 만들면 범위 밖 외삽 오차도 항상 0으로 수렴한다고 단정한다.
