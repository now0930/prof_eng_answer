# prof_eng_answer

산업계측제어기술사 논술 답안을 Telegram으로 받아 **A/B/C/D/E 25점 체계**로 채점하고, 확정된 결과를 복습·학습으로 연결하는 프로젝트입니다.

## 큰 흐름

```text
문제 출제 → 수험생 독립 답안 작성 → Telegram /grade
  ├─ A/B/C: Topic Pack + Engineering Ontology 기반 결정론적 평가
  ├─ D/E:   기본 D 의도 기반 LLM 정성 보정 (QUALITATIVE_DE_MODE=argon 시 D/E 함께 평가)
  │         ※ API 키 미설정·인증 오류 시 채점을 중단하고 사용자에게 안내
  └─ 확정 결과 저장·출력 → /review 복습 루프 (개인 답안·이력은 비공개 로컬 저장)
```

- **점수 소유권**: A/B/C, Fatal/WRONG 판정, 상한(ceiling)과 최종 판정은 결정론적 엔진과 프로그램 규칙이 소유합니다.
- **학습·채점 분리**: 복습용 모범답안과 WordPress 학습 자료는 확정 점수나 채점용 Topic Pack을 직접 변경하지 않습니다.

## 수험생 명령어

| 명령 | 설명 |
|---|---|
| `/grade` | `문제:`와 `답안:`을 제출해 채점 결과와 진단을 받습니다. |
| `/review <topic_id 또는 주제명>` | 해당 주제의 학습자료·이전 피드백을 확인합니다. |
| `/review done <topic_id>` | 복습 완료를 기록합니다. |

## 빠른 실행

```bash
cp .env.example .env
# .env에 Telegram 토큰과 LLM API 키(GEMINI_API_KEY 또는 CLOVA_API_KEY) 입력
python3 bot.py
```

기본 검증:

```bash
VALIDATION_LIVE_API=0 pytest -q
python3 -B scripts/rubric_manager.py validate-all
python3 -B scripts/check_generated_rubrics_freshness.py
```

## 핵심 디렉터리

| 경로 | 역할 |
|---|---|
| `bot.py`, `grading_agents.py`, `grading/` | Telegram 연동, 결정론적 A/B/C 및 정성 D/E 채점 엔진 |
| `rubrics/topic_packs/` | 승인·검증 대상인 canonical 채점용 Topic Pack 원본 (`add-topic` · `approve-topic`) |
| `rubrics/generated/` | 공식 builder(`scripts/rubric_manager.py`)가 생성한 운영 bank (직접 수정 금지) |
| `master_topic_packs/`, `study/` | Master Topic Pack 계약 및 학습·복습(`/review`) 계층 |
| `docs/` | 채점 아키텍처, Topic Pack 절차, 운영 매뉴얼 |

## 상세 문서

- **채점 아키텍처·정책**: [채점 아키텍처](docs/grading_architecture.md), [정성 D/E 계약](docs/qualitative_de_shadow.md)
- **시스템·학습 구조**: [시스템 구조](docs/system_architecture.md), [복습 루프 정책](docs/answer_review_loop_policy.md)
- **작성·운영 절차**: [Topic Pack 절차](docs/topic_pack_workflow.md), [운영 Runbook](docs/operation_runbook.md), [문서 인덱스](docs/README.md)
