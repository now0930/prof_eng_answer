# 계측 반복성과 재현성

- **topic_id**: `measurement_repeatability_reproducibility`
- **question_type**: `COMPARE_SELECTION`
- **difficulty**: `FIELD_APPLICATION`
- **anchor_count**: `5`
- **source**: repaired 2026-12-31 (removed WirelessHART copy-paste contamination)

## 요약
측정시스템분석(MSA)의 반복성(EV)·재현성(AV) 정의와 차이, %GRR/ndc 평가 활용 및 원인별 개선 방법을 다룬다.

## 핵심 Fact Anchors
- `measurement_repeatability_reproducibility_a01`: 반복성(Repeatability, 장비 변동 EV)은 동일 장비, 동일 작업자, 동일 시료, 동일 환경·절차 조건에서 단시간 내 반복 측정할 때 나타나는 결과의 일치도(내재된 계측기 산포)이다.
- `measurement_repeatability_reproducibility_a02`: 재현성(Reproducibility, 작업자·조건 변동 AV)은 서로 다른 작업자, 교대, 장비, 장소 또는 장시간 등 측정 조건이 달라질 때 측정 평균이 일관되게 유지되는 정도를 평가한다.
- `measurement_repeatability_reproducibility_a03`: 반복성과 재현성은 모두 측정 정밀도(Precision)의 구성 요소이나, 반복성은 동일 조건 내 변동(Within-condition), 재현성은 조건 간 변동(Between-condition)을 구분하며 정확도(Accuracy/Bias: 참값과의 편차)와도 구별된다.
- `measurement_repeatability_reproducibility_a04`: 측정시스템분석(MSA)에서는 교차/내포형 Gage R&R(ANOVA 또는 평균-범위법)로 EV·AV와 총 R&R(교호작용 무효 시 √(EV²+AV²), ANOVA 유의 교호작용 시 INT 포함)을 산출하며, %GRR(총변동 대비 %SV 또는 공차 대비 %Tol: <10% 적합, 10~30% 조건부, >30% 부적합)과 구별 범주 수(ndc ≥ 5)로 품질 판정·교정 검증·시험실 간 비교에 활용한다.
- `measurement_repeatability_reproducibility_a05`: 원인별 개선 전략은 반복성(EV)이 클 경우 장비 분해능 향상·교정·정비·고정구(Fixture) 개선·환경(온도/진동) 안정화에 집중하고, 재현성(AV)이 클 경우 SOP 표준화·작업자 교육·시각적 판독 보조·자동화 계측 도입에 집중한다.

## 주요 오개념 경계
- `mrr_e001_swapped_def` (fatal, ceiling 12): 반복성을 작업자·장비 변화에 따른 변동으로, 재현성을 동일 조건 단시간 변동으로 반대로 정의한다.
- `mrr_e002_precision_equals_accuracy` (major, ceiling 14): 반복성·재현성만 좋으면 교정 편향(Bias)이 0이 되어 정확도가 자동 보장된다고 단정한다.
