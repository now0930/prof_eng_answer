# 운영 모드 전환 및 핸드오버 기준 (2026-12-31)

`prof_eng_answer`는 PR #104~#116 정비를 마치고 **사전 코드 리팩토링 중심 단계에서 실제 수험·운영 중심(`/grade` → `/review`) 단계**로 전환한다. 세부 컨테이너/재시작/배포 명령은 [`operation_runbook.md`](operation_runbook.md)를 기준으로 한다.

---

## 1. 운영 전환 기준선 (`origin/main` `dbc50ed`)

| 영역 | 현재 상태 | 비고 |
| --- | --- | --- |
| Topic Pack / Master / Generated | **123개** 정합 | `validate_topic_pack_quality`: `0 errors, 0 warnings` |
| 결정론적 치명 규칙 | **43 / 123 팩** 활성 (총 **164개** 규칙) | `CORE_MUST_PREPARE` **25 / 52** |
| 정규식 · 메타데이터 가드 | 탐욕적 `.*` **0건**, `display_name` 중복 **0건** | `NEGATION_HINTS`·`SAFE_CORRECTION_HINTS` 범위 정밀화 완료 |
| 코드 구조 | `grading_agents.py` `9,730 → 6,412 LOC` (**-34.1%**) | 순수 헬퍼 6개 서브모듈 분리, 동일 객체 재노출 유지 |
| `approved_fact_registry.json` | **84 / 123 팩** (1,524개 항목) | 잔여 39팩은 사람 Fact 검증 백로그 |

분리된 6개 서브모듈:
- `grading/scoring/originality_pipeline.py`
- `grading/scoring/question_type_feedback_pipeline.py`
- `grading/routing/model_answer_pipeline.py`
- `grading/scoring/rater_weighted_pipeline.py`
- `grading/scoring/semantic_guard_pipeline.py`
- `grading/scoring/fact_anchor_pipeline.py`

---

## 2. 일상 수험·운영 루프 (`/grade` → `/review`)

1. **실전 작성·채점:** 문제를 선정하고 독립 답안을 작성한 뒤 Telegram `/grade`로 제출한다.
2. **복습·이력 누적:** 진단·누락 포인트·모범답안을 확인하고 `/review <topic_id>` → `/review done <topic_id>`로 학습 이력을 닫는다.
3. **문제 기반 최소 수정:** 실제 채점 결과에서 **오탐·미탐·라우팅 오류**가 확인될 때만 해당 케이스를 재현 테스트로 고정하고 최소 범위로 수정한다. (사전 대형 리팩토링은 보류한다.)

---

## 3. 운영 전·후 1-커맨드 점검 및 배포

```bash
# 일상 학습 전/후 읽기 전용 오프라인 상태 점검
python3 -B scripts/check_ops_readiness.py
python3 -B scripts/check_ops_readiness.py --json

# 배포 전 정식 검증 (clean checkout 권장)
python3 -B scripts/release_candidate.py validate
```

실제 컨테이너 배포·백업 확인·중복 polling 점검·과거 답안 재채점 절차는 [`operation_runbook.md`](operation_runbook.md)의 2·4·5절을 따른다.

---

## 4. 보류 백로그 (운영 중 실제 필요 시에만 착수)

- `approved_fact_registry.json` 미커버 **39개 팩** (원전·표준 기반 사람 Fact 검증, Issue `#48`/`#54`)
- 기존 테스트가 `enabled=False`로 고정한 `CORE_MUST_PREPARE` **27개 팩**
- 잔여 구조 분리 후보: `_stage*` (30개), `_phase2_*` (22개, 단일 `_phase2_postprocess_grade` 포함), `bot.py` (`1,450 LOC`)

---

## 5. 검증 상태 구분 (Issue `#32` 규약 v1.1)

| 구분 | 상태 | 설명 |
| --- | --- | --- |
| 코드 · 회귀 테스트 · CI · `main` 병합 | **`PASS`** | PR #104~#116 반영 완료 |
| 의미 정확도(실제 수험 답안 정밀도/재현율) | **`NOT_ESTABLISHED`** | 운영 중 실전 `/grade` 답안으로 축적·점검 |
| 사람 Fact 최종 승인 / 운영 배포 | **`NOT_RUN`** | 소유자 별도 승인 후 실행 |
