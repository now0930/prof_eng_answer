# Operation Runbook

`prof_eng_answer` Telegram 채점 Bot의 운영 점검, 검증, 배포, 재채점과 장애 대응 절차를 요약한다. Compose 세부 설정은 [docker_compose_usage.md](docker_compose_usage.md)를 참고한다.

## 1. 운영 기준 및 비공개 데이터 경계

| 항목 | 기준 |
|---|---|
| Repository / 컨테이너 경로 | `~/hermes/workspace/prof_eng_answer` / `/workspace/prof_eng_answer` |
| Compose 위치 / 서비스 / 컨테이너 | `~/hermes` / `prof-eng-answer-bot` / `prof_eng_answer_bot` |
| 실행 방식 / 로그 | `python -u bot.py` (수동 `nohup` 금지) / `docker logs prof_eng_answer_bot` |

- **비공개 데이터 격리**: 개인 답안, OCR, 세션(`data/`), WordPress 원문/DB, `.env`, API 키는 공개 Git에 커밋하지 않는다. 푸시 전 `python3 -B scripts/check_private_paths.py`로 경로를 점검한다.
- **운영 격리**: 개발·검증은 별도 checkout에서 수행하고, 배포 전 비공개 데이터와 Docker volume 백업·복원 가능성을 확인한다.

## 2. 상태 점검·재시작·중복 Polling 확인

```bash
cd ~/hermes
docker compose ps
docker logs --tail=120 prof_eng_answer_bot
```

- **일반 재시작**: `docker compose restart prof-eng-answer-bot`
- **완전 재기동** (`bot.py`·formatter·provider 변경 또는 이전 코드 잔존 의심 시):
  ```bash
  docker compose stop prof-eng-answer-bot && docker compose up -d prof-eng-answer-bot
  ```
- **중복 polling 확인**: 같은 Telegram 토큰으로 여러 프로세스가 polling하면 응답이 꼬인다. `prof_eng_answer_bot` 내부에 `python -u bot.py`가 1개만 실행 중인지 확인한다.
  ```bash
  ps -ef | grep -E 'prof_eng|bot.py' | grep -v grep || true
  docker exec prof_eng_answer_bot ps -ef | grep -E 'python|bot.py' | grep -v grep || true
  ```

## 3. Provider·환경변수 점검

상위 `.env`에서 관리하며 값은 출력·커밋하지 않는다.

- **필수/핵심 변수**: `TELEGRAM_BOT_TOKEN`(또는 `BOT_TOKEN`), `GEMINI_API_KEY`, `CLOVA_API_KEY`, `LLM_PROVIDER`(`auto`), `LLM_PRIMARY`(`gemini`), `LLM_FALLBACK`(`clova`)
- **정성/채점 제어**: `QUALITATIVE_D_INTENT_MODE` / `QUALITATIVE_D_INTENT_AUTO` (기본 D 의도 평가, `off`/`0`으로 비활성화), `QUALITATIVE_DE_MODE` (`off` 기본 / `argon`), `DIFFICULTY_CEILING_MODE` (`warn`/`strict`/`off`), `RUBRIC_BANK_MODE` (`generated`)
- **Telegram 명령**: `/provider`, `/provider auto`, `/provider gemini`, `/provider clova`, `/provider reset`
- **API 키 오류 동작**: LLM 호출이 필요한 경로에서 API 키 미설정·인증 오류가 발생하면 조용히 폴백하지 않고 `llm_api_key_error`로 채점을 중단해 사용자에게 안내한다.

## 4. 코드 검증 및 배포 절차

운영 배포의 코드 검증 기준은 **offline pytest 중심**(`release_candidate.py validate`)이다. 유료 live API 호출은 배포 필수 조건이 아니며, 필요 시에만 운영 키와 분리된 `VALIDATION_GEMINI_API_KEY` + `VALIDATION_LIVE_API=1`을 사용한다([API 비용 정책](validation_api_cost_policy.md)).

### 기본 오프라인 검증

```bash
# 1-커맨드 읽기 전용 운영 준비 상태 점검
python3 -B scripts/check_ops_readiness.py

VALIDATION_LIVE_API=0 pytest -q
python3 -B scripts/rubric_manager.py validate-all
python3 -B scripts/check_generated_rubrics_freshness.py
python3 -B scripts/check_private_paths.py
PROMOTE_GENERATED=0 RUN_SMOKE_TOPIC_PACKS=0 scripts/validate_release.sh
```

### 채점 무결성·회귀 점검

```bash
# 결정론 전용 smoke (외부 LLM 호출 없음)
python3 -B scripts/run_deterministic_primary_smoke.py

# 의미 drift 및 SIL replay 점검
python3 -B scripts/check_grading_integrity_drift.py --report /tmp/grading_integrity_drift_report.json
python3 -B tests/test_sil_runtime_replay.py

# 기존 채점 계약 대비 변경 점검 (PR 기준)
python3 -B scripts/check_existing_grading_contract.py --base origin/main
```

### Release Candidate 검증 및 배포

```bash
# 1) 별도 clean checkout에서 검증 실행 (manifest 경로와 SHA 기록)
python3 -B scripts/release_candidate.py validate

# 2) 데이터 백업 확인 후 배포 및 endpoint smoke 실행
python3 -B scripts/release_candidate.py deploy \
  --manifest /absolute/path/to/manifest.json \
  --compose-file /home/now0930/hermes/docker-compose.yml \
  --service prof-eng-answer-bot \
  --endpoint-smoke-script /absolute/path/to/approved-smoke.sh
```

`deploy`는 clean worktree·HEAD 일치, 컨테이너 교체, 핵심 모듈 host/container SHA256 parity, 컨테이너 내부 SIL replay, endpoint smoke를 검증한다.

## 5. 기존 Telegram 답안 재채점

원본 세션을 보존한 채 새 `regrade_*` 세션으로 재채점한다(`DETERMINISTIC_GRADING_PRIMARY=true`, Telegram 토큰, `PROF_ENG_CHAT_ID` 필요).

```bash
cd ~/hermes

# 단건 또는 최신 세션 dry-run
docker compose exec -T prof-eng-answer-bot \
  python3 -B /workspace/prof_eng_answer/scripts/regrade_to_telegram.py --latest --dry-run

# 특정 세션 재채점
docker compose exec -T prof-eng-answer-bot \
  python3 -B /workspace/prof_eng_answer/scripts/regrade_to_telegram.py --session-id <SESSION_ID>

# 전체 과거 답안 중 변경분만 전송 (기본 canonical 중복 제거)
docker compose exec -T prof-eng-answer-bot \
  python3 -B /workspace/prof_eng_answer/scripts/regrade_to_telegram.py \
  --all --resume --changed-only --delay 5
```

주요 옵션: `--no-source-text`(원문 복사용 블록 생략), `--dedupe-mode canonical|exact|none`, `--force-resend`, `--send-summary`.

## 6. 자주 보는 증상과 조치

| 증상 | 가능 원인 | 조치 |
|---|---|---|
| Telegram 응답 없음 | Bot 중지, 토큰 오류, 중복 polling | `docker logs`, 중복 polling 확인 |
| API 키 오류 안내 후 채점 중단 | `GEMINI_API_KEY` / `CLOVA_API_KEY` 미설정·만료 | `.env` 키 점검 후 컨테이너 재기동 |
| 이전 코드 문구가 계속 출력됨 | 컨테이너가 이전 코드 import 상태 | 완전 재기동(`stop` → `up -d`) |
| `/provider`와 실제 호출 provider 불일치 | chat별 설정 또는 `.env` 혼선 | `/provider reset` 후 로그 확인 |
| 점수대와 최종 점수 불일치 | ceiling·SSOT 반영 누락 | `final_grading_decision`, `grade_score_reconciler` 확인 |
| Generated freshness 검증 실패 | `rubrics/topic_packs/` 수정 후 미재생성 | `validate-topic-pack-release --all --promote-generated` 실행 |
