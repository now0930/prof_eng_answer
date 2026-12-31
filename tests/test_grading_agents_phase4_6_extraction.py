"""Regression tests verifying Phase 4 and pure Phase 6 extraction from grading_agents."""

from __future__ import annotations

import ast
import subprocess
import sys
from pathlib import Path

import grading_agents
from grading.scoring import rater_weighted_pipeline, semantic_guard_pipeline

ROOT = Path(__file__).resolve().parents[1]

PHASE4_SYMBOLS = [
    "_coerce_finite_nonboolean_score",
    "_phase4_rater_multiplier",
    "_phase4_base_rater_layer_comment",
    "_phase4_cap_layer_score",
    "_phase4_make_weighted_rater_matrix",
    "_phase4_rater_layer_comment",
]

PHASE6_SYMBOLS = [
    "_PHASE6_GEMINI_LAYER_RAISE_CAPS",
    "_phase6_clamp_score",
    "_phase6_get_layer_max",
    "_phase6_semantic_guard_maximum",
    "_phase6_semantic_guard_evidence",
    "_phase6_apply_coverage_semantic_downward_guard",
    "_phase6_limit_gemini_score",
    "_phase6_merge_gemini_feedback",
    "_phase6_apply_semantic_downward_guard",
]


def test_extracted_modules_import_standalone_without_grading_agents() -> None:
    code = (
        "import sys; "
        "import grading.scoring.rater_weighted_pipeline; "
        "import grading.scoring.semantic_guard_pipeline; "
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


def test_grading_agents_reexports_identical_objects() -> None:
    for sym in PHASE4_SYMBOLS:
        assert getattr(grading_agents, sym) is getattr(rater_weighted_pipeline, sym), sym
    for sym in PHASE6_SYMBOLS:
        assert getattr(grading_agents, sym) is getattr(semantic_guard_pipeline, sym), sym


def test_grading_agents_shrunk_and_has_no_duplicate_moved_defs() -> None:
    ga_src = (ROOT / "grading_agents.py").read_text(encoding="utf-8")
    assert len(ga_src.splitlines()) < 7800
    tree = ast.parse(ga_src)
    local_defs = {
        node.name
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }
    for sym in PHASE4_SYMBOLS + PHASE6_SYMBOLS:
        assert sym not in local_defs, f"Unexpected local def {sym} left in grading_agents.py"


def test_phase4_and_phase6_extracted_smoke_behavior() -> None:
    assert rater_weighted_pipeline._phase4_cap_layer_score(12.0, 10.0) == 10.0
    assert semantic_guard_pipeline._phase6_clamp_score(12.0, 10.0) == 10.0
    assert semantic_guard_pipeline._phase6_clamp_score(-1.0, 10.0) == 0.0

    limited = semantic_guard_pipeline._phase6_limit_gemini_score(
        "A",
        base_score=5.0,
        gemini_score=9.0,
        max_score=10.0,
    )
    assert limited["effective_score"] == 5.5
    assert limited["raise_limited"] is True

    grade = {
        "layer_scores": [
            {"layer": "A", "score": 4.0, "max_score": 5.0, "comment": "base"},
        ],
        "rater_results": [],
    }
    scoring_model = {
        "layers": [{"id": "A", "max_score": 5.0}],
    }
    rater_profile = {
        "raters": [
            {"id": "r1", "weight": 1.0, "focus_layers": ["A"]},
        ],
    }
    updated = grading_agents._phase4_apply_rater_weighted_scoring(
        grade,
        scoring_model,
        rater_profile,
    )
    assert isinstance(updated, dict)
    assert updated.get("layer_scores")

    guarded, guard_diag = semantic_guard_pipeline._phase6_apply_semantic_downward_guard(
        [{"id": "A", "score": 4.0, "max_score": 5.0}],
        {"A": 4.0},
        {},
        {"layers": [{"id": "A", "max_score": 5.0}]},
    )
    assert isinstance(guarded, list)
    assert isinstance(guard_diag, dict)
