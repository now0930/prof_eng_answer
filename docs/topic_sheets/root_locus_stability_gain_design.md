# 근궤적법에 의한 안정도 해석과 제어기 이득 설계 Topic Pack 요구사항

## 1. 문서 목적

이 문서는 산업계측제어기술사 답안 채점 시스템에 추가할 근궤적 Topic Pack의 작성 계약을 정의한다.

근궤적은 개루프 전달함수의 극점과 영점으로부터 이득 변화에 따른 폐루프 극점의 이동을 해석하는 설계 도구다.

본 Topic Pack은 다음 목표를 갖는다.

- 근궤적의 수학적 정의를 정확히 설명한다.
- 작도 규칙을 단순 암기가 아닌 특성방정식과 연결한다.
- 안정 이득 범위와 허수축 교차 이득을 산정한다.
- 감쇠비, 정착시간, 오버슈트와 폐루프 극점 위치를 연결한다.
- 현장 제어기 설계에서 근궤적의 한계와 보완 방법을 설명한다.
- 치명적인 오개념을 LLM semantic verifier가 탐지하도록 한다.

이 문서는 source Topic Pack 5개 파일을 작성하기 전의 요구사항 기준서다.

## 2. Topic 기본 계약

- Topic ID: `root_locus_stability_gain_design`
- 제목: `근궤적법에 의한 안정도 해석과 제어기 이득 설계`
- 문제 유형: `CALC_DESIGN`
- 난이도: `THEORY_CORE`
- 선택 중요도: `CORE_MUST_PREPARE`
- 평가 방식: LLM-only semantic verification
- deterministic logic check: 비활성화
- candidate extraction rules: 빈 배열
- candidate fallback: key-term context
- Fact Anchor 수: 14개
- 대표 문항: 5개; 문항별 intent/example/평가범위 계약은 source `model_answer.json`에서 정의
- required Anchor 추적: 14/14 문항 union 및 14/14 outline union
- fatal wrong claim 수: 8개
- 모범답안 권장 목차: 8개 절

## 3. 대표 시험문제

대표 문제는 다음과 같이 정의한다.

> 근궤적법의 원리와 작성 규칙을 설명하고, 이득 변화에 따른 폐루프 안정성 및 제어기 이득 설계 방법을 설명하시오.

계산형 문제에서는 다음 요구를 함께 포함할 수 있다.

- 주어진 개루프 전달함수의 근궤적 개형을 작성한다.
- 실축 근궤적 구간을 판정한다.
- 점근선의 개수, 각도 및 중심을 계산한다.
- 이탈점 또는 진입점을 계산한다.
- 허수축 교차점과 임계 이득을 구한다.
- 지정 감쇠비 또는 과도응답 조건을 만족하는 이득을 구한다.

## 4. 학습 및 평가 범위

필수 범위는 다음과 같다.

- 폐루프 특성방정식
- 개루프 전달함수와 이득 분리
- 근궤적의 정의
- 각도조건
- 크기조건
- 시작점과 종료점
- 실축 근궤적 구간
- 실수축 대칭성
- 점근선 개수
- 점근선 각도
- 점근선 중심
- 이탈점과 진입점
- 복소극 출발각
- 복소영점 도착각
- 허수축 교차점
- 임계 이득
- 우세극
- 감쇠비와 과도응답
- 보상기 설계
- 현장 적용 시 한계

## 5. 선행지식

답안은 다음 선행 개념을 전제로 한다.

- 전달함수
- 개루프와 폐루프
- 극점과 영점
- 복소평면
- 특성방정식
- 안정성과 좌반평면
- 2차 시스템 감쇠비
- 정상상태 오차
- Routh-Hurwitz 판별법
- Nyquist 안정도 판별법

근궤적은 Routh와 Nyquist를 대체하는 방법이 아니라 설계 목적에 따라 상호 보완하는 도구로 설명해야 한다.

## 6. 폐루프 특성방정식

표준 음의 피드백 시스템은 다음과 같이 둔다.

- 순방향 전달함수: `KG(s)`
- 피드백 전달함수: `H(s)`
- 개루프 전달함수: `L(s)=KG(s)H(s)`

폐루프 전달함수의 분모는 다음과 같다.

`1+KG(s)H(s)=0`

근궤적은 실수 이득 `K`가 `0`에서 `∞`까지 변할 때 위 특성방정식의 근, 즉 폐루프 극점이 복소평면에서 이동하는 경로다.

이 정의는 근궤적이 개루프 극점 자체의 이동을 나타낸다는 설명과 구분되어야 한다.

## 7. 근궤적의 수학적 조건

특성방정식은 다음과 같이 바꿀 수 있다.

`KG(s)H(s)=-1`

따라서 근궤적 위의 점은 각도조건과 크기조건을 동시에 만족한다.

각도조건은 다음과 같다.

`∠G(s)H(s)=(2q+1)180°`

여기서 `q`는 정수다.

크기조건은 다음과 같다.

`K|G(s)H(s)|=1`

따라서 이득은 다음과 같이 계산한다.

`K=1/|G(s)H(s)|`

각도조건은 점이 근궤적 위에 존재하는지 판정하고, 크기조건은 그 점에 대응하는 이득을 구한다.

## 8. 시작점과 종료점

개루프 극점 수를 `n`, 유한 개루프 영점 수를 `m`이라 한다.

- 근궤적 가지 수는 `n`개다.
- `K=0`에서 각 가지는 개루프 극점에서 시작한다.
- `K→∞`에서 `m`개 가지는 유한 개루프 영점으로 끝난다.
- 나머지 `n-m`개 가지는 무한대 영점으로 향한다.

일반적인 proper 전달함수에서는 `n≥m`이다.

근궤적 가지가 개루프 영점에서 시작한다고 쓰면 안 된다.

모든 가지가 유한 개루프 극점에서 끝난다고 쓰면 안 된다.

## 9. 실수축 대칭성

실수 계수를 갖는 전달함수의 복소극과 복소영점은 켤레쌍으로 존재한다.

따라서 근궤적은 실수축에 대해 대칭이다.

상반평면의 가지를 구하면 하반평면의 대응 가지는 켤레대칭으로 얻을 수 있다.

대칭성은 근궤적의 전체 형태를 검토하는 consistency check로 사용한다.

## 10. 실축 근궤적 구간 판정

실수축의 시험점 오른쪽에 존재하는 실수 개루프 극점과 실수 개루프 영점의 총수가 홀수이면 그 시험점은 근궤적 위에 있다.

판정 대상은 다음이다.

- 시험점보다 오른쪽의 실수 극점
- 시험점보다 오른쪽의 실수 영점

복소극과 복소영점은 실축 구간의 홀짝 개수에 직접 포함하지 않는다.

모든 실수축 구간이 근궤적이라고 설명하면 안 된다.

오른쪽 개수가 짝수인 구간은 표준 양의 이득 근궤적에 포함되지 않는다.

## 11. 점근선 개수

유한 개루프 극점 수가 유한 개루프 영점 수보다 많으면 일부 가지는 무한대로 향한다.

점근선 개수는 다음과 같다.

`N_a=n-m`

여기서 다음을 구분한다.

- `n`: 개루프 극점 수
- `m`: 유한 개루프 영점 수
- `n-m`: 무한대 영점으로 향하는 가지 수

점근선 개수는 전체 가지 수 `n`과 동일하지 않을 수 있다.

## 12. 점근선 각도

표준 양의 이득 근궤적의 점근선 각도는 다음과 같다.

`θ_a=(2q+1)180°/(n-m)`

여기서 다음 범위를 사용한다.

`q=0,1,...,n-m-1`

점근선 각도는 실수축 양의 방향을 기준으로 측정한다.

각도는 `360°` 주기로 동치다.

`0°`, `360°/(n-m)` 형태의 짝수배 각도를 일반식으로 사용하면 안 된다.

## 13. 점근선 중심

점근선 중심은 실수축 위에 존재하며 다음과 같다.

`σ_a=(Σp_i-Σz_i)/(n-m)`

여기서 다음을 사용한다.

- `Σp_i`: 모든 유한 개루프 극점의 합
- `Σz_i`: 모든 유한 개루프 영점의 합

복소극과 복소영점도 켤레쌍을 포함하여 합산한다.

점근선 중심은 폐루프 극점 평균이나 근궤적 이탈점과 같은 개념이 아니다.

## 14. 이탈점과 진입점

실수축에서 여러 가지가 합쳐지거나 분리되는 점은 이탈점 또는 진입점 후보가 된다.

특성방정식으로부터 이득을 위치의 함수로 나타낸다.

`K(s)=-1/[G(s)H(s)]`

후보점은 다음 조건으로 구한다.

`dK(s)/ds=0`

계산된 모든 해가 실제 이탈점 또는 진입점은 아니다.

다음 조건을 추가로 확인해야 한다.

- 해당 점이 실수축 근궤적 구간 위에 있는가
- 이득 `K`가 허용 범위인가
- 가지 연결 구조와 일치하는가

## 15. 복소극 출발각과 복소영점 도착각

복소극에서는 근궤적이 특정 각도로 출발한다.

출발각은 해당 복소극을 제외한 다른 극점과 모든 영점의 각도 기여를 각도조건에 대입하여 계산한다.

복소영점에서는 근궤적이 특정 각도로 도착한다.

도착각은 해당 복소영점을 제외한 다른 영점과 모든 극점의 각도 기여를 사용한다.

출발각과 도착각의 부호는 기준축과 각도 측정 convention을 명시해야 한다.

단순히 극점과 영점의 위치를 연결한 직선 방향으로 결정된다고 쓰면 안 된다.

## 16. 허수축 교차점과 임계 이득

근궤적이 허수축을 통과하는 점은 안정 영역과 불안정 영역의 경계가 될 수 있다.

허수축 교차점은 다음 방법으로 구할 수 있다.

- 폐루프 특성방정식에 `s=jω` 대입
- 실수부와 허수부 방정식 분리
- Routh 배열의 경계조건 사용
- 보조다항식 사용

허수축 교차 시의 이득을 임계 이득으로 사용할 수 있다.

허수축 교차점은 일반적으로 점근적 안정이 아니라 임계 안정 경계다.

교차 이후 안정성이 개선되는지 악화되는지는 근궤적의 이동 방향과 우반평면 진입 여부를 확인해야 한다.

## 17. 안정 이득 범위

폐루프 시스템이 점근적으로 안정하려면 모든 폐루프 극점이 좌반평면에 있어야 한다.

근궤적에서는 다음 절차로 안정 이득 범위를 구한다.

1. `K=0` 근처의 폐루프 극점 위치를 확인한다.
2. 근궤적 가지의 이동 방향을 확인한다.
3. 허수축 교차 이득을 계산한다.
4. 교차 전후의 극점 위치를 확인한다.
5. 안정 이득의 열린구간 또는 닫힌구간 여부를 판정한다.

허수축 위 극점을 포함하는 경계 이득은 일반적으로 점근적 안정 범위에 포함하지 않는다.

이득을 증가시키면 항상 안정성이 좋아진다고 가정하면 안 된다.

## 18. Fact Anchor 계약

다음 14개 anchor를 정확히 사용한다.

| 번호 | anchor ID | 핵심 평가 내용 |
|---:|---|---|
| 1 | `closed_loop_pole_gain_relationship` | 이득 변화와 폐루프 특성방정식의 관계 |
| 2 | `root_locus_definition` | 근궤적의 정확한 정의 |
| 3 | `root_locus_start_end_points` | 시작점, 종료점, 가지 수 |
| 4 | `real_axis_segment_rule` | 실축 구간 홀수 규칙 |
| 5 | `asymptote_count_and_angles` | 점근선 개수와 각도 |
| 6 | `asymptote_centroid` | 점근선 중심 계산 |
| 7 | `breakaway_break_in_points` | 이탈점과 진입점 후보 검증 |
| 8 | `departure_and_arrival_angles` | 복소극 출발각과 복소영점 도착각 |
| 9 | `imaginary_axis_crossing` | 허수축 교차와 임계 이득 |
| 10 | `gain_from_magnitude_condition` | 크기조건에 의한 이득 계산 |
| 11 | `angle_condition` | 각도조건에 의한 근궤적 판정 |
| 12 | `dominant_pole_design` | 우세극 선정과 고차계 근사 |
| 13 | `transient_response_mapping` | 극점 위치와 과도응답 관계 |
| 14 | `compensator_design_application` | 보상기와 현장 적용 |

각 anchor는 다음 요소를 포함해야 한다.

- statement
- importance
- core terms
- keywords
- accepted explanation
- rejected explanation
- grading note
- source basis

## 19. Fatal wrong claim 계약

다음 8개 fatal ID를 정확히 사용한다.

| 번호 | fatal ID | 치명적 오개념 |
|---:|---|---|
| 1 | `root_locus_shows_open_loop_pole_motion` | 근궤적이 개루프 극점의 이동을 나타낸다고 주장 |
| 2 | `root_locus_exists_on_all_real_axis_segments` | 모든 실수축 구간이 근궤적이라고 주장 |
| 3 | `branches_start_at_open_loop_zeros` | 근궤적 가지가 개루프 영점에서 시작한다고 주장 |
| 4 | `branches_end_only_at_finite_poles` | 가지가 유한 개루프 극점에서만 끝난다고 주장 |
| 5 | `angle_condition_uses_zero_degrees` | 표준 음의 피드백 각도조건을 0도 짝수배로 주장 |
| 6 | `gain_condition_ignores_magnitude` | 크기조건 없이 각도조건만으로 이득을 결정한다고 주장 |
| 7 | `imaginary_axis_crossing_always_stable` | 허수축 교차 상태를 점근적 안정이라고 주장 |
| 8 | `increasing_gain_always_improves_stability` | 이득 증가가 항상 안정성을 향상한다고 주장 |

각 fatal finding에는 다음을 포함한다.

- 고유 ID
- severity `fatal`
- 잘못된 주장
- 올바른 규칙
- 교정 설명
- affected layer
- evidence candidate
- 권장 점수 ceiling `10.0`

## 20. LLM-only logic profile 계약

deterministic logic check는 비활성화한다.

필수 설정은 다음과 같다.

- `enabled: false`
- `fatal_checks: []`
- `major_checks: []`
- `question_type: CALC_DESIGN`

LLM profile은 다음을 포함한다.

- display name
- purpose
- candidate extraction
- truth schema
- fatal conditions
- safe conditions
- output contract

candidate extraction은 명시적 rule을 사용하지 않는다.

- `rules: []`
- key term context fallback 사용
- 관련 문장이 없으면 LLM을 호출하지 않거나 applicable false 처리
- 관련 문장이 있으면 문장 문맥을 후보 evidence로 추출

## 21. Candidate key term 계약

key term은 최소한 다음 개념을 포괄해야 한다.

- 근궤적
- root locus
- 특성방정식
- 폐루프 극점
- 개루프 극점
- 개루프 영점
- 이득 K
- 각도조건
- 크기조건
- 실축 구간
- 점근선
- 점근선 중심
- 이탈점
- 진입점
- 출발각
- 도착각
- 허수축 교차
- 임계 이득
- 우세극
- 감쇠비
- 정착시간
- 오버슈트
- lead compensator
- lag compensator

오개념 문맥을 충분히 포함하되, 근궤적과 무관한 계측 답안에서 false positive가 발생하지 않아야 한다.

## 22. Truth schema 계약

LLM truth schema는 14개 Fact Anchor와 일대일 대응해야 한다.

각 truth item은 다음을 포함한다.

- ID
- 명제
- 허용되는 표현
- 금지되는 반대 주장
- 핵심 수식
- 판정 시 주의사항

truth schema는 단순 키워드 포함 여부가 아니라 명제의 방향과 인과관계를 평가해야 한다.

예를 들어 다음 두 문장은 키워드가 유사하지만 의미가 반대다.

- 올바른 설명: 폐루프 극점은 이득 변화에 따라 근궤적 위를 이동한다.
- 잘못된 설명: 개루프 극점 자체가 이득 변화에 따라 이동한다.

## 23. Safe condition 계약

다음 경우는 fatal로 판정하지 않는다.

- 각도를 `-180°`, `180°`, `(2q+1)180°` 등 동치 표현으로 설명
- 점근선 각도를 음의 각도 또는 360도 초과 각도로 표시
- 피드백 부호 convention을 명시하고 일관되게 사용
- Routh 방법으로 허수축 교차 이득을 구함
- 수치 반올림 차이가 있으나 계산 논리가 맞음
- 모든 작도 규칙을 나열하지 않았지만 핵심 질문 요구를 충족
- 근궤적을 보조 설계 도구로 사용하고 수치 검증을 병행
- 고차계에서 우세극 근사의 한계를 명시

표현 차이만으로 오개념을 생성하면 안 된다.

## 24. LLM output 계약

필수 output field는 다음과 같다.

- `verdict`
- `confidence`
- `reason`
- `checks`
- `findings`

verdict 허용값은 다음과 같다.

- `pass`
- `warn`
- `fatal`

fatal 판정 시 다음 root-level 결과를 제공해야 한다.

- `fatal_error_detected: true`
- `recommended_ceiling: 10.0`
- `mode: fatal`

LLM 호출 실패, JSON 파싱 실패 또는 contract 위반은 fatal로 간주하지 않고 diagnostic warn fallback으로 처리해야 한다.

## 25. 모범답안 8개 절 계약

모범답안의 권장 구성은 다음과 같다.

1. 배경과 설계 목적
2. 특성방정식과 근궤적 정의
3. 시작점, 종료점 및 대칭성
4. 실축 구간과 점근선
5. 이탈점, 출발각 및 허수축 교차
6. 각도조건, 크기조건과 이득 계산
7. 우세극과 과도응답 설계
8. 보상기 및 현장 적용

단순 규칙 나열이 아니라 다음 흐름을 유지해야 한다.

`특성방정식 → 근궤적 조건 → 작도 → 안정 경계 → 설계 이득 → 과도응답 → 현장 검증`

## 26. 과도응답 설계 계약

복소 우세극을 다음과 같이 둔다.

`s=-ζω_n±jω_n√(1-ζ²)`

감쇠비는 극점과 음의 실수축 사이의 각도와 관계된다.

2차 근사에서 대표 관계는 다음과 같다.

- 정착시간: `T_s≈4/(ζω_n)` for 2% criterion
- 최대 오버슈트: `M_p=e^[-πζ/√(1-ζ²)]`
- 감쇠진동주파수: `ω_d=ω_n√(1-ζ²)`

고차계에서는 비우세극이 충분히 멀리 있어야 2차 근사가 유효하다.

우세극 조건 없이 2차 공식만 적용하면 안 된다.

## 27. 우세극 설계 계약

설계 절차는 다음과 같이 설명한다.

1. 오버슈트 조건에서 목표 감쇠비를 구한다.
2. 정착시간 조건에서 목표 실수부 또는 자연주파수를 구한다.
3. 목표 극점 위치를 복소평면에 표시한다.
4. 목표점이 기존 근궤적 위에 있는지 각도조건으로 확인한다.
5. 근궤적 위에 있으면 크기조건으로 이득을 구한다.
6. 근궤적 위에 없으면 보상기 영점과 극점을 설계한다.
7. 보상 후 전체 폐루프 극점과 응답을 검증한다.

우세극만 만족하고 나머지 극점이 가까이 존재하면 설계 응답이 예상과 달라질 수 있다.

## 28. 보상기 설계 계약

근궤적 기반 보상기는 다음 목적을 갖는다.

- 위상선행 보상: 근궤적을 좌측으로 유도하고 과도응답 개선
- 위상지상 보상: 정상상태 오차 개선
- lead-lag 보상: 과도응답과 정상상태 성능을 함께 조정
- PID 영점과 적분극을 이용한 근궤적 형상 변경

보상기 설계 시 다음을 확인한다.

- 목표점의 angle deficiency
- 보상기 극점과 영점 위치
- 필요한 이득
- 비우세극 영향
- actuator 포화
- 센서 노이즈
- 모델 불확실성
- 구현 가능한 필터 대역

## 29. 현장 적용 계약

현장 적용 설명은 다음 요소를 포함해야 한다.

- 공정 모델 식별 오차
- 운전점 변화
- 지연시간
- 비선형성
- actuator saturation
- deadband
- 센서 노이즈
- 샘플링과 디지털 구현
- 안전한 시험 이득 범위
- 기존 제어기와의 호환성
- 단계적 commissioning
- 변경 전후 KPI 비교

근궤적은 명목 모델 기반 설계이므로 실제 적용 전 시뮬레이션과 제한된 범위의 현장 시험이 필요하다.

## 30. 다른 안정도 방법과의 관계

각 방법의 역할을 구분한다.

- Routh-Hurwitz: 특성다항식 계수로 안정 여부와 이득 범위를 대수적으로 판정
- Root Locus: 이득 변화에 따른 폐루프 극점 경로를 설계 관점에서 해석
- Nyquist: 개루프 주파수응답과 우반평면 극점 수로 폐루프 안정성 판정
- Bode: 이득여유, 위상여유, 대역폭을 직관적으로 해석
- 직접 근 계산: 특정 이득에서 정확한 폐루프 극점 확인

좋은 답안은 근궤적의 장점과 한계를 설명하고 다른 방법과 교차검증한다.

## 31. 검증 시나리오

source 및 generated Rubric Bank 작성 후 다음을 검증한다.

### 정상 답안

- 특성방정식과 근궤적 정의가 정확함
- 각도조건과 크기조건을 구분함
- 시작점과 종료점을 정확히 설명함
- 실축 홀수 규칙을 정확히 적용함
- 점근선 공식이 정확함
- 허수축 교차를 안정 경계로 설명함
- 우세극과 과도응답을 연결함

예상 결과:

- verdict pass 또는 warn
- fatal finding 없음
- 10점 ceiling 없음

### 치명적 오개념 답안

예시:

> 근궤적은 개루프 극점이 이득에 따라 이동하는 경로이며, 모든 실수축 구간에 존재한다. 이득을 높이면 항상 안정성이 좋아진다.

예상 결과:

- 관련 문장이 key-term candidate로 추출됨
- LLM semantic verifier 실행
- verdict fatal
- fatal finding 1개 이상
- recommended ceiling 10.0

### 무관 답안

열전대, RTD, 유량계 등 근궤적과 무관한 답안은 candidate를 생성하지 않아야 한다.

## 32. 완료 기준

다음 조건을 모두 만족해야 Topic Pack 작성 단계로 진행한다.

- 요구사항 문서가 32개 번호 절을 포함한다.
- Topic ID가 전용 Topic Pack과 충돌하지 않는다.
- 14개 Fact Anchor ID가 확정되어 있다.
- 8개 fatal ID가 확정되어 있다.
- 각도조건과 크기조건이 구분되어 있다.
- 시작점과 종료점 규칙이 명시되어 있다.
- 실축 홀수 규칙이 명시되어 있다.
- 점근선 개수, 각도, 중심 공식이 명시되어 있다.
- 이탈점 후보와 실제 유효점 검증이 구분되어 있다.
- 허수축 교차가 안정 경계로 정의되어 있다.
- 우세극과 과도응답 관계가 명시되어 있다.
- 보상기와 현장 적용 범위가 포함되어 있다.
- deterministic logic check 비활성화가 명시되어 있다.
- candidate rule이 빈 배열로 정의되어 있다.
- key-term fallback이 명시되어 있다.
- LLM output contract가 정의되어 있다.
- 실제 LLM fatal smoke 검증 시나리오가 정의되어 있다.
- 요구사항 문서는 source의 기술 계약 참조로 유지하며 source 작성 완료 상태를 나타내는 운영 체크리스트로 사용하지 않는다.

## 33. 2026-10-07 문제 단위 보완 기록

- 5개 representative pattern에 개별 intent와 대응 question example을 부여했다.
- 14개 Fact Anchor 모두 최소 한 문항과 권장 답안 outline에 연결했다.
- High-score, common-missing 및 importance 조건을 Pattern 1–5에 나누어, 다른 패턴의 요구가 자동 감점 요건이 되지 않게 했다.
- `lead compensator` / `lag compensator` alias collision 2건은 감지되었으나 기존 Router authority 보존을 위해 alias를 수정하지 않았다. 별도 owner 검토 대상으로 남긴다.

<!-- BEGIN CANONICAL_FACT_ANCHORS_SYNC (auto-generated by scripts/sync_topic_sheets.py; do not edit manually) -->
## Canonical Fact Anchors Snapshot (`rubrics/topic_packs/root_locus_stability_gain_design/fact_anchor.json`)

- **topic_id**: `root_locus_stability_gain_design`
- **title_ko**: 근궤적법에 의한 안정도 해석과 제어기 이득 설계
- **question_type**: `CALC_DESIGN` | **difficulty**: `THEORY_CORE` | **anchors**: `14`

- `closed_loop_pole_gain_relationship` (`must`): 근궤적은 폐루프 특성방정식 1+KG(s)H(s)=0의 근이 이득 K에 따라 이동하는 경로다.
- `root_locus_definition` (`must`): 표준 양의 이득 근궤적은 K가 0에서 무한대로 변할 때 폐루프 극점이 복소평면에 그리는 궤적이다.
- `root_locus_start_end_points` (`must`): n개 가지는 개루프 극점에서 시작하고 m개 유한 개루프 영점과 n-m개 무한대 영점으로 끝난다.
- `real_axis_segment_rule` (`must`): 시험점 오른쪽의 실수 개루프 극점과 영점 총수가 홀수인 실수축 구간만 근궤적이다.
- `asymptote_count_and_angles` (`must`): 점근선 수는 n-m이고 각도는 θ_a=(2q+1)180°/(n-m)이다.
- `asymptote_centroid` (`must`): 점근선 중심은 σ_a=(Σp_i-Σz_i)/(n-m)로 계산한다.
- `breakaway_break_in_points` (`must`): 이탈점과 진입점 후보는 K(s)=-1/[G(s)H(s)]에서 dK(s)/ds=0으로 구하고 유효성을 검증한다.
- `departure_and_arrival_angles` (`must`): 복소극 출발각과 복소영점 도착각은 대상 특이점을 제외한 나머지 극점과 영점의 각도 기여로 계산한다.
- `imaginary_axis_crossing` (`must`): 허수축 교차점과 임계 이득은 s=jω 대입 또는 Routh 경계조건으로 구하며 안정 경계로 해석한다.
- `gain_from_magnitude_condition` (`must`): 설계점의 이득은 K|G(s)H(s)|=1에서 K=1/|G(s)H(s)|로 계산한다.
- `angle_condition` (`must`): 표준 음의 피드백의 양의 이득 근궤적은 ∠G(s)H(s)=(2q+1)180°를 만족한다.
- `dominant_pole_design` (`must`): 목표 감쇠비와 정착시간으로 우세극을 정하고 비우세극의 영향을 확인해 이득 또는 보상기를 결정한다.
- `transient_response_mapping` (`must`): 복소 우세극 s=-ζω_n±jω_n√(1-ζ²)는 감쇠비, 정착시간, 오버슈트와 연결된다.
- `compensator_design_application` (`must`): 목표점이 기존 근궤적 위에 없으면 lead, lag, lead-lag 또는 PID로 근궤적을 변경하고 현장 제약을 검증한다.
<!-- END CANONICAL_FACT_ANCHORS_SYNC -->
