"""Shared lookup for active question_type_coverage excluding reference-only branches."""

from __future__ import annotations

from typing import Any

REFERENCE_ONLY_COVERAGE_KEYS = frozenset(
    {
        "legacy_grade_reference",
        "model_answer_reference",
        "reference_grade",
        "reference_answer",
        "reference_result",
        "golden_reference",
    }
)


def find_question_type_coverage(
    obj: Any,
) -> dict[str, Any] | None:
    """Find active question_type_coverage while excluding reference-only branches."""
    if isinstance(obj, dict):
        coverage = obj.get("question_type_coverage")
        if isinstance(coverage, dict):
            return coverage

        for key, value in obj.items():
            if str(key) in REFERENCE_ONLY_COVERAGE_KEYS:
                continue

            found = find_question_type_coverage(value)
            if found:
                return found

    elif isinstance(obj, list):
        for item in obj:
            found = find_question_type_coverage(item)
            if found:
                return found

    return None
