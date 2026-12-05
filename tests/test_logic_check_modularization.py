"""Lock tests ensuring extracted logic_check submodules stay decoupled from the god-module."""

from __future__ import annotations

import ast
from pathlib import Path

from grading.evidence import logic_check_evaluator as ev
from grading.evidence import logic_check_score_policy as sp
from grading.evidence import logic_check_second_order as so
from grading.evidence import logic_check_text as txt

EXTRACTED_FUNCTIONS = {
    "_normalize_text": txt._normalize_text,
    "_normalized_lines": txt._normalized_lines,
    "_has_good_underdamped_divergence_separation": so._has_good_underdamped_divergence_separation,
    "_evaluate_second_order_deterministic_checks": so._evaluate_second_order_deterministic_checks,
    "_filter_second_order_legacy_fatal_findings": so._filter_second_order_legacy_fatal_findings,
    "_apply_second_order_claim_evaluator": so._apply_second_order_claim_evaluator,
    "_logic_normalize_layer_id": sp._logic_normalize_layer_id,
    "_logic_finite_score": sp._logic_finite_score,
    "_logic_entry_score_field": sp._logic_entry_score_field,
    "_logic_find_layer_targets": sp._logic_find_layer_targets,
    "_logic_layer_score_snapshot": sp._logic_layer_score_snapshot,
    "_logic_preserve_score_range_width": sp._logic_preserve_score_range_width,
    "_logic_apply_fatal_bc_score_policy": sp._logic_apply_fatal_bc_score_policy,
}


def test_extracted_functions_are_not_redefined_inline_in_evaluator() -> None:
    path = Path("grading/evidence/logic_check_evaluator.py")
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    defined = {
        node.name
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }
    overlap = sorted(defined & set(EXTRACTED_FUNCTIONS))
    assert not overlap, f"extracted functions redefined inline: {overlap}"


def test_evaluator_reexports_all_extracted_symbols_for_compatibility() -> None:
    for name, expected_fn in EXTRACTED_FUNCTIONS.items():
        assert getattr(ev, name) is expected_fn, f"re-export mismatch for {name}"


def test_score_policy_layer_id_normalization_sanity() -> None:
    assert sp._logic_normalize_layer_id("B_requirement_completeness") == "B"
    assert sp._logic_normalize_layer_id("C") == "C"
    assert sp._logic_finite_score("12.5") == 12.5
    assert sp._logic_finite_score(float("nan")) is None
