"""Regression tests verifying Phase 3 extraction from grading_agents."""

from __future__ import annotations

import ast
import subprocess
import sys
from copy import deepcopy
from pathlib import Path

import grading_agents
from grading.scoring import fact_anchor_pipeline

ROOT = Path(__file__).resolve().parents[1]

PHASE3_SYMBOLS = [
    "_phase3_extract_question_text",
    "_phase3_extract_answer_text",
    "_phase3_contains_any",
    "_phase3_find_terms",
    "_phase3_load_fact_anchor_bank",
    "_phase3_norm_text_for_anchor",
    "_phase3_anchor_term_matches",
    "_phase3_priority_value",
    "_phase3_load_question_only_routing_contract",
    "_phase3_select_fact_anchors_from_bank",
    "_phase3_select_fact_anchors",
    "_phase3_score_one_anchor",
    "_phase3_evaluate_fact_anchors",
    "_phase3_evaluate_connections_legacy_v1",
    "_phase3_evaluate_connections",
    "_phase3_apply_fact_anchor_to_layer_scores_legacy_absolute",
    "_phase3_apply_connection_to_layer_scores_legacy_absolute",
    "_phase3_apply_connection_to_layer_scores",
    "_phase3_make_interview_followup",
]


def test_fact_anchor_pipeline_imports_standalone_without_grading_agents() -> None:
    code = (
        "import sys; "
        "import grading.scoring.fact_anchor_pipeline; "
        "assert 'grading_agents' not in sys.modules, 'circular import into grading_agents'"
    )
    proc = subprocess.run(
        [sys.executable, "-c", code],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr or proc.stdout


def test_grading_agents_reexports_identical_phase3_objects() -> None:
    for sym in PHASE3_SYMBOLS:
        assert getattr(grading_agents, sym) is getattr(fact_anchor_pipeline, sym), sym


def test_grading_agents_shrunk_and_has_no_duplicate_phase3_defs() -> None:
    ga_src = (ROOT / "grading_agents.py").read_text(encoding="utf-8")
    assert len(ga_src.splitlines()) < 6500
    tree = ast.parse(ga_src)
    local_defs = {
        node.name
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }
    for sym in PHASE3_SYMBOLS:
        assert sym not in local_defs, f"Unexpected local def {sym} left in grading_agents.py"


def test_phase3_extracted_functional_smoke() -> None:
    bank = fact_anchor_pipeline._phase3_load_fact_anchor_bank()
    assert isinstance(bank, dict)
    topics = bank.get("topics") or []
    assert len(topics) > 0, "Expected non-empty fact anchor topics resolved from repo root"

    submission = "문제:\nPID 제어 원리를 설명하시오.\n\n답안:\n비례·적분·미분 동작을 결합한다."
    assert fact_anchor_pipeline._phase3_extract_question_text(submission) == "PID 제어 원리를 설명하시오."
    assert fact_anchor_pipeline._phase3_extract_answer_text(submission) == "비례·적분·미분 동작을 결합한다."

    base = [{"layer": "C", "score": 0.0, "max_score": 10.0, "comment": ""}]
    updated = grading_agents._phase3_apply_fact_anchor_to_layer_scores(
        deepcopy(base),
        {
            "c_score": 6.0,
            "c_score_detail": {
                "accuracy": 1.5,
                "core_concept": 1.5,
                "problem_link": 2.0,
                "compactness": 1.0,
            },
        },
    )
    assert isinstance(updated, list) and updated[0]["score"] == 6.0

    followup = fact_anchor_pipeline._phase3_make_interview_followup(
        {"missing_anchors": ["예시 앵커"]},
        {"missing_links": []},
    )
    assert isinstance(followup, dict) and followup.get("questions")
