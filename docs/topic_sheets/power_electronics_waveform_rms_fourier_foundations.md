# Topic Sheet: power_electronics_waveform_rms_fourier_foundations

## 1. 메타정보
- Topic ID: `power_electronics_waveform_rms_fourier_foundations`
- Title: 전력전자 기초: 전력변환 분류와 평균값·실효값·푸리에급수 파형 해석
- Question Type: `PRINCIPLE_INTERPRETATION`
- Difficulty: `THEORY_CORE`
- Importance: `NORMAL`
- Primary Sources:
  - 『원리로 이해하는 전력전자공학 2판』 제1장(전력전자공학의 기초)
  - Mohan, Undeland & Robbins, *Power Electronics: Converters, Applications, and Design* (average, RMS, Fourier harmonic analysis)
  - IEEE Std 519 (conceptual harmonic spectrum decomposition context; no edition-specific numeric limit mandate)

## 2. 기존 Topic 경계 및 중복 방지
- `power_electronics_converters_motor_drive_control`: 4대 변환단 비교·선정 및 전동기 구동 문항을 소유한다. 본 Topic은 **기초 파형 해석(평균값, RMS 열효과, 푸리에급수 분해, 고조파 대칭성과 필터 기초)** 문항군만 소유하며 단독 `정류기`, `인버터`, `전력변환기` alias를 두지 않는다.
- 주의: `fact_anchor.json`의 `keywords`/`core_terms`에는 `grading_ontology/engineering_concepts.json`의 exact alias를 단독으로 두지 않는다.

## 3. Fact Anchors (PEWF-01 ~ PEWF-05)
1. `pewf_01_power_electronics_conversion_definition_and_four_categories` (`must`): 전력전자공학은 전력반도체 스위칭으로 전기에너지를 부하가 원하는 형태로 변환·제어하는 융합 기술(전기기기·전력·전자·제어)이며, 4대 변환 방식은 AC→DC(정류), DC→DC(초퍼·DC-DC), DC→AC(인버터), AC→AC(사이클로컨버터·매트릭스 컨버터 등)다.
2. `pewf_02_average_value_vs_rms_definition_and_physical_meaning` (`must`): 평균값($X_{avg}=\frac{1}{T}\int_0^T x(t)\,dt$)은 직류 성분과 순방향 전달량을, 실효값($X_{rms}=\sqrt{\frac{1}{T}\int_0^T x^2(t)\,dt}$)은 저항에서 동일한 평균 열효과를 만드는 등가 직류값을 의미하며 대칭 교류는 평균이 0이어도 RMS는 0이 아니다.
3. `pewf_03_rms_thermal_power_and_current_rating_significance` (`must`): 저항 발열 평균전력은 $P=I_{rms}^2 R$, 열량은 $Q=\int i^2(t)R\,dt$이므로 도체·소자의 발열과 전류 용량 평가에는 평균전류만으로 부족하고 실효전류가 필수이며, 평균값은 직류 출력·전하량 평가에 상호 보완적으로 사용한다.
4. `pewf_04_nonsinusoidal_fourier_series_dc_fundamental_harmonics` (`must`): 스위칭에 따른 주기적 비정현파는 푸리에급수($f(t)=a_0/2+\sum [a_n\cos(n\omega_0 t)+b_n\sin(n\omega_0 t)]$)로 직류 성분·기본파·고조파로 분해되며, 고조파 차수(홀수/짝수)는 파형의 대칭 조건에 따라 달라진다.
5. `pewf_05_fourier_analysis_power_loss_and_filter_design_application` (`important`): 푸리에 분석은 고조파 스펙트럼, RMS 기여도, 필터 설계의 기초가 되지만, 고조파 크기만으로 전력·손실을 단정할 수 없고 전압·전류의 각 차수 성분, 위상관계 및 부하 주파수 특성을 함께 고려해야 한다.

## 4. 오답 및 과장 판정 규칙 (PEWF-E001 ~ PEWF-E003)
- `pewf_e001_rms_equals_average_or_zero_heat` (`fatal`, ceiling 13): 평균값이 0인 교류 파형은 실효값(RMS)이나 저항 발열도 0이라거나, 평균값과 실효값이 항상 같은 물리량이라고 주장한다.
- `pewf_e002_only_odd_harmonics_always` (`major`, ceiling 14): 모든 비정현파는 파형 대칭 조건과 무관하게 언제나 홀수차(3·5·7차) 고조파만 존재한다고 단정한다.
- `pewf_e003_magnitude_only_harmonic_power` (`major`, ceiling 14): 전압·전류 위상관계와 부하 주파수 특성을 무시한 채 고조파 크기만으로 모든 전력과 손실을 계산할 수 있다고 주장한다.
