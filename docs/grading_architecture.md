# Grading Architecture

이 문서는 현재 `prof_eng_answer`의 채점 pipeline과 점수 소유권을 설명한다.

세부 provider 설정은 `llm_provider.md`, Difficulty와 ceiling은 `difficulty_and_selection_strategy.md`, Question Type은 `question_type_taxonomy.md`, Topic Pack 구조는 `topic_pack_architecture.md`를 우선한다.

## 1. 기본 원칙

기술사 답안은 단순 키워드 포함 여부가 아니라 다음을 함께 평가한다.

- 문제 요구를 직접 충족하는가
- 핵심 Fact가 정확한가
- 원리·수식·조건과 결과를 논리적으로 연결하는가
- 현장 적용 조건, 리스크, 비용, 유지보수성을 판단하는가
- 결론과 제언이 Fact에서 도출되는가
- 같은 오류를 여러 layer에서 중복 감점하지 않는가
- 최종 저장 객체와 Telegram 출력 객체가 일치하는가

점수의 canonical owner는 A/B/C/D/E layer다. Question Type, Fact Anchor, Model Answer, Logic Check, deterministic checker와 Difficulty는 근거·보정·제한을 제공한다.

## 2. A/B/C/D/E 25점 구조

| Layer | 이름 | 배점 | 평가 초점 |
|---|---|---:|---|
| A | 문제 진입·답안 구조 | 3 | 배경, 핵심 쟁점, 목차와 답안 구조 |
| B | 문제 요구 해석·완전성 | 6 | 요구동사, 세부 요구, 직접 응답과 완전성 |
| C | 유형별 Fact 기반 내용 설명 | 8 | 핵심 Fact, 원리, 식, 조건, 인과관계의 정확성 |
| D | 현장 적용·설계 판단·제언 | 6 | 적용조건, trade-off, 비용, 리스크, 검증 가능성 |
| E | 연결성·면접 방어 가능성 | 2 | 문단 연결, 결론, 근거의 방어 가능성 |
| 합계 |  | 25 |  |

| 기준 | 점수 |
|---|---:|
| 공식 합격선 | 15 |
| 실전 목표선 | 17 |
| 고득점 기준 | 20 |

Source of truth는 `rubrics/scoring_model/default.json`이다.

## 3. Runtime 흐름

```text
Telegram /grade
  → 원문 보존·제출 정규화·문제문 기반 Topic routing
  → canonical claim 및 질문 요구 evidence 추출
  → deterministic requirement evaluation (SATISFIED/PARTIAL/WRONG/MISSING)
  → deterministic score evidence: A/B/C/D/E
  → 기존 limit·fatal·ceiling·pass 정책
  → 선택적 QUALITATIVE_DE_MODE=argon D/E 제안 검증 및 D/E 교체
  → final grading decision / consistency 검증
  → canonical evaluation ledger (점수 변경 없는 projection)
  → grade.json 저장·Telegram formatter
```

결정론적 primary grader가 요구 상태와 A/B/C/D/E 점수를 계산한다. 기본 정성 D/E 모드는 꺼져 있으며, `argon`은 명시적으로 선택할 때만 D/E를 함께 대체한다. 이와 별도로 문제 의도 기반 D-only 정성 보정(`qualitative_d_intent_evaluation`, `grading/qualitative/d_intent_evaluator.py`)은 `QUALITATIVE_DE_MODE`와 무관하게 LLM provider가 구성된 환경에서 동작하며(`QUALITATIVE_D_INTENT_MODE=off` / `QUALITATIVE_D_INTENT_AUTO=0`으로 비활성화 가능), 근거 검증 실패 시 기존 결정론적 D 점수로 폴백한다. LLM은 A/B/C, 요구 상태, fatal, 최종 판정을 소유하지 않는다. `bot.py`는 확정 grade 저장 전 persistence/consistency guard를 수행하며 Telegram에는 최종 grade 객체를 전달한다.


### 3.1 제출문 정규화 계약

`grade_submission_normalizer.py`는 채점 입력 앞단의 topic-neutral transport normalization을 소유한다.

정규화 대상:

- Telegram timestamp와 speaker prefix
- Bot 응답 블록
- 중첩 `/grade`와 `/cancel`
- 종료 표식 `끝`
- zero-width 문자
- 과도한 앞뒤 공백과 연속 빈 줄

정규화는 기술 문장, 수식, 단위와 주장 내용을 재작성하지 않는다.

`bot.py`는 다음 증적을 session에 보존한다.

```text
input.raw.txt
input.txt
input.normalized.txt
submission_normalization.json
```

공통 `grading_agents.py` 경계도 동일 normalizer를 적용한다. 정규화 결과는 idempotent해야 하며 같은 입력을 반복 정규화해도 결과가 변하지 않아야 한다.

## 4. Layer 점수 근거

| Layer | 현재 점수 근거 |
|---|---|
| A | 답안의 구조·목차·전개 cue |
| B | 결정론적으로 평가한 요구사항 coverage |
| C | 요구사항의 정확성 상태와 중요도 |
| D | 답안의 판단 관계 evidence cue; 선택적 정성 경로에서는 D1/D2/D3 제안 |
| E | 답안의 연결 cue; 선택적 정성 경로에서는 E1/E2 제안 |

배점과 layer limit은 `rubrics/scoring_model/default.json` 및 `deterministic_score_engine.py`가 기준이다. 결정론 D 점수는 [`deterministic_score_evidence.py`](../grading/scoring/deterministic_score_evidence.py), 선택적 D/E 제안은 [`de_shadow.py`](../grading/qualitative/de_shadow.py)에서 계산·검증한다. 정성 제안은 의미적 진실을 자동 증명하지 않으며, program-owned cap/fatal/pass 규칙이 우선한다.

## 5. Question Type

Active Question Type은 4종이다.

- `PRINCIPLE_INTERPRETATION`
- `DIAGNOSIS_ACTION`
- `COMPARE_SELECTION`
- `IMPLEMENTATION_EVALUATION`

최종 Question Type lens는 **문제문만** 사용한다. 답안 내용, 길이, 표현 차이로 type을 바꾸지 않는다.

Semantic grader는 coverage evidence를 제공할 수 있지만 type 소유권은 deterministic router와 canonical taxonomy에 있다.

### 5.1 Question Type provenance 계약

- `question_contract.json`의 `question_type.id`가 session의 canonical Question Type이다.
- 후단 adapter는 Question Contract가 전달되면 문제문을 다시 분류하지 않는다.
- Question Contract가 없는 호환 경로만 `question_type_router.detect_question_type`을 사용한다.
- `question_type`, `question_type_v2`, root `question_type_coverage`, coverage score adjustment는 같은 canonical type을 사용한다.
- `legacy_grade_reference`, `model_answer_reference` 등 reference-only branch의 type과 coverage는 최종 판정·점수·출력의 source가 될 수 없다.
- semantic coverage type이 canonical type과 다르면 유형별 coverage를 무효화하되, 문제문에서 직접 추출한 explicit requirement evidence는 보존한다.

## 6. Coverage 상태

명시적 요구와 Question Type coverage는 다음 네 상태를 사용한다.

| 상태 | 의미 |
|---|---|
| `present` | 정확하고 충분하게 응답 |
| `partial` | 직접 응답했지만 불충분 |
| `incorrect` | 직접 응답했지만 핵심 Fact가 틀림 |
| `missing` | 실질적으로 응답하지 않음 |

`incorrect`와 `missing`은 다르다.

- `incorrect`: correctness 문제
- `missing`: completeness 문제

직접 답했지만 틀린 내용을 `missing`으로 바꾸지 않는다.

## 7. 명시적 요구 hard cap

`explicit_requirement_cap.py`가 authoritative runtime이다.

Hard cap은 다음 조건을 모두 만족할 때만 적용한다.

- `question_type_coverage.coverage_source=semantic_grader`
- explicit requirement block의 `source=question_text`
- `extraction_confidence=high`
- `is_core=true`
- 상태가 `missing`

`partial`과 `incorrect`는 hard cap 대상이 아니다.

| 실제 핵심 누락 | B 상한 | 총점 상한 |
|---|---:|---:|
| 1개 | 3.5 / 6 | 17.0 / 25 |
| 2개 이상 | 2.0 / 6 | 14.0 / 25 |
| 전체 | 1.5 / 6 | 12.5 / 25 |

이 정책은 일반 Question Type sub-criteria 부족을 hard cap으로 바꾸기 위한 기능이 아니다.

## 8. Fact Anchor와 Model Answer

Fact Anchor는 topic별 factual coverage를 제공한다.

- 정의
- 핵심 수식
- 조건
- 분류 기준
- 인과관계
- 비교축
- 현장 판단을 지탱하는 Fact

Model Answer는 정답 문장 매칭용이 아니다.

- 고득점 답안 구조
- 설명 깊이
- common missing points
- field connection
- question demand와의 관계

현재 기본 runtime bank는 Topic Pack source에서 생성한 `rubrics/generated/` bank다.
Fact Anchor의 채점 참조 적격성은 별도 exclusion overlay가 제어한다. 2026-11-04 기준 2,092개 중 539개가 일반 채점 참조에서 차단되며, 비차단 1,553개를 모두 사실 검증 완료로 간주하지 않는다. 후보 검토와 운영 승인은 분리한다([적격성 정책](fact_anchor_eligibility_policy.md), [운영 기록](../reports/fact_anchor_1656_operational_deployment_20261104.md)).

## 9. Logic Check와 deterministic checker

Logic Check는 정답과 직접 충돌하는 핵심 이론 오류를 검증한다.

Topic-specific checker는 수식, 부호, 방향, 조건 같은 deterministic defect를 보완한다.

검증된 defect는 evidence bridge를 통해 explicit requirement와 연결될 수 있으며 해당 응답 상태는 `incorrect`로 동기화할 수 있다.

Coverage 표시 동기화 자체는 점수를 직접 변경하지 않는다.

## 10. Single-owner score policy

같은 오류를 여러 layer에서 중복 감점하지 않는다.

기본 원칙:

- B는 요구 응답 여부와 완전성
- C는 factual correctness의 기본 owner
- D는 독립적인 현장 판단·설계 판단
- E는 독립적인 연결성·방어 가능성

예를 들어 C에서 검증된 Fact 오류가 이미 score owner를 갖는다면, 동일 사실을 B completeness와 D/E에서 다시 직접 감점하지 않는다.

동일한 공학 요구가 Topic anchor와 synthetic fatal requirement로 여러 번 표현될 때는
machine contract의 선택적 `score_group_id`를 사용한다. 원시 requirement와 finding은
모두 보존하지만 점수 계산은 group당 한 번 수행한다. 그룹 상태는 `WRONG`을 최우선으로
하고, 모순이 없으면 `SATISFIED`, `PARTIAL`, `MISSING` 순으로 결정한다. 명시적 group이
없는 requirement는 `<owner_topic_id>:<requirement_id>`로 격리해 우연한 동명 ID를
합치지 않는다.

D/E 제한은 별도의 field judgement 또는 connection evidence가 있을 때만 독립적으로 적용한다.

### 10.1 Canonical evaluation ledger

`evaluation_ledger.py`는 문제문의 원자 요구사항마다 정확히 한 행을 만들고 semantic
coverage와 검증된 defect를 그 행에 병합한다. 상태의 최종 source of truth는
`canonical_evaluation_ledger`이며, 미평가 요구는 `unknown`으로 보존한다.

- 질문 요구 소유자: `question_demand_contract`
- 요구 상태 소유자: `canonical_evaluation_ledger`
- 완전성 점수 소유자: B
- 정확성 점수 소유자: C
- 숫자 점수 소유자: A/B/C/D/E layer

원장은 점수를 직접 변경하지 않는다. 모든 요구가 평가되지 않았으면 정확 충족률을
산출하지 않으며, 매칭되지 않은 coverage와 defect는 별도 감사 항목으로 보존한다.

### 10.2 Evidence-based calibration

`evidence_calibration.py`는 최종 원장과 이미 검증된 근거만 사용하여 confidence와
`strong` 허용 여부를 보정한다. 숫자 점수는 변경하지 않는다.

- 미평가 요구 또는 미해결 defect: confidence 최대 `low`
- exact projection 검증 없는 semantic evidence: 최대 `medium`
- 검증된 fatal: 최대 `medium`, `strong` 차단
- 모든 원자 요구가 `correct`이고 hard defect가 없을 때만 `strong` 허용

### 10.3 Canonical claim과 요구상태 판정 계약

결정론적 정확도는 문자열 출현 횟수가 아니라 canonical claim의 관계 정합성으로
판정한다. extractor는 다음 evidence만 만들며 상태·fatal·점수를 결정하지 않는다.

```text
subject · predicate · object · condition · polarity · source_span · extractor
```

Requirement evaluator는 이 evidence를 Question Demand, Topic contract와 global
engineering ontology에 대조해 다음 상태를 소유한다.

| 상태 | 결정 조건 |
|---|---|
| `SATISFIED` | 필수 개념·관계·조건이 정렬되고 직접 충돌이 없음 |
| `PARTIAL` | 관련 개념과 일부 관계는 있으나 필수 관계 또는 조건이 부족함 |
| `WRONG` | 관련된 명시적 주장이 contract 또는 불변조건과 충돌함 |
| `MISSING` | 요구에 연결할 실질 evidence가 없음 |

`UNKNOWN/ABSTAIN`은 extractor의 내부 상태다. 이를 임의로 `PARTIAL` 또는 `MISSING`으로
바꾸어 점수화하지 않는다. legacy adapter가 `SATISFIED`를 `CORRECT` 또는 `present`로
표시할 수는 있지만 의미와 credit을 변경할 수 없다.

부정·인용·정정 문맥에서는 최종 채택 주장을 분리한다. 예를 들어 잘못된 식을 인용한
뒤 명시적으로 정정한 답안은 인용된 식만으로 `WRONG`이 되지 않는다. 반대로 핵심
오류를 최종 결론으로 채택하면 관련 요구는 `WRONG`이며 ontology invariant가 지정한
경우에만 core/fatal로 전파한다. 하나의 일반 단어 또는 span을 관련 없는 여러 anchor의
독립 evidence로 중복 계산하지 않는다.

구현 owner는 `canonical_claim_extractor.py`와
`deterministic_requirement_evaluator.py`다. extractor는 global concept·predicate
ontology와 routed Topic의 additive machine contract를 사용하며 provider call과
grading authority가 모두 0이다. `assertion_context`는 `asserted`, `quoted`,
`rejected`, `corrected`로 제한되고 evaluator는 앞뒤 두 상태만 채택한다. 동일
claim ID는 최초로 정렬된 requirement 한 곳에만 배정한다. 현재 이 relation-level
정밀 판정은 machine contract가 있는 Topic부터 적용하며, 다른 Topic은 검증된 실제
오분류가 생길 때 contract를 점진적으로 추가한다.

Fact Anchor와 같은 `owner_topic_id + requirement_id`를 machine contract가 소유하면
canonical 결과가 lexical 결과를 대체한다. 이때 두 결과와 상태 변화는
`canonical_promotion.comparisons`에 남겨 과대평가 감소와 정상답안 회귀를 함께
감사한다. Anchor ID 기반 machine rule은 질문에서 선택된 `required_anchor_ids`로
범위를 제한한다. 반면 synthetic rule과 실제 invariant가 위반된 requirement는 질문
scope 밖이라는 이유로 제거하지 않는다.

### 10.4 자동 고득점 경계

일반 구조·현장 판단·연결 단서는 고득점의 필요 근거지만 25점의 충분조건은 아니다.
분량 기반 심화 자격을 충족하지 못하면 18.5점을 상한으로 하고, 현재의 일반 자동
evidence만으로 산정할 수 있는 최고점은 24점으로 제한한다. 25점은 Topic별 임의 cap
해제가 아니라 별도의 결정론적 exceptional-evidence contract가 심화된 계산·비교·검증
근거를 확인할 때만 허용한다. 이 상한은 `deterministic_score_engine.py`가 단일
소유하며 LLM 또는 출력 formatter가 변경할 수 없다.

Canonical predicate 자체가 부정 표면형을 의미로 포함하는 경우도 분리한다. 예를 들어
`PST가 full proof test를 대체하지 않는다`는 `supplements`의 positive claim이며,
단순 부정 polarity로 뒤집지 않는다. 쉼표·대조 접속으로 이어진 공학 입력 목록은 같은
subject의 evidence로 허용하되, 뒤에 등장한 더 가까운 compatible subject가 있으면
그 subject가 관계를 소유한다.

수식의 점(`Fr.max`)과 줄바꿈은 canonical sentence 경계에서 보존한다. 줄 끝에 마침표가
없는 OCR 텍스트도 하나의 evidence span으로 처리하고, 식 내부의 점은 문장 종결자로
자르지 않는다. 다중 필수 fact를 가진 requirement에서는 다른 필수 fact와 정확히
일치하는 claim을 relation conflict로 소비하지 않아 fact 선언 순서가 판정을 바꾸지
않게 한다.

부정 극성은 predicate와 object 관계 구간에서만 판정한다. 예를 들어 “정적분석은
실행하지 않고 결함을 분석한다”의 `실행하지 않고`는 정적분석의 실행 방식이지
`분석한다`를 부정하는 표현이 아니다. `does_not_guarantee`처럼 부정 표면형 자체가
정상 canonical predicate인 경우에도 positive 관계로 정규화한다.

## 11. Logic fatal과 Difficulty ceiling

Logic fatal과 numeric cap은 같은 개념이 아니다.

- Logic fatal은 correctness / claim trust evidence다.
- Difficulty는 고득점 가능성과 recommended ceiling을 계산한다.
- 실제 numeric cap 적용 여부는 runtime mode와 final reconciler가 결정한다.

환경변수:

```text
DIFFICULTY_CEILING_MODE=warn | strict | off
```

`warn`은 cap 후보를 기록하지만 점수를 직접 변경하지 않는다. `strict`에서는 유효한 recommended cap이 실제 점수에 적용될 수 있다.

Telegram의 `cap 적용` 표현은 실제 numeric cap이 적용된 경우에만 사용한다.

## 12. 최종 score reconciliation과 persistence

최종 단계에서는 다음을 일치시킨다.

- A/B/C/D/E breakdown
- total score
- applied cap
- score range
- official pass / practical target 표시
- explicit requirement coverage
- verified defect 표시
- Telegram summary

최종 저장:

```text
final grade object
  → final decision consistency
  → grade.json
  → same object
  → Telegram formatter
```

### 12.1 최종 판정 일관성 계약

`verdict_consistency.py`는 오류 심각도와 최종 칭찬·Full Credit·strong·합격 표시의 충돌을 제거한다.

| 오류 상태 | Full Credit | strong | 합격 | 숫자 점수 |
|---|---|---|---|---|
| Fatal | 차단 | 차단 | 차단 | 유지 |
| Major 비치명 | 차단 | 차단 | 일률 차단하지 않음 | 유지 |
| Minor | 기존 판정 유지 | 기존 판정 유지 | 기존 판정 유지 | 유지 |

이 단계는 score reconciliation을 다시 수행하지 않는다. `total_score`와 layer score를 직접 변경하지 않는다.

`grade_output_summarizer.py`는 `passing_score_allowed`와 `strong_verdict_allowed`를 사용해 공식 합격선, 실전 목표선과 고득점 표시를 동기화한다. 따라서 저장 객체와 Telegram 출력은 같은 최종 판정 계약을 사용한다.

완료된 session은 다음 채점에서 재사용하지 않는다. 동일 초 session ID 충돌도 방지한다.

#### 공통 판정 경계와 실행 계약

이 절은 기술사 채점기의 공통 판정 경계를 정의하는 정본이다. 개별 Topic Pack과
문제 유형은 이 경계를 완화하거나 우회할 수 없다. 세부 작성·검증 절차는 연결된
실행 문서를 따르며, 동일한 계약 본문을 여러 문서에 복제하지 않는다.

##### 문제 요구 축과 답안 축

- 문제의 명시 요구와 요구 간 관계를 먼저 구조화한다.
- 답안이 모범답안과 다른 축을 선택해도 문제와 관련되고 내부적으로 일관되면
  구조·요구 해석·연결성의 제한된 점수를 인정한다.
- 축 일관성은 Fact 정확성이나 요구사항 100% 충족을 자동으로 의미하지 않는다.

##### Fact 증거 게이트

기술 Fact는 원자적 주장 단위로 판정한다.

- `SUPPORTED`: 검증 근거가 있으므로 Fact 가산 가능
- `UNSUPPORTED`: Fact 가산 금지, 자동 감점 금지
- `CONTRADICTED`: Fact 가산 금지, 오류 정책에 따라 감점 또는 상한 적용
- `NOT_APPLICABLE`: Fact 점수 대상 아님

Fact Anchor보다 강한 결론은 지원된 것으로 보지 않는다. “도움이 된다”를
“달성한다”로, “감소시킨다”를 “제거한다”로, “일부 검출한다”를 “전체
검증한다”로 확대하지 않는다.

##### 점수 항목 간 전파 제한

- 구조가 좋다는 이유로 Fact 정확성을 가산하지 않는다.
- 관련 용어를 언급했다는 이유로 verified coverage를 부여하지 않는다.
- 축이 일관된다는 이유로 요구사항을 100% 충족했다고 판정하지 않는다.
- 미검증 기술 주장을 기술사 판단이나 현장성 점수로 우회 가산하지 않는다.
- 연결성은 평가할 수 있으나 잘못된 핵심 전제를 중심으로 한 연결에는 높은
  점수를 주지 않는다.

##### 기술사 판단과 판정 정합성

- 기술사 판단은 검증된 전제, 조건, 대안, trade-off, 검증 방법과 수용 기준을
  근거로 평가한다.
- `strong` 판정은 핵심 요구별 검증된 Fact, 충분한 verified coverage, 핵심
  충돌 부재, 관련되고 일관된 답안 축을 모두 요구한다.
- 최종 점수, 등급, coverage, 총평과 보완 방향은 동일한 근거를 사용한다.
- 보완 방향은 문제 요구에서 가장 큰 미충족, 오류, 검증 공백 순으로 제시한다.

##### 일반화 우선 회귀 정책

- 개별 답안의 모든 틀린 문장을 규칙으로 추가하지 않는다.
- 공통 scoring gate, coverage gate, verdict gate의 실패를 먼저 확인한다.
- Topic 전용 규칙은 도메인 불변식 또는 반복 가능한 오개념일 때만 추가한다.
- 한 사례의 수정은 다른 Topic과 문제 유형에서도 같은 경계를 유지하는지
  회귀 검증한다.

##### Topic Pack과 generated 경계

- Source Topic Pack이 정본이다.
- 기존 Topic과 인접 Topic의 소유권·경계를 먼저 확인한다.
- generated 파일은 build 결과이며 직접 수정하지 않는다.
- Fact, fatal, model, importance와 README의 projection 관계를 유지한다.

##### 변경·검증·문서화 게이트

채점 계약 변경은 read-only inventory, owner 확정, 최소 수정, focused test,
`git diff --check`, clean-snapshot release validation, commit·push 분리,
post-push remote audit 순서를 따른다.

채점 철학, 점수 경계, 공통 gate, question type, Topic Pack schema,
generated projection 또는 release 절차가 바뀌면 코드·테스트와 함께 이 정본과
관련 실행 문서를 갱신한다.

##### 기계 판독 계약

- `QUESTION_AXIS_FIRST`
- `ANSWER_AXIS_ALLOWED`
- `AXIS_CONSISTENCY_EARNS_LIMITED_CREDIT`
- `AXIS_CREDIT_DOES_NOT_IMPLY_FACT_CREDIT`
- `MENTION_IS_NOT_VERIFIED_COVERAGE`
- `NO_SUPPORT_NO_POSITIVE_FACT_CREDIT`
- `UNSUPPORTED_IS_NOT_AUTOMATICALLY_WRONG`
- `CONTRADICTION_ONLY_TRIGGERS_ERROR_PENALTY`
- `ENGINEERING_CREDIT_REQUIRES_TRUSTED_PREMISES`
- `STRONG_REQUIRES_FACT_SUPPORT_AND_AXIS_COHERENCE`
- `GENERALIZED_FIX_BEFORE_CASE_SPECIFIC_RULE`
- `SOURCE_FIRST_GENERATED_BY_BUILD_ONLY`
- `DOCUMENTATION_CHANGES_WITH_CONTRACT`

## 13. Topic Pack과 runtime bank

Topic Pack source:

```text
rubrics/topic_packs/<topic_id>/
```

Generated runtime bank:

```text
rubrics/generated/
```

기본 `RUBRIC_BANK_MODE`는 `generated`다. Legacy bank는 호환과 비교 용도로 유지한다.

Topic Pack 개수와 inventory는 `rubrics/generated/topic_pack_manifest.generated.json`을 기준으로 확인한다.

## 14. 검증 경계

기본 순서:

```text
py_compile
  → focused regression
  → git diff --check
  → validate-all / release validation
  → 필요한 경우에만 container smoke
```

Committed regression은 개발자 로컬 `data/sessions/...` 파일에 의존하지 않는다. 필요한 입력은 `scripts/fixtures/`에 tracked fixture로 둔다.

Container smoke는 LLM integration, container-only dependency, hostname, mount, environment 또는 deployment/runtime 차이가 실제로 있는 변경에 한정한다.

## 15. 주요 runtime owner

| 파일 | 역할 |
|---|---|
| `bot.py` | Telegram 입력, 원문·정규화문 증적, session, 최종 persistence와 formatter boundary |
| `grade_submission_normalizer.py` | topic-neutral 제출문 정규화와 정규화 증적 |
| `grading_agents.py` | semantic grading orchestration과 공통 정규화 경계 |
| `grading_identity.py` | 문제·제출 정규화와 재현성 identity |
| `question_type_router.py` | question-only deterministic lens |
| `question_type_coverage_adapter.py` | coverage 정규화 |
| `explicit_requirement_cap.py` | 실제 핵심 `missing` hard cap |
| `verified_defect_reconciliation.py` | verified defect와 coverage 동기화 |
| `layer_evidence_guard.py` | single-owner evidence 제한 |
| `logic_check_evaluator.py` | Logic Check 병합 |
| `difficulty_score_ceiling.py` | recommended ceiling과 strict 적용 |
| `grade_score_reconciler.py` | 최종 점수·cap·score range 정합성 |
| `verdict_consistency.py` | Fatal·Major·Minor 최종 판정 일관성과 숫자 점수 보존 |
| `grade_output_summarizer.py` | Telegram 요약, pass·strong 표시 동기화와 deterministic fallback |
| `rubric_bank_paths.py` | legacy/generated runtime bank 선택 |

## 16. 키워드 제시·설명 분리 근거 계층 (Diagnostic & Supporting Evidence)

기존 A3/B6/C8/D6/E2(25점) 점수 체계와 `deterministic_score_engine.py`의 점수 소유권을 유지한 채, Topic Pack `fact_anchor.json`의 기존 필드(`core_terms`, `keywords`, `statement`, `accepted_explanations`, `rejected_explanations`)를 재활용해 키워드 **제시(Mention)**와 **설명(Explanation)**을 분리 평가한다.

- **평가 모듈:** `grading/evidence/keyword_explanation_evaluator.py` (`score_effect: "none"`, `authority: "diagnostic_only"`)
- **근거 연결:** `fact_anchor_evidence_adapter.py` → `deterministic_primary_grader.py` → `evaluation_ledger.py` (`keyword_explanation_diagnostic`) → `deterministic_score_evidence.py` (`keyword_supporting_evidence`) → `grade_output_summarizer.py` (`[키워드 제시·설명 진단]`)
- **소유권 및 중복 감점 방지:** `layer_evidence_guard.py`의 `one_issue_one_owner` 원칙에 따라 키워드 제시·누락은 B, 정의·원리 정확성 및 오개념은 C, 구조 배치는 A, 현장 판단은 D, 개념 간 연결은 E가 각자 고유 책임만 참조한다.
