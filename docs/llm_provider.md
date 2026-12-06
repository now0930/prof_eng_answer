# LLM Provider

`prof_eng_answer`의 LLM provider 구성, 환경변수, Telegram 명령과 오류 처리 경계를 요약한다. 점수 소유권은 [채점 아키텍처](grading_architecture.md)와 [정성 D/E 계약](qualitative_de_shadow.md)을 따른다.

## 1. Provider 역할

| 구성 | 역할 |
|---|---|
| Python 결정론 엔진 | A/B/C 점수, 요구 상태, `WRONG`/Fatal, ceiling, 최종 판정 소유 |
| Gemini (`GEMINI_API_KEY`) | 기본 D 의도 기반 정성 평가, 선택적 Argon D/E 평가, semantic 보조 경로의 primary |
| Naver CLOVA (`CLOVA_API_KEY`) | D 의도 평가 / Argon D/E 선택 시 또는 semantic fallback provider |
| Ollama (`OLLAMA_URL`) | 로컬 보조 분석 및 반복성 테스트(`--provider ollama`) |

기본 라우팅 설정:
```text
LLM_PROVIDER=auto
LLM_PRIMARY=gemini
LLM_FALLBACK=clova
```

## 2. Telegram `/provider` 명령

| 명령 | 동작 |
|---|---|
| `/provider` | 현재 chat의 provider 설정 확인 |
| `/provider auto` | semantic 경로는 primary 우선 후 fallback; Argon D/E 경로는 Gemini 4 Argon 사용 |
| `/provider gemini` | Gemini 지정 |
| `/provider clova` | CLOVA Studio 지정 |
| `/provider reset` | 기본값으로 초기화 |

## 3. 주요 환경변수

| 변수 | 설명 |
|---|---|
| `GEMINI_API_KEY`, `GEMINI_MODEL` | Gemini API 키 및 모델명 |
| `CLOVA_API_KEY`, `CLOVA_MODEL`, `CLOVA_HOST`, `CLOVA_ENDPOINT` | Naver CLOVA API 키 및 endpoint 설정 |
| `LLM_PROVIDER`, `LLM_PRIMARY`, `LLM_FALLBACK` | provider 라우팅(`auto`/`gemini`/`clova`) |
| `QUALITATIVE_D_INTENT_MODE`, `QUALITATIVE_D_INTENT_AUTO`, `QUALITATIVE_D_INTENT_PROVIDER` | 기본 D-only 의도 기반 LLM 평가 제어 (`off`/`0`으로 비활성화) |
| `QUALITATIVE_DE_MODE` | `off`(기본) 또는 `argon`(D/E 함께 평가) |
| `OLLAMA_URL`, `OLLAMA_MODEL` | 로컬 Ollama 연결 정보 |

민감 정보는 `.env`에만 두고 Git에 커밋하지 않는다.

## 4. API 키 오류 중단과 JSON 복구

- **API 키 미설정·인증 오류 중단**: LLM 호출이 필요한 정성 경로에서 API 키가 없거나 인증 오류(`LLM_API_KEY_ERROR`)가 발생하면 `failure_stage="llm_api_key_error"`로 채점을 중단하고, `bot.py`가 Telegram 사용자에게 `GEMINI_API_KEY` 또는 `CLOVA_API_KEY` 확인을 안내한다.
- **JSON 파싱 복구**: code fence, 앞뒤 설명문, 닫는 괄호 누락, LaTeX backslash 등이 섞인 응답은 파서에서 복구를 시도하며, 제안 검증 실패 시 결정론적 D(또는 D/E) 점수로 폴백한다.

## 5. 관련 파일

| 파일 | 역할 |
|---|---|
| `bot.py` | `/provider` 명령, API 키 오류 안내, Telegram 출력 |
| `grading/providers/settings.py`, `router.py`, `sampling.py` | chat별 provider 설정, 라우팅, 요청 파라미터 계약 |
| `grading/providers/gemini.py`, `clova.py` | Gemini / CLOVA semantic 호출 |
| `grading/qualitative/provider_transport.py`, `d_intent_evaluator.py`, `de_shadow.py` | D-only 의도 평가 및 Argon D/E provider transport·검증 |
| `grading_agents.py` | provider 결과를 채점 파이프라인에 결합 |
