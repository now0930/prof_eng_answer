# Qualitative D / D·E Evaluation Contract

`GRADING_DIRECTION_CONTRACT.md`에 따라 LLM의 정성 평가 권한을 D 또는 D/E 범위로 제한한다. A/B/C 점수, 요구 상태, `WRONG`/Fatal 판정, numeric ceiling과 최종 판정은 결정론적 엔진과 프로그램 규칙이 소유한다.

## 1. 두 가지 정성 경로

| 경로 | 모듈 | 활성화 조건 | 대체 대상 |
|---|---|---|---|
| **D-only 의도 기반 평가 (기본)** | `grading/qualitative/d_intent_evaluator.py` | LLM provider 키(`GEMINI_API_KEY` 또는 `CLOVA_API_KEY`)가 구성된 환경에서 `QUALITATIVE_DE_MODE`와 무관하게 기본 동작 (`QUALITATIVE_D_INTENT_MODE=off` 또는 `QUALITATIVE_D_INTENT_AUTO=0`으로 비활성화) | D (0–6) |
| **D/E Argon 어댑터 (선택)** | `grading/qualitative/de_shadow.py` | `QUALITATIVE_DE_MODE=argon` 명시 시 활성화 (기본 `off`) | D (0–6) + E (0–2) |

- **API 키 미설정·인증 오류 중단**: LLM 호출이 필요한 경로에서 API 키가 없거나 인증 오류(`LLM_API_KEY_ERROR`)가 발생하면 조용히 0점/폴백으로 넘기지 않고 `failure_stage="llm_api_key_error"`로 채점을 중단하고 Telegram 사용자에게 키 확인을 안내한다.
- **검증 실패 폴백**: 스키마 오류, 근거 인용 불일치 등 제안 검증이 실패하면 상태를 `FALLBACK`으로 기록하고 결정론적 D(또는 D/E) 점수를 유지한다.
- **보수적 판단 가드레일 (`grading/scoring/judgment_guardrails.py`)**: 자가진단(self-diagnosis)만으로 SIL 충족을 주장하는 등 독립 근거(PFD/PFH, HFT, SFF, proof test, IEC 61508/61511 등)가 없는 과장 주장은 D 가점 근거에서 차단한다.

## 2. D/E Shadow 입력과 출력 계약 (`de_shadow.py`)

`evaluate_qualitative_de(question, answer, abc_result, topic_context, llm_call=None, model_metadata=None)`는 확정된 결정론적 A/B/C 결과, 요구사항 행, owner Topic ID(`project_deterministic_shadow_input`으로 범위 제한; 무관한 router 후보는 제외)를 입력받는다. 답안 본문은 untrusted data이며 LLM 응답은 proposal일 뿐이다.

- **항목 배점**: D1(기술 선택, 0–2), D2(근거·조건, 0–2), D3(대안·한계·trade-off, 0–2), E1(기술 후속 질문, 0–1), E2(답안 근거 기반 방어 가능성, 0–1).
- **면접 후속 질문(최대 3개)**: 안정 ID, 원문 인용 span, Topic ID, 질문, 사유, 기대 설명 요소를 포함하며 Master Fact가 아닌 복습 후보로 남는다.
- **상태 의미**:
  - `SHADOW_VALIDATED`: 구조 및 literal-span 검증 통과. `semantic_truth_verified=false`를 유지하며 기술적 참을 자동 증명하지 않는다.
  - `UNEVALUATED` / `FALLBACK`: provider 부재 또는 검증 실패 시 결정론적 D/E 점수를 유지한다.
- **합성 교정 예시 (`grading/qualitative/prompt_examples.py`)**: 4개의 topic-neutral 합성 예시로 척도를 보정하며, 예시 버전이 요청 해시에 포함된다.

## 3. Provider 선택

`QUALITATIVE_DE_MODE=argon` 실행 시 Telegram `/provider` 선택이 전달된다.

- `/provider clova`: CLOVA Studio (`CLOVA_API_KEY`, `CLOVA_MODEL`)
- `/provider gemini`: Gemini 4 Argon
- `/provider auto`: D/E 경로는 Gemini 4 Argon 사용 (`auto`의 CLOVA fallback은 별도 semantic 경로 전용)

D-only 의도 평가는 `QUALITATIVE_D_INTENT_PROVIDER` 미지정 시 구성된 키(`GEMINI_API_KEY` → `CLOVA_API_KEY`)를 사용한다. 선택 provider와 모델은 비공개 grade artifact에 기록된다.

## 4. 프로그램 검증과 저장 경계

Validator는 다음을 거부한다: 배점 초과, 미승인 Topic ID, 원문 인용/offset 변조, `WRONG` span과 겹치는 긍정 근거, 결정론적 지원 근거 없는 긍정 인용, 중복 긍정 근거, 스키마 오류, A/B/C 또는 총점 변경 시도.

- **비공개 저장 (`shadow_storage.py`)**: 명시적 비공개 경로에만 `0600` 권한으로 저장하며, learning/diagnosis projection은 `candidate`/`score_effect=none`으로 Master Topic Pack이나 복습 이력을 자동 수정하지 않는다.
- **반복성 점검 (`scripts/run_qualitative_de_repeatability.py`)**: 공개 추적 calibration fixture 대상으로 실행하며 답안 원문은 stdout에 출력하지 않는다. provider 없는 dry-run은 `INCOMPLETE`(exit 2)를 반환한다.

```bash
OLLAMA_URL=http://ollama:11434 OLLAMA_MODEL=<installed-model> \
  python3 -B scripts/run_qualitative_de_repeatability.py \
  --case-id qtype_qg-cs-high-01 --provider ollama --runs 3
```
