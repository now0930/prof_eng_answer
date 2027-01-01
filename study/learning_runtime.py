"""Application integration for persisted grades and learner review queues."""

from __future__ import annotations

import copy
from datetime import datetime, timedelta
import json
from pathlib import Path
import re
from typing import Any

from grading.scoring.grading_identity import build_grading_identity
from .master_topic_pack import (
    load_legacy_topic_sources,
    load_master_topic_pack,
)
from .topic_views import (
    feedback_view as project_diagnosis,
    training_view as project_training,
)
from .review_queue import build_review_queue
from .training_history import TrainingAttempt, TrainingHistoryStore
from .wordpress_topic_pack import load_wordpress_topic_pack


WEAK_SCORE_THRESHOLD = 15.0
LONG_UNREVIEWED_DAYS = 30
DEFAULT_REVIEW_INTERVAL_DAYS = 30


class LearningRuntimeError(ValueError):
    pass


def _parse_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("timestamp must include timezone")
    return parsed


def _question_id(question_text: str, sid: str) -> str:
    normalized = str(question_text or "").strip()
    identity = normalized if normalized else f"session:{sid}"
    return build_grading_identity(identity, "").question_hash


def _requirement_statuses(grade: dict[str, Any]) -> list[dict[str, str]]:
    """Copy only final requirement identifiers/statuses; no answer text or rescoring."""
    rows = grade.get("requirements")
    if not isinstance(rows, list):
        return []
    allowed = {"SATISFIED", "PARTIAL", "WRONG", "MISSING"}
    return [{"requirement_id": row["requirement_id"], "status": row["status"]}
            for row in rows if isinstance(row, dict)
            and isinstance(row.get("requirement_id"), str)
            and row.get("status") in allowed]


def diagnosis_from_grade(grade: dict[str, Any]) -> dict[str, Any]:
    """Keep concise, structured learning feedback from the final grade."""
    ledger = grade.get("canonical_evaluation_ledger")
    ledger_summary = ledger.get("summary") if isinstance(ledger, dict) else None
    return {
        "summary": str(
            grade.get("overall_summary")
            or grade.get("summary")
            or grade.get("overall_comment")
            or ""
        ),
        "weaknesses": grade.get("weaknesses") if isinstance(grade.get("weaknesses"), list) else [],
        "improvement_points": grade.get("improvement_points") if isinstance(grade.get("improvement_points"), list) else [],
        "missing_keywords": grade.get("missing_keywords") if isinstance(grade.get("missing_keywords"), list) else [],
        "layer_scores": grade.get("breakdown") if isinstance(grade.get("breakdown"), list) else [],
        "question_type": grade.get("question_type"),
        "demand_status_counts": ledger_summary.get("status_counts") if isinstance(ledger_summary, dict) else {},
        "requirement_statuses": _requirement_statuses(grade),
        "fatal_findings": [
            item for item in grade.get("verified_defects", [])
            if isinstance(item, dict) and str(item.get("severity", "")).lower() in {"fatal", "major"}
        ] if isinstance(grade.get("verified_defects"), list) else [],
        "verdict": grade.get("verdict") or grade.get("score_status"),
    }


def feedback_from_view(grade: dict[str, Any], diagnosis_view: dict[str, Any]) -> dict[str, Any]:
    """Pair final-grade feedback with read-only Topic guidance, never scoring."""
    topic_id = grade.get("topic_id") or grade.get("inferred_topic_id")
    if not isinstance(diagnosis_view, dict) or diagnosis_view.get("score_effect") != "none":
        raise LearningRuntimeError("diagnosis view must declare score_effect=none")
    if diagnosis_view.get("topic_id") != topic_id:
        raise LearningRuntimeError("diagnosis view topic_id does not match grade")
    from .learning_feedback import feedback_navigation
    navigation = feedback_navigation(grade, diagnosis_view.get("learning_navigation"))
    return {
        **({"learning_navigation": navigation} if navigation is not None else {}),
        "projection_id": diagnosis_view.get("projection_id"),
        "topic_id": topic_id,
        "title_ko": diagnosis_view.get("title_ko", ""),
        "dimensions": copy.deepcopy(diagnosis_view.get("dimensions", [])),
        "grade_summary": str(
            grade.get("overall_summary")
            or grade.get("summary")
            or grade.get("overall_comment")
            or ""
        ),
        "fact_anchors": copy.deepcopy(diagnosis_view.get("fact_anchors", [])),
        "deterministic_checks": copy.deepcopy(diagnosis_view.get("deterministic_checks", [])),
        "diagnostic_guidance": copy.deepcopy(diagnosis_view.get("diagnostic_guidance", {})),
        "common_missing_points": copy.deepcopy(diagnosis_view.get("common_missing_points", [])),
        "source_references": copy.deepcopy(diagnosis_view.get("source_references", [])),
        "recommended_materials": copy.deepcopy(diagnosis_view.get("recommended_materials", [])),
        "source_review_annotations": copy.deepcopy(diagnosis_view.get("source_review_annotations", [])),
        "score_effect": "none",
    }


def _topic_masters(master_directory: str | Path) -> dict[str, dict[str, Any]]:
    directory = Path(master_directory)
    result = {}
    for path in sorted(directory.glob("*.json")):
        master = load_master_topic_pack(path)
        result[master["topic_id"]] = master
    return result


def resolve_review_topic(
    master_directory: str | Path,
    query: str,
) -> tuple[dict[str, Any] | None, list[dict[str, Any]]]:
    """Resolve a user-selected Topic by ID/title without consulting dates."""
    normalized_query = " ".join(str(query or "").casefold().replace("_", " ").split())
    if not normalized_query:
        return None, []
    masters = list(_topic_masters(master_directory).values())

    def normalized(value: str) -> str:
        return " ".join(value.casefold().replace("_", " ").split())

    exact = [
        master for master in masters
        if normalized_query in {
            normalized(master["topic_id"]),
            normalized(master["title_ko"]),
        }
    ]
    matches = exact or [
        master for master in masters
        if normalized_query in normalized(master["topic_id"])
        or normalized_query in normalized(master["title_ko"])
    ]
    return (matches[0] if len(matches) == 1 else None), matches


def build_external_review_prompt(
    *,
    master_directory: str | Path,
    topic_id: str,
) -> str:
    """Build a non-executing external-AI review prompt from the read-only Training View."""
    master_path = Path(master_directory) / f"{topic_id}.json"
    master = load_master_topic_pack(master_path)
    repository_root = Path(master_directory).resolve().parent
    training = project_training(repository_root, master)

    def display_item(value: Any) -> str:
        if isinstance(value, str):
            return value.strip()
        if not isinstance(value, dict):
            return ""
        for key in ("section", "statement", "claim", "description", "pattern", "text"):
            text = value.get(key)
            if isinstance(text, str) and text.strip():
                intent = value.get("intent")
                return f"{text.strip()} — {intent.strip()}" if isinstance(intent, str) and intent.strip() else text.strip()
        return ""

    def numbered(title: str, values: list[Any]) -> list[str]:
        items = [display_item(value) for value in values]
        items = [item for item in items if item]
        if not items:
            return []
        lines = ["", f"[{title}]"]
        lines.extend(f"{index}. {item}" for index, item in enumerate(items, 1))
        return lines

    question = ""
    examples = training.get("question_examples")
    if not isinstance(examples, list) or not examples:
        examples = [
            item.get("pattern") for item in training.get("question_patterns", [])
            if isinstance(item, dict)
        ]
    question = next((item.strip() for item in examples if isinstance(item, str) and item.strip()), "")

    lines = [
        "[외부 AI 심화 검토 요청]",
        f"Topic: {master['title_ko']}",
        f"topic_id: {topic_id}",
        "",
        "역할:",
        "- 산업계측제어 기술사 답안 관점의 보완 지식과 관점을 검토하세요.",
        "- 핵심 사실, 적용 조건, 예외, 공식 용어, 인과관계와 현장 판단을 분리해서 설명하세요.",
        "- 출처가 확인되지 않은 내용은 '검토 필요'로 표시하고 추정을 사실처럼 단정하지 마세요.",
        "",
        "출력 형식:",
        "1. 이 주제의 핵심 원리",
        "2. 기술사 답안에 필요한 근거와 논리",
        "3. 관련 지식과 인접 개념",
        "4. 설계·운영 관점과 검증 포인트",
        "5. 누락하기 쉬운 예외·조건",
        "6. 오답 가능성",
        "7. 출처와 검토 상태",
        "",
        "중요 제한:",
        "- 이 검토를 현재 채점 결과나 합격 판정으로 사용하지 마세요.",
        "- 현재 Topic Pack 또는 Fact Anchor를 자동 수정·승인하지 마세요.",
        "- AI 검토를 사람 검토로 표시하지 마세요.",
        "- 점수 영향 없음 상태를 유지하세요.",
    ]
    if question:
        lines.extend(["", "[문제 범위]", question])
    lines.extend(numbered("학습 개요", training.get("recommended_outline", [])))
    lines.extend(numbered("핵심 사실 후보", training.get("fact_anchors", [])))
    lines.extend(numbered("고득점 관점 후보", training.get("high_score_points", [])))
    lines.extend(numbered("관련 학습 자료 후보", training.get("curated_learning_materials", [])))

    source_references = training.get("source_references", [])
    source_lines = []
    for source in source_references if isinstance(source_references, list) else []:
        if not isinstance(source, dict):
            continue
        title = source.get("title")
        url = source.get("source_url") or source.get("wordpress_url")
        locator = source.get("section") or source.get("page")
        label = title if isinstance(title, str) and title.strip() else "관련 자료"
        detail = f"{label}"
        if isinstance(url, str) and url.strip():
            detail += f" — {url.strip()}"
        if locator is not None:
            detail += f" / {locator}"
        source_lines.append(detail)
    if source_lines:
        lines.extend(["", "[출처 후보]"])
        lines.extend(f"{index}. {source}" for index, source in enumerate(source_lines, 1))

    lines.extend([
        "",
        "[검토 요청]",
        "위 자료를 바탕으로 오답 가능성과 누락 가능성을 구체적으로 제시하고,",
        "각 항목마다 '원칙·조건·현장 적용·검증 방법·근거 상태'를 가능한 한 명시하세요.",
    ])
    return "\n".join(lines)


def review_material_for_topic(
    history: TrainingHistoryStore,
    *,
    learner_id: str,
    topic_id: str,
    master_directory: str | Path,
    sessions_directory: str | Path | None = None,
) -> dict[str, Any]:
    """Load read-only Training View, private OCR pack, and latest feedback."""
    master_path = Path(master_directory) / f"{topic_id}.json"
    master = load_master_topic_pack(master_path)
    repository_root = Path(master_directory).resolve().parent
    training_view = project_training(repository_root, master)
    wordpress_pack = load_wordpress_topic_pack(repository_root, topic_id)
    attempts = history.list_attempts(learner_id=learner_id, topic_id=topic_id)
    latest = attempts[-1] if attempts else None
    diagnosis = latest.get("diagnosis", {}) if isinstance(latest, dict) else {}
    from .review_model_answer import matches_question
    answer = training_view.get("review_model_answer")
    question_attempts = [a for a in attempts if isinstance(answer, dict)
                         and matches_question(answer, a.get("question_text", ""))]
    comparisons = []
    for attempt in question_attempts[-2:]:
        requirement_statuses = attempt.get("diagnosis", {}).get("requirement_statuses", [])
        layer_scores = attempt.get("diagnosis", {}).get("layer_scores", [])
        if not requirement_statuses and sessions_directory is not None:
            sid = attempt.get("session_id", "")
            if isinstance(sid, str) and re.fullmatch(r"[A-Za-z0-9_-]+", sid):
                try:
                    grade = json.loads((Path(sessions_directory) / sid / "grade.json").read_text(encoding="utf-8"))
                    if grade.get("topic_id") == topic_id and abs(float(grade.get("total_score", -1)) - attempt["score"]) < 0.001:
                        requirement_statuses = _requirement_statuses(grade)
                        layer_scores = grade.get("breakdown", [])
                except (OSError, ValueError, TypeError):
                    pass
        comparisons.append({"score": attempt["score"], "attempted_at": attempt["attempted_at"],
                            "requirement_statuses": requirement_statuses, "layer_scores": layer_scores})
    return {
        "training": training_view,
        "wordpress_topic_pack": wordpress_pack,
        "feedback": diagnosis.get("topic_guidance") if isinstance(diagnosis, dict) else None,
        "prior_diagnosis": diagnosis if isinstance(diagnosis, dict) else {},
        "question_review_attempts": comparisons,
        "matched_question": bool(question_attempts),
        "has_attempts": bool(attempts),
    }


def _master_question(
    master: dict[str, Any],
    repository_root: str | Path,
) -> tuple[str | None, str]:
    try:
        training_view = project_training(repository_root, master)
        examples = training_view.get("question_examples")
        if not isinstance(examples, list) or not examples:
            examples = [
                row.get("pattern") for row in training_view.get("question_patterns", [])
                if isinstance(row, dict) and isinstance(row.get("pattern"), str)
            ]
    except Exception:
        # Preserve the old review-prompt behavior if a projection cannot be read.
        sources = load_legacy_topic_sources(repository_root, master)
        model_answer = sources.get("model_answer", {})
        examples = model_answer.get("question_examples")
        if not isinstance(examples, list) or not examples:
            patterns = model_answer.get("expected_question_patterns")
            examples = [
                row.get("pattern") for row in patterns
                if isinstance(row, dict) and isinstance(row.get("pattern"), str)
            ] if isinstance(patterns, list) else []
    question_text = next((item.strip() for item in examples if isinstance(item, str) and item.strip()), "")
    return (_question_id(question_text, "") if question_text else None), question_text


def _review_candidates(
    attempts: list[dict[str, Any]],
    masters: dict[str, dict[str, Any]],
    unattempted_reviews: dict[str, dict[str, str]],
    *,
    now: datetime,
    repository_root: str | Path,
) -> list[dict[str, Any]]:
    by_topic: dict[str, dict[str, Any]] = {}
    for attempt in attempts:
        prior = by_topic.get(attempt["topic_id"])
        if prior is not None and _parse_time(attempt["attempted_at"]) <= _parse_time(prior["attempted_at"]):
            continue
        by_topic[attempt["topic_id"]] = attempt

    candidates: list[dict[str, Any]] = []
    weak_rows = sorted(
        (
            row for row in by_topic.values()
            if float(row["score"]) < WEAK_SCORE_THRESHOLD
            and (not row.get("next_review_at") or _parse_time(row["next_review_at"]) <= now)
        ),
        key=lambda row: (float(row["score"]), row["topic_id"]),
    )
    for row in weak_rows:
        candidates.append({"topic_id": row["topic_id"], "reason": "weak_topic", "question_id": row["question_id"], "question_text": row.get("question_text", "")})

    recently_changed = []
    long_unreviewed = []
    for topic_id, row in by_topic.items():
        master = masters.get(topic_id)
        if master is not None:
            attempt_at = _parse_time(row["attempted_at"])
            last_review = row.get("last_reviewed_at")
            baseline = max(attempt_at, _parse_time(last_review)) if last_review else attempt_at
            changed_after_attempt = []
            for source in master.get("sources", []):
                updated_at = source.get("updated_at") if isinstance(source, dict) else None
                if isinstance(updated_at, str):
                    try:
                        source_time = _parse_time(updated_at)
                    except ValueError:
                        continue
                    if baseline < source_time <= now:
                        changed_after_attempt.append(source_time)
            if changed_after_attempt:
                recently_changed.append((max(changed_after_attempt), topic_id, row))

        next_review = row.get("next_review_at")
        next_due = _parse_time(next_review) if next_review else None
        attempted_at = _parse_time(row["attempted_at"])
        if (next_due is not None and next_due <= now) or (
            next_due is None and attempted_at <= now - timedelta(days=LONG_UNREVIEWED_DAYS)
        ):
            long_unreviewed.append((attempted_at, topic_id, row))

    for _, topic_id, row in sorted(recently_changed, key=lambda item: (-item[0].timestamp(), item[1])):
        candidates.append({"topic_id": topic_id, "reason": "recently_changed_topic", "question_id": row["question_id"], "question_text": row.get("question_text", "")})
    for _, topic_id, row in sorted(long_unreviewed, key=lambda item: (item[0], item[1])):
        candidates.append({"topic_id": topic_id, "reason": "long_unreviewed_topic", "question_id": row["question_id"], "question_text": row.get("question_text", "")})

    for topic_id in sorted(set(masters) - set(by_topic)):
        master = masters[topic_id]
        review = unattempted_reviews.get(topic_id)
        if review is not None and _parse_time(review["next_review_at"]) > now:
            continue
        question_id, question_text = _master_question(master, repository_root)
        reason = "long_unreviewed_topic" if review is not None else "new_topic"
        candidates.append({"topic_id": topic_id, "reason": reason, "question_id": question_id, "question_text": question_text})
    return candidates


def create_daily_review_queue(
    history: TrainingHistoryStore,
    *,
    learner_id: str,
    master_directory: str | Path,
    generated_at: str,
) -> tuple[dict[str, Any], dict[str, str]]:
    """Return the current two-item queue and its topic-title lookup."""
    now = _parse_time(generated_at)
    masters = _topic_masters(master_directory)
    queue_date = now.date().isoformat()
    existing_queue = history.get_daily_queue(learner_id, queue_date)
    titles = {topic_id: master["title_ko"] for topic_id, master in masters.items()}
    if existing_queue is not None:
        return existing_queue, titles
    attempts = history.list_attempts(learner_id=learner_id)
    unattempted_reviews = history.list_unattempted_topic_reviews(learner_id)
    repository_root = Path(master_directory).resolve().parent
    candidates = _review_candidates(
        attempts, masters, unattempted_reviews, now=now, repository_root=repository_root
    )
    queue = build_review_queue(candidates, generated_at=generated_at)
    queue = history.save_daily_queue(learner_id, queue_date, queue)
    return queue, titles


def record_completed_grade(
    history: TrainingHistoryStore,
    *,
    learner_id: str,
    sid: str,
    grade: dict[str, Any],
    submission_normalization: dict[str, Any],
    master_directory: str | Path,
    session_directory: str | Path,
    attempted_at: str | None = None,
) -> dict[str, Any]:
    """Persist one final grade and a score-neutral learning snapshot."""
    if not isinstance(grade, dict):
        raise LearningRuntimeError("grade must be an object")
    score = grade.get("final_total_score")
    if score is None:
        score = grade.get("total_score")
    topic_id = grade.get("topic_id") or grade.get("inferred_topic_id")
    if not isinstance(topic_id, str) or not topic_id.strip():
        raise LearningRuntimeError("grade has no routed topic_id")
    if score is None:
        raise LearningRuntimeError("grade has no final score")
    question_text = str(submission_normalization.get("question_text") or "")
    timestamp = attempted_at or datetime.now().astimezone().isoformat(timespec="seconds")
    question_id = _question_id(question_text, sid)
    diagnosis = diagnosis_from_grade(grade)
    try:
        master_path = Path(master_directory) / f"{topic_id}.json"
        master = load_master_topic_pack(master_path)
        view = project_diagnosis(Path(master_directory).resolve().parent, master)
        diagnosis["topic_guidance"] = feedback_from_view(grade, view)
    except Exception:
        # View guidance is additive; missing/stale Master data cannot affect
        # the finalized score or prevent persistence of the grade diagnosis.
        pass
    attempt = history.save(TrainingAttempt(
        learner_id=str(learner_id),
        question_id=question_id,
        topic_id=topic_id,
        attempted_at=timestamp,
        score=score,
        diagnosis=diagnosis,
        question_text=question_text,
        session_id=sid,
    ))
    snapshot = {
        "history_status": "saved",
        "attempt_id": attempt["attempt_id"],
        "topic_id": topic_id,
        "attempted_at": timestamp,
    }
    directory = Path(session_directory)
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / "learning_history.json"
    temporary = target.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(target)
    return snapshot


def complete_topic_review(
    history: TrainingHistoryStore,
    *,
    learner_id: str,
    topic_id: str,
    reviewed_at: str | None = None,
    interval_days: int = DEFAULT_REVIEW_INTERVAL_DAYS,
) -> dict[str, Any]:
    timestamp = reviewed_at or datetime.now().astimezone().isoformat(timespec="seconds")
    try:
        next_review_at = (_parse_time(timestamp) + timedelta(days=interval_days)).isoformat(timespec="seconds")
    except ValueError as exc:
        raise LearningRuntimeError(str(exc)) from exc
    try:
        if history.list_attempts(learner_id=learner_id, topic_id=topic_id):
            return history.review_latest_for_topic(
                learner_id,
                topic_id,
                last_reviewed_at=timestamp,
                next_review_at=next_review_at,
            )
        return history.schedule_unattempted_topic_review(
            learner_id,
            topic_id,
            last_reviewed_at=timestamp,
            next_review_at=next_review_at,
        )
    except ValueError as exc:
        raise LearningRuntimeError(str(exc)) from exc
