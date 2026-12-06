# Topic Pack Architecture

Topic Pack source, generated runtime bank, 경계 규칙과 검증 흐름을 요약한다. 작성 절차는 [Topic Pack 절차](topic_pack_workflow.md), JSON 작성 규칙은 [Rubric 작성 가이드](rubric_authoring_guide.md)를 따른다.

## 1. 현재 Inventory와 Source of Truth

| 항목 | 현재 상태 | Source of truth |
|---|---|---|
| Topic Pack 수 | **109** | `rubrics/generated/topic_pack_manifest.generated.json` |
| Generated bank 파일 | **6** | `rubrics/generated/*.generated.json` |
| 기본 Runtime Bank mode | `generated` | `grading/rubrics/rubric_bank_paths.py` (`RUBRIC_BANK_MODE`) |

Topic 개수·목록은 하드코딩하지 않고 `rubrics/generated/topic_pack_manifest.generated.json`을 정본으로 확인한다.

## 2. Source · Topic Sheet · Generated 경계

| 구분 | 경로 | 역할 | 편집 규칙 |
|---|---|---|---|
| **Topic Pack source** | `rubrics/topic_packs/<topic_id>/` | `README.md`, `fact_anchor.json`, `model_answer.json`, `logic_check.json`, `topic_importance.json` (+ 선택적 `question_demand_axes.json`) | 정본. 사람 검토·승인 후 수정 |
| **Topic Sheet** | `docs/topic_sheets/<topic_id>.md` | JSON 작성 전 요구사항·Fact·fatal·경계 검토용 Markdown | Runtime 비사용 |
| **Generated bank** | `rubrics/generated/` | `fact_anchors`, `model_answers`, `topic_importance`, `logic_checks`, `logic_check_profiles`, `topic_pack_manifest` (`.generated.json` 6개) | Builder 산출물. **직접 수정 금지** |

### Source 파일별 책임
- `fact_anchor.json`: 독립 판정 가능한 단일 claim 단위의 Fact Anchor (`core_terms`, `keywords`, `statement`, `accepted_explanations`, `rejected_explanations` 포함).
- `model_answer.json`: 고득점 답안 구조, expected question, field connection.
- `logic_check.json`: 정답과 직접 충돌하는 오류 규칙, safe case, verifier profile.
- `topic_importance.json`: difficulty, selection importance, high-band 조건.

> WordPress PDF·이미지 원문/OCR은 Master `sources` 승인 및 `training_scope` 검증을 거쳐 Training View에만 제공되며, `rubrics/generated/`나 Grading Projection에는 들어가지 않는다.

## 3. Topic Boundary와 Ownership

Topic Pack은 독립 출제 문제군의 지식 소유 단위이며, 공식 출제기준과 반드시 1:1은 아니다([원자성 기준](topic_pack_atomicity.md)). 새 Topic은 다음을 명시한다.

- 직접 소유하는 핵심 요구와 인접 Topic으로 handoff할 범위
- broad alias로 흡수하면 안 되는 표현 및 false positive 주의사항
- expected question pattern과 cross-topic dependency

## 4. Rebuild 및 검증 절차

Source 수정 중에는 generated bank를 매번 고치지 않고, Topic 단위 검증 후 integration 단계에서 한 번에 재생성한다.

```bash
python3 -B scripts/rubric_manager.py validate-all
python3 -B scripts/rubric_manager.py validate-topic-pack-release --all --promote-generated
python3 -B scripts/check_generated_rubrics_freshness.py
PROMOTE_GENERATED=0 RUN_SMOKE_TOPIC_PACKS=0 scripts/validate_release.sh
```

- **Hermetic regression**: 테스트는 로컬 `data/sessions/`에 의존하지 않고 `scripts/fixtures/`의 추적 fixture만 사용한다.
- **충돌 시 우선순위**: 현재 commit의 runtime code → Topic Pack source JSON → generated manifest/bank → focused regression → 문서.
