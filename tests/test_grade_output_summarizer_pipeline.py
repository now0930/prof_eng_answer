"""Lock tests ensuring grade_output_summarizer stays flat and uses the SSOT."""

from __future__ import annotations

import ast
from pathlib import Path

from grading.scoring import grade_output_summarizer as gos


def test_stacked_payload_wrappers_are_removed() -> None:
    """Prevent reintroduction of multi-layer _build_*_payload wrapper chains."""
    path = Path("grading/scoring/grade_output_summarizer.py")
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    fn_names = {
        node.name
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }
    for forbidden in (
        "_build_structured_payload",
        "_build_native_payload",
        "_build_decision_payload",
    ):
        assert forbidden not in fn_names, f"stacked wrapper reintroduced: {forbidden}"
    for required in (
        "_build_payload",
        "_attach_structured_contracts",
        "_attach_native_projection",
        "_attach_decision_flags",
        "_attach_actual_numeric_cap",
        "_attach_reconciliation_and_keywords",
    ):
        assert required in fn_names, f"missing pipeline stage: {required}"


def test_extract_logic_detects_core_error_without_explicit_fatal_flag() -> None:
    grade = {
        "total_score": 12.0,
        "max_score": 25.0,
        "logic_check_evaluation": {
            "findings": [
                {
                    "severity": "core_error",
                    "message": "핵심 공식 부호 반전 오류",
                }
            ]
        },
    }
    logic = gos._extract_logic(grade)
    assert logic["fatal"] is True
    assert logic["mode"] == "fatal"


def test_actual_numeric_cap_distinguishes_non_cap_fatal_from_capped_fatal() -> None:
    """Fatal logic without numeric cap must preserve score_range; capped fatal must mark cap_applied."""
    non_cap_grade = {
        "total_score": 10.0,
        "max_score": 25.0,
        "score_range": "9.5~10.5",
        "logic_check_evaluation": {
            "fatal_error_detected": True,
            "mode": "fatal",
            "findings": [{"severity": "fatal", "message": "극점 부호 오류"}],
        },
    }
    p_non_cap = gos._build_payload(non_cap_grade)
    assert p_non_cap["logic_check"]["fatal"] is True
    assert p_non_cap["ceiling"]["cap_applied"] is False
    assert p_non_cap["score"]["score_range"] == "9.5~10.5"

    capped_grade = {
        **non_cap_grade,
        "deterministic_score": {
            "raw_score": 18.0,
            "total_score": 10.0,
            "applied_ceiling": 10.0,
        },
    }
    p_capped = gos._build_payload(capped_grade)
    assert p_capped["logic_check"]["fatal"] is True
    assert p_capped["ceiling"]["cap_applied"] is True
    assert p_capped["score"]["score_range"] == "10.0점 cap 적용"
