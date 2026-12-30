# 센서 정적 및 동적 성능 특성

- **topic_id**: `sensor_static_dynamic_performance_characteristics`
- **question_type**: `COMPARE_SELECTION`
- **difficulty**: `FIELD_APPLICATION`
- **anchor_count**: `5`
- **source**: repaired 2026-12-31 (removed WirelessHART copy-paste contamination)

## 요약
센서 정특성(감도·직선성·분해능·정확성), 감도 vs 분해능, 선택도/안정도/복귀도, 동특성(시정수·지연·대역폭) 및 종합 선정 기준을 다룬다.

## 핵심 Fact Anchors
- `sensor_static_dynamic_performance_characteristics_a01`: 센서 정특성(Static Characteristics)은 입력이 시간에 대해 일정하거나 매우 느리게 변할 때의 정상상태 입출력 성능 지표로, 측정 범위(Range/Span), 감도(Sensitivity), 정확도(Accuracy), 정밀도(Precision), 분해능(Resolution), 직선성(Linearity), 히스테리시스, 데드존을 포함한다.
- `sensor_static_dynamic_performance_characteristics_a02`: 감도(Sensitivity = ΔOutput/ΔInput)는 단위 입력 변화에 대한 출력 변화 기울기(비율)이고, 분해능(Resolution)은 센서가 안정적으로 구분할 수 있는 최소 입력 변화량(디지털 계기는 LSB·잡음 한계 의존)으로 서로 다른 물리 지표이다.
- `sensor_static_dynamic_performance_characteristics_a03`: 선택도(Selectivity)는 간섭량(온도·습도·타 가스 등) 대비 목적 측정량에만 반응하는 능력, 안정도(Stability)는 시간 경과·환경 변화에 따른 영점/스팬 드리프트 억제 능력, 복귀도(Recovery/영점 복귀성, 반복성 Repeatability와 구별)는 과도·반복 입력 해제 후 원래 기준 출력으로 되돌아오는 일관성을 의미한다.
- `sensor_static_dynamic_performance_characteristics_a04`: 동특성(Dynamic Characteristics)은 시간에 따라 변하는 입력에 대한 추종 성능으로, 1차계 시정수(τ: 계단 응답 63.2% 도달시간), 응답시간(t_90 등), 불감시간(Dead Time), 2차계 고유진동수·감쇠비 및 주파수 대역폭(−3 dB)이 고속 공정과 폐루프 제어 안정성을 좌우한다.
- `sensor_static_dynamic_performance_characteristics_a05`: 센서 선정 시 측정 대상·범위(여유 마진), 요구 정특성(정확도·분해능·직선성)과 동특성(시정수·대역폭), 환경 조건(온도·압력·습도·진동·부식·방폭), 출력·통신 인터페이스(4–20 mA, HART, 디지털 버스), 신뢰성·교정 주기 및 LCC 비용을 종합 비교한다.

## 주요 오개념 경계
- `ssdc_e001_res_equals_accuracy` (major, ceiling 14): 분해능이 높으면 편향이나 비선형성이 있어도 정확도가 항상 높다고 단정한다.
- `ssdc_e002_static_only_fast_control` (major, ceiling 14): 정특성 정확도만 높으면 시정수·불감시간이 길어도 고속 제어에서 왜곡이 없다고 주장한다.
