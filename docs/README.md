# Documentation Index

`prof_eng_answer`의 핵심 설계·정책·운영 문서 안내입니다. 프로젝트 개요와 빠른 실행은 루트 [`README.md`](../README.md)를 참고하세요.

세부 동작이 문서와 충돌할 때는 **현재 runtime code → Topic Pack source JSON → generated manifest/bank → 회귀 테스트 → 문서** 순으로 우선합니다.

## 1. 문서 경계

| 위치 | 책임 |
|---|---|
| 루트 [`README.md`](../README.md) | 프로젝트 개요, 전체 흐름, 수험생 명령어, 빠른 실행 |
| `docs/README.md` | 핵심 문서 인덱스 및 현재 런타임 계약 요약 |
| `docs/*.md` | 주제별 아키텍처, 채점 계약, 작성·운영 매뉴얼 |
| `docs/topic_sheets/` | Topic Pack JSON 작성 전 사람 검토용 Markdown |
| `docs/archive/` | 과거 설계·이력 참고 (현재 기준 문서와 반드시 대조) |

## 2. 핵심 문서 안내

### 채점 아키텍처·정책
| 문서 | 설명 |
|---|---|
| [`grading_architecture.md`](grading_architecture.md) | A/B/C/D/E 25점 구조, 결정론적 파이프라인, Single-owner, `FinalGradingDecision` SSOT, 키워드 제시·설명 진단 |
| [`qualitative_de_shadow.md`](qualitative_de_shadow.md) | 기본 D-only 의도 평가, 선택적 `QUALITATIVE_DE_MODE=argon` D/E 평가, API 키 오류 중단 및 SIL 가드레일 |
| [`question_type_taxonomy.md`](question_type_taxonomy.md) | Active Question Type 4종, question-only lens, coverage 상태(`present`/`partial`/`incorrect`/`missing`) |
| [`difficulty_and_selection_strategy.md`](difficulty_and_selection_strategy.md) | Difficulty Profile, `THEORY_CORE`, recommended ceiling 및 strict 적용 |
| [`llm_provider.md`](llm_provider.md) | Gemini·CLOVA·Ollama 구성, `/provider` 명령, 환경변수 및 오류 처리 |
| [`cross_topic_question_contract.md`](cross_topic_question_contract.md) | 교차 Topic 비교문항 요구축 및 결정론적 근거 계약 |
| [`grading_integrity_drift_runbook.md`](grading_integrity_drift_runbook.md) | 의미 drift 기준선 점검 및 회귀 대응 절차 |

### 시스템·학습·Topic Pack
| 문서 | 설명 |
|---|---|
| [`system_architecture.md`](system_architecture.md) | 채점 경로와 WordPress·Master/View·복습 경로의 연결 및 권한 분리 |
| [`answer_review_loop_policy.md`](answer_review_loop_policy.md) | 문제 출제 → 답안 작성 → `/grade` → 모범답안 → `/review` 반복 학습 정책 |
| [`topic_pack_architecture.md`](topic_pack_architecture.md) | Topic Pack source, generated bank 6개, 현재 inventory 및 경계 규칙 |
| [`topic_pack_workflow.md`](topic_pack_workflow.md) | Topic Sheet → source 작성 → 검증 → generated rebuild → release 검증 절차 |
| [`rubric_authoring_guide.md`](rubric_authoring_guide.md) | Fact Anchor, Model Answer, Logic Check, Topic Importance 작성 기준 |
| [`logic_check_profiles_readme.md`](logic_check_profiles_readme.md) | Logic Check 규칙·프로필 및 verifier 운영 기준 |
| [`fact_anchor_eligibility_policy.md`](fact_anchor_eligibility_policy.md) | Fact Anchor 채점 적격성 및 exclusion overlay 정책 |
| [`learning_layer.md`](learning_layer.md), [`master_view_architecture.md`](master_view_architecture.md) | Master Topic Pack, 세 View(Grading/Training/Diagnosis)와 학습 이력 계약 |

### 운영·배포·로드맵
| 문서 | 설명 |
|---|---|
| [`operations_mode_handover_20261231.md`](operations_mode_handover_20261231.md) | 운영 모드 전환 기준선, 일상 `/grade`·`/review` 루프, 보류 백로그 및 상태 구분 |
| [`operation_runbook.md`](operation_runbook.md) | Bot 점검·재시작·polling 확인, offline pytest 배포 절차, 과거 답안 재채점, 장애 대응 |
| [`docker_compose_usage.md`](docker_compose_usage.md) | Docker Compose 서비스, 마운트, 네트워크 및 실행 명령 |
| [`validation_api_cost_policy.md`](validation_api_cost_policy.md) | 채점 API와 검증 API 분리 및 유료 호출 한도 정책 |
| [`development_roadmap.md`](development_roadmap.md), [`grading_quality_roadmap.md`](grading_quality_roadmap.md) | 개발 단계, 품질 관리 및 장기 로드맵 |

## 3. 현재 Runtime 계약 요약

| 항목 | 현재 계약 | Source of truth |
|---|---|---|
| 배점 체계 | A3 / B6 / C8 / D6 / E2 (총 25점) | `rubrics/scoring_model/default.json` |
| Active Question Type | 4종 (문제문 기반 결정론 lens) | `rubrics/question_types/default.json`, `grading/routing/question_type_router.py` |
| Topic Pack / Bank | **123개** Topic Pack, generated bank 6개 (`RUBRIC_BANK_MODE=generated`) | `rubrics/generated/topic_pack_manifest.generated.json`, `grading/rubrics/rubric_bank_paths.py` |
| 결정론적 Primary | A/B/C, 요구 상태, `WRONG`/Fatal, 상한·최종 판정 소유 | `grading/scoring/deterministic_primary_grader.py`, `deterministic_score_engine.py` |
| 정성 보정 | 기본 D-only 의도 평가(`d_intent_evaluator.py`), 선택 `QUALITATIVE_DE_MODE=argon`(`de_shadow.py`) | `grading/qualitative/` |
| API 키 오류 처리 | API 키 미설정·인증 오류 시 채점 중단 및 Telegram 안내 | `grading/scoring/deterministic_primary_grader.py`, `bot.py` |
| 판단 가드레일 | 자가진단만으로 SIL 충족 주장 등 미근거 과장 차단 | `grading/scoring/judgment_guardrails.py` |
| 도메인 Anchor 정책 | Fact Anchor 도메인별 경계·오개념 규칙 분리(예: Magnetostrictive) | `grading/evidence/fact_anchor_domain_policies.py`, `magnetostrictive_anchor_policy.py` |
| 최종 판정 SSOT | 심각도(`fatal`/`core_error`/`major`), cap, score range, 합격 표시 단일화 | `grading/scoring/final_grading_decision.py`, `verdict_consistency.py`, `grade_output_summarizer.py` |
| 키워드 진단 | 키워드 제시(Mention)와 설명(Explanation) 분리 진단 (`score_effect=none`) | `grading/evidence/keyword_explanation_evaluator.py` |
| 제출 정규화 | topic-neutral·idempotent 정규화 및 원문 증적 보존 | `grading/scoring/grade_submission_normalizer.py`, `bot.py` |
| Runtime provenance | process-stable 실행 증적(`runtime_grading_provenance_v1`) | `grading/scoring/runtime_grading_provenance.py` |
