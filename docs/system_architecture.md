# 시스템 구조와 데이터 권한

프로젝트 전체의 데이터 흐름과 계층별 소유권을 요약한다. 세부 알고리즘·명령은 [채점 아키텍처](grading_architecture.md), [운영 Runbook](operation_runbook.md)을 따른다.

## 1. 채점 경로와 학습·출처 경로의 분리

```text
[채점 경로]
rubrics/topic_packs/ ─► builder ─► rubrics/generated/ ─► Grader(결정론 A/B/C + 정성 D/E) ─► grade.json / Telegram
        ▲                                                              │
        └────────────── 별도 검토·승인된 콘텐츠 변경 제안 ◄─────────────┘

[학습·출처 경로]
WordPress 원문/HTML·PDF·이미지 ─► 비공개 출처 카탈로그
          │ URL·버전·해시·검토 상태        │ 승인된 참조
          └──────────────────────────────► master_topic_packs/
                                              ├─ Grading View (읽기 전용 호환 adapter)
                                              ├─ Training View ─► /review
                                              └─ Diagnosis/Feedback View + 확정 grade ─► 학습 이력·Review Queue
```

- 운영 Grader는 `study/topic_views.py`의 `grading_view()`가 아니라 `grading/rubrics/rubric_bank_paths.py`(`RUBRIC_BANK_MODE=generated`)로 `rubrics/generated/`를 읽는다.
- 정성 보정(`grading/qualitative/d_intent_evaluator.py`, 선택적 `de_shadow.py`)은 D 또는 D/E만 보정하며, API 키 미설정·인증 오류 시 채점을 중단하고 사용자에게 안내한다.

## 2. 계층별 소유권

| 계층 | 정본·입력 | 허용 출력 | 금지되는 승격 |
|---|---|---|---|
| WordPress Source Pack | 게시글·첨부 원문, OCR, 출처 메타데이터 | 원문 참조·변경 제안 | OCR/HTML을 즉시 정답·감점 규칙으로 사용 |
| Topic Pack source | `rubrics/topic_packs/<topic_id>/` JSON | 검토된 채점 규칙 | 승인·검증 우회 변경 |
| Generated bank | builder 출력 6개(`rubrics/generated/`) | 운영 Grader 입력 | 수동 편집 |
| Master Topic Pack | `master_topic_packs/<topic_id>.json` | 세 View의 입력 | 별도 채점 규칙 DB 중복 관리 |
| Grading View | 기존 채점 source 호환 projection | adapter·계약 검증 | 운영 Grader 직접 판정권 주장 |
| Training View | Topic 자료·학습 구성·출처 자료 | `/review` 학습 화면 | 점수·Fatal 변경 |
| Diagnosis/Feedback View | 진단 안내 + 확정 grade | 부족점·복습 안내 | 점수·판정 재계산 |
| 학습 이력·Review Queue | 사용자별 시도·진단·복습 상태 | 이력·복습 후보 | Master·Topic Pack에 개인 상태 저장 |

## 3. Topic과 출처 승격 흐름

- `topic_id`가 채점 source, Master, 세 View를 연결한다. 현재 등록된 Topic 수와 inventory의 정본은 `rubrics/generated/topic_pack_manifest.generated.json`(현재 109개 Topic Pack)이다.
- Fact Anchor의 채점 참조 적격성은 exclusion overlay(`docs/fact_anchor_eligibility_policy.md`)로 별도 관리한다.
- **출처 → 채점 기준 승격**: 원문 식별·해시 보존(비공개) → Master source 참조 승인 → (Training 노출) → 별도 근거·경계 검토 및 콘텐츠 제안 승인 → Topic Pack source 반영 → builder 재생성 및 검증 통과.

## 4. 결과·복습 경계

- `/grade` 확정 결과는 학습 이력에 기록되며, `/review <topic_id 또는 주제명>`과 `/review done <topic_id>`는 모범답안·이전 피드백 확인과 복습 완료 기록을 담당한다.
- 문제 출제 → 답안 작성 → `/grade` → 모범답안 → 부족 지식 보완 루프 정책은 [복습 루프 정책](answer_review_loop_policy.md)을 따르며, 학습·복습 작업은 확정 점수나 채점용 Topic Pack을 변경하지 않는다.

## 5. 생성·검증·배포 경계

```bash
python3 -B scripts/rubric_manager.py validate-topic-pack-release --all --promote-generated
python3 -B scripts/check_generated_rubrics_freshness.py
PROMOTE_GENERATED=0 scripts/validate_release.sh
```

Topic Pack source 변경 후에는 공식 builder로 `rubrics/generated/`를 갱신하고 freshness와 offline release 검증을 통과해야 한다. 배포 절차와 운영 점검은 [운영 Runbook](operation_runbook.md)을 따른다.
