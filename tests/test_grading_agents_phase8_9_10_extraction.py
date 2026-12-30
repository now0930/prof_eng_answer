"""Structural contract tests for phase8/9/10 helper extraction out of grading_agents.py."""

from __future__ import annotations

import ast
from pathlib import Path
import subprocess
import sys

import grading_agents
from grading.routing import model_answer_pipeline
from grading.scoring import originality_pipeline, question_type_feedback_pipeline

ROOT = Path(__file__).resolve().parents[1]

EXTRACTED_GROUPS = (
    (
        originality_pipeline,
        (
            "_phase8_apply_constraint_only_to_semantic_layers",
            "_phase8_plan_b_positive_anchor_summary",
            "_phase8_plan_b_trusted_technical_gate",
            "_phase8_apply_originality_to_layer_scores",
        ),
    ),
    (
        question_type_feedback_pipeline,
        (
            "_phase9_question_type_id",
            "_phase9_resolve_authoritative_de_question_type",
            "_phase9_subject_rubric_with_question_type_lens",
            "_phase9_merge_question_type_feedback",
            "_phase9_question_has_explicit_field_extension",
            "_phase9_reconcile_principle_semantic_d_score",
            "_phase9_project_generic_public_feedback_to_question_demand",
            "_phase9_apply_rater_public_feedback_boundary",
            "_phase9_apply_type_aware_de_feedback_policy",
        ),
    ),
    (
        model_answer_pipeline,
        (
            "_phase10_apply_generated_single_topic_overrides",
        ),
    ),
)


def test_extracted_phase8_9_10_helpers_reexported_identically() -> None:
    for submodule, symbols in EXTRACTED_GROUPS:
        for sym in symbols:
            assert hasattr(submodule, sym), f"{submodule.__name__} missing {sym}"
            assert hasattr(grading_agents, sym), f"grading_agents missing re-export {sym}"
            assert getattr(grading_agents, sym) is getattr(submodule, sym), (
                f"grading_agents.{sym} is not the exact object from {submodule.__name__}"
            )


def test_extracted_phase8_9_10_helpers_not_redefined_in_grading_agents() -> None:
    ga_path = ROOT / "grading_agents.py"
    src = ga_path.read_text(encoding="utf-8")
    tree = ast.parse(src, filename="grading_agents.py")
    top_defs = {
        node.name
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
    }
    extracted = {sym for _, symbols in EXTRACTED_GROUPS for sym in symbols}
    overlap = sorted(top_defs & extracted)
    assert not overlap, f"Extracted symbols still defined in grading_agents.py: {overlap}"
    assert len(src.splitlines()) < 8800, f"Expected grading_agents.py < 8800 LOC, got {len(src.splitlines())}"


def test_question_type_feedback_pipeline_imports_without_circular_dependency() -> None:
    proc = subprocess.run(
        [sys.executable, "-B", "-c", "import grading.scoring.question_type_feedback_pipeline"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stderr
