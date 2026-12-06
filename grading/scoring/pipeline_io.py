"""Shared lightweight I/O, question extraction, and score-snapshot helpers."""

from __future__ import annotations

import copy
import json
import re
from pathlib import Path
from typing import Any, Iterable


def write_json_file(path: str | Path, data: Any) -> None:
    Path(path).write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def extract_question_text(raw_text: str | None) -> str:
    text = raw_text or ""
    before = text.split("답안:", 1)[0] if "답안:" in text else text

    if "문제:" in before:
        return before.split("문제:", 1)[1].strip()

    # Current Telegram sessions store the question before the first Markdown
    # section heading and the answer from that heading onward.
    heading = re.search(r"(?m)^##\s+", before)
    if heading and heading.start() > 0:
        return before[: heading.start()].strip()

    return before.strip()


def score_snapshot(
    grade: dict[str, Any],
    score_fields: Iterable[str],
) -> dict[str, Any]:
    return {
        key: copy.deepcopy(grade.get(key))
        for key in score_fields
        if key in grade
    }
