# Grading Architecture

`prof_eng_answer`의 현재 채점 파이프라인, 점수 소유권, 핵심 계약과 런타임 모듈을 요약한다.

관련 상세 문서: [정성 D/E 계약](qualitative_de_shadow.md), [LLM Provider](llm_provider.md), [Question Type](question_type_taxonomy.md), [Difficulty·Ceiling](difficulty_and_selection_strategy.md), [Topic Pack 구조](topic_pack_architecture.md).

## 1. A/B/C/D/E 25점 구조

Source of truth: `rubrics/scoring_model/default.json`, `grading/scoring/deterministic_score_engine.py`

| Layer | 이름 | 배점 | 점수 근거 및 소유권 |
|---|---|---:|---|
| A | 문제 진입·답안 구조 | 3 | 답안 구조·목차·전개 cue |
| B | 문제 요구 해석·완전성 | 6 | 결정론적 요구사항 coverage·완전성 |
| C | 유형별 Fact 기반 내용 설명 | 8 | 요구사항 정확성 상태(`SATISFIED`/`PARTIAL`/`WRONG`/`MISSING`)와 중요도 |
| D | 현장 적용·설계 판단·제언 | 6 | 결정론적 판단 cue(`deterministic_score_evidence.py`) + 기본 D 의도 기반 LLM 보정(`d_intent_evaluator.py`) 또는 선택적 Argon D/E 제안 |
| E | 연결성·면접 방어 가능성 | 2 | 결정론적 연결 cue + 선택적 Argon D/E 제안 |
| **합계** | | **25** | 공식 합격선 15 / 실전 목표선 17 / 고득점 기준 20 |

- **점수 소유권**: A/B/C, 요구 상태, `WRONG`/Fatal 판정, numeric ceiling과 최종 판정은 결정론적 엔진과 프로그램 규칙이 소유한다. LLM은 A/B/C·Fatal·최종 판정을 변경하지 못한다.
- **자동 고득점 경계**: 분량 심화 자격 미달 시 18.5점 상한, 일반 자동 evidence 최고점은 24점으로 제한하며 `deterministic_score_engine.py`가 단일 소유한다.

## 2. Runtime 파이프라인

```text
Telegram /grade (bot.py)
  → 원문 보존·제출 정규화 (grading/scoring/grade_submission_normalizer.py)
  → 문제문 기반 Topic routing & Question Type lens (grading/routing/)
  → Canonical claim·Fact anchor·Logic check evidence 추출 (grading/evidence/)
  → 결정론적 요구 상태 평가 (SATISFIED / PARTIAL / WRONG / MISSING)
  → 결정론적 A/B/C/D/E 산정 + 키워드 제시·설명 진단(score_effect=none)
  → 정성 보정:
      · 기본: 문제 의도 기반 D-only LLM 평가 (grading/qualitative/d_intent_evaluator.py)
      · 선택: QUALITATIVE_DE_MODE=argon 시 D/E 함께 평가 (grading/qualitative/de_shadow.py)
      · ※ API 키 미설정·인증 오류(LLM_API_KEY_ERROR) 시 채점을 중단하고 사용자에게 안내
  → 보수적 판단 가드레일 (grading/scoring/judgment_guardrails.py: 예) 자가진단만으로 SIL 충족 주장 차단)
  → FinalGradingDecision SSOT 통합 (grading/scoring/final_grading_decision.py)
  → score reconciliation · verdict consistency · canonical evaluation ledger
  → grade.json 저장 · 동일 객체로 Telegram 출력 (grading/scoring/grade_output_summarizer.py)
```

### 제출문 정규화 계약
`grading/scoring/grade_submission_normalizer.py`는 Telegram timestamp, speaker prefix, bot 응답 블록, 중첩 `/grade`/`/cancel`, 종료 표식 `끝`, zero-width 문자, 과도한 공백을 idempotent하게 제거하되 기술 문장·수식·단위는 재작성하지 않는다. `bot.py`는 `input.raw.txt`, `input.txt`, `input.normalized.txt`, `submission_normalization.json`을 세션에 보존한다.

## 3. Question Type과 Coverage 상태

- **Active Question Type (4종)**: `PRINCIPLE_INTERPRETATION`, `DIAGNOSIS_ACTION`, `COMPARE_SELECTION`, `IMPLEMENTATION_EVALUATION`.
- **Question-only lens**: 최종 유형은 문제문만 사용해 결정한다(`question_contract.json` → `question_type.id` 우선, 호환 경로만 `grading/routing/question_type_router.py`).
- **Coverage 상태**: `present`(충분·정확), `partial`(불충분), `incorrect`(핵심 Fact 오류), `missing`(미응답). `incorrect`는 정확성 문제, `missing`은 완전성 문제로 분리하며 서로 치환하지 않는다.
- **명시적 요구 hard cap (`grading/scoring/explicit_requirement_cap.py`)**: `coverage_source=semantic_grader`, `source=question_text`, `extraction_confidence=high`, `is_core=true`, 상태 `missing`을 모두 만족할 때만 적용한다(`partial`/`incorrect` 제외).
  - 핵심 누락 1개: B ≤ 3.5, 총점 ≤ 17.0 / 2개 이상: B ≤ 2.0, 총점 ≤ 14.0 / 전체: B ≤ 1.5, 총점 ≤ 12.5.

## 4. Evidence·Ontology·Domain Policy

- **Canonical claim & Requirement evaluation**: `grading/evidence/canonical_claim_extractor.py`가 `(subject, predicate, object, condition, polarity, source_span, extractor)` 근거만 추출하고, `grading/scoring/deterministic_requirement_evaluator.py`가 Topic contract·engineering ontology와 대조해 `SATISFIED`/`PARTIAL`/`WRONG`/`MISSING`을 결정한다. 부정·인용·정정 문맥(`asserted`/`quoted`/`rejected`/`corrected`)을 구분해 최종 채택 주장만 반영한다.
- **Fact Anchor & Domain Policies**: `grading/evidence/fact_anchor_evidence_adapter.py`가 Topic Pack Fact Anchor 근거를 평가하며, 도메인별 경계·관계 규칙은 `grading/evidence/fact_anchor_domain_policies.py` 및 전용 정책 모듈(예: `magnetostrictive_anchor_policy.py`)로 분리한다. Fact Anchor 채점 적격성은 exclusion overlay(`fact_anchor_scoring_exclusions.py`, [적격성 정책](fact_anchor_eligibility_policy.md))로 제어한다.
- **Logic Check**: `grading/evidence/logic_check_evaluator.py`(보조 모듈: `logic_check_text.py`, `logic_check_second_order.py`, `logic_check_score_policy.py`)가 핵심 이론 충돌과 fatal/warn을 판정한다.
- **키워드 제시·설명 분리 진단 (`grading/evidence/keyword_explanation_evaluator.py`)**: 기존 25점 점수 소유권을 유지한 채(`score_effect="none"`, `authority="diagnostic_only"`) Fact Anchor의 `core_terms`/`keywords`/`statement`/`accepted_explanations`/`rejected_explanations`로 키워드 제시(Mention)와 설명(Explanation)을 분리 진단해 ledger와 Telegram `[키워드 제시·설명 진단]`에 투영한다.

## 5. Single-Owner·Ledger·Final Decision SSOT

- **Single-owner score policy (`grading/evidence/layer_evidence_guard.py`)**: 동일 오류를 여러 layer에서 중복 감점하지 않는다(B=완전성, C=사실 정확성, D=독립적 현장 판단, E=연결성). 중복 표현되는 공학 요구는 `score_group_id` 단위로 1회만 점수화한다(`WRONG > SATISFIED > PARTIAL > MISSING`).
- **Canonical evaluation ledger (`grading/scoring/evaluation_ledger.py`)**: 원자 요구별 최종 상태의 단일 원장(점수 직접 변경 없음). `grading/scoring/evidence_calibration.py`는 원장 근거로 confidence와 `strong` 허용 여부를 보정한다.
- **FinalGradingDecision SSOT (`grading/scoring/final_grading_decision.py`)**: `fatal`/`core_error`/`major` 심각도 분류, 활성 numeric upper cap, score range, 합격/실전 목표선 플래그를 단일 계약으로 통합해 `grade_score_reconciler.py`, `verdict_consistency.py`, `evaluation_ledger.py`, `grade_output_summarizer.py` 간 불일치를 방지한다.
- **최종 판정 일관성 (`grading/scoring/verdict_consistency.py`)**:
  - `Fatal`/`core_error`: Full Credit·`strong`·합격 표시 차단 (숫자 점수 유지)
  - `Major` 비치명: Full Credit·`strong` 차단 (합격 일률 차단 안 함, 숫자 점수 유지)
  - `Minor`: 기존 판정 유지
- **Difficulty ceiling (`grading/scoring/difficulty_score_ceiling.py`)**: `DIFFICULTY_CEILING_MODE=warn | strict | off`. 실제 numeric cap이 적용된 경우에만 Telegram에 `cap 적용`을 표시한다.

## 6. 공통 판정 경계 (정본 계약)

개별 Topic Pack이나 문제 유형은 아래 경계를 완화·우회할 수 없다.

- **축 분리**: 문제 요구 축을 우선하며, 일관된 답안 축은 구조·연결성의 제한된 점수만 인정한다(Fact 정확성·100% 충족 자동 부여 금지).
- **Fact 증거 게이트**: `SUPPORTED`(가산 가능), `UNSUPPORTED`(가산·자동 감점 금지), `CONTRADICTED`(가산 금지, 오류 정책 적용), `NOT_APPLICABLE`. 근거보다 강한 확대 결론을 지원된 것으로 보지 않는다.
- **전파 제한**: 구조·용어 언급·미검증 주장을 Fact 정확성이나 현장 판단 점수로 우회 가산하지 않는다.
- **일반화 우선**: 공통 scoring/coverage/verdict gate를 먼저 점검하고, Topic 전용 규칙은 도메인 불변식이나 반복 오개념일 때만 추가한다.
- **Source-first**: `rubrics/topic_packs/<topic_id>/`가 정본이며 `rubrics/generated/`는 build 산출물(직접 수정 금지)이다.

기계 판독 계약 식별자:
`QUESTION_AXIS_FIRST`, `ANSWER_AXIS_ALLOWED`, `AXIS_CONSISTENCY_EARNS_LIMITED_CREDIT`, `AXIS_CREDIT_DOES_NOT_IMPLY_FACT_CREDIT`, `MENTION_IS_NOT_VERIFIED_COVERAGE`, `NO_SUPPORT_NO_POSITIVE_FACT_CREDIT`, `UNSUPPORTED_IS_NOT_AUTOMATICALLY_WRONG`, `CONTRADICTION_ONLY_TRIGGERS_ERROR_PENALTY`, `ENGINEERING_CREDIT_REQUIRES_TRUSTED_PREMISES`, `STRONG_REQUIRES_FACT_SUPPORT_AND_AXIS_COHERENCE`, `GENERALIZED_FIX_BEFORE_CASE_SPECIFIC_RULE`, `SOURCE_FIRST_GENERATED_BY_BUILD_ONLY`, `DOCUMENTATION_CHANGES_WITH_CONTRACT`.

## 7. 주요 Runtime Owner

| 모듈 | 역할 |
|---|---|
| `bot.py` | Telegram `/grade`·`/review`·`/provider`, 원문/정규화 증적, API 키 오류 안내, 최종 저장·출력 경계 |
| `grading_agents.py` | 채점 orchestration 및 공통 정규화 경계 |
| `grading/scoring/deterministic_primary_grader.py` | 결정론적 A/B/C/D/E 평가, D-intent/Argon 정성 보정 연결, API 키 오류 중단 |
| `grading/scoring/deterministic_score_engine.py` | A/B/C/D/E 배점, layer 상한, 자동 고득점 경계(18.5/24/25) |
| `grading/scoring/final_grading_decision.py` | 심각도·cap·score range·합격 표시의 단일 SSOT |
| `grading/scoring/grade_score_reconciler.py`, `verdict_consistency.py`, `grade_output_summarizer.py`, `telegram_formatter.py` | 최종 점수 정합성, 판정 일관성, Telegram 요약·포맷 출력 |
| `grading/scoring/evaluation_ledger.py`, `evidence_calibration.py`, `judgment_guardrails.py` | 원자 요구 원장, confidence 보정, 보수적 판단 가드레일 |
| `grading/evidence/fact_anchor_evidence_adapter.py`, `fact_anchor_domain_policies.py` | Fact Anchor 평가 및 도메인별 경계 정책 |
| `grading/evidence/canonical_claim_extractor.py`, `logic_check_evaluator.py`, `keyword_explanation_evaluator.py` | Canonical claim 추출, Logic Check, 키워드 제시·설명 진단 |
| `grading/qualitative/d_intent_evaluator.py`, `de_shadow.py` | 기본 D-only 의도 기반 보정 및 선택적 Argon D/E 제안·검증 |
| `grading/routing/deterministic_topic_router.py`, `question_type_router.py`, `question_demand_contract.py` | 문제문 기반 Topic routing, Question Type lens, 요구축 계약 |
| `grading/rubrics/rubric_bank_paths.py` | `RUBRIC_BANK_MODE=generated` 기준 runtime bank 경로 선택 |

## 12.1 최종 판정 일관성 계약

- `FinalGradingDecision` 및 `verdict_consistency.py`는 A/B/C/D/E 수치 점수를 재작성하지 않으면서 최종 판정 문구와 권장 등급 정합성을 강제한다.

### 공통 판정 경계와 실행 계약

- 답안이 모범답안과 다른 축을 선택해도 문제 요구 축을 충족하고 검증된 근거에 기반하면 일관된 답안 축 자체를 부당 감점하지 않는다. 단, 축 일관성은 Fact 정확성이나 요구사항 100% 충족을 자동으로 의미하지 않는다.
- Fact 증거 게이트에서 `UNSUPPORTED`: Fact 가산 금지, 자동 감점 금지 원칙을 유지하며, 미검증 기술 주장을 기술사 판단이나 현장성 점수로 우회 가산하지 않는다.
- `strong` 판정은 핵심 요구별 검증된 Fact 충족과 논리적 축 일관성을 함께 충족할 때만 허용된다.
- 일반화된 채점 경계와 도메인 불변식을 우선하며, 개별 답안의 모든 틀린 문장을 규칙으로 추가하지 않는다.
- `rubrics/topic_packs/<topic_id>/`가 정본이며 generated 파일은 build 결과이며 직접 수정하지 않는다.
