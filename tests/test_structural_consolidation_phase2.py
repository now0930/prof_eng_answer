from __future__ import annotations

import ast
import collections
from pathlib import Path

import grading_agents
import grading.evidence.logic_check_canonical_axis as logic_check_canonical_axis
import grading.evidence.logic_check_evaluator as logic_check_evaluator
import grading.evidence.logic_check_secondary_profiles as logic_check_secondary_profiles
import grading.providers.json_extraction as json_extraction
import grading.routing.model_answer_pipeline as model_answer_pipeline
import grading.routing.semantic_question_type_prompt as semantic_question_type_prompt
import grading.scoring.originality_pipeline as originality_pipeline

ROOT = Path(__file__).resolve().parents[1]


def _top_level_duplicates(path: Path) -> dict[str, list[int]]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    seen: dict[str, list[int]] = collections.defaultdict(list)
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            seen[node.name].append(node.lineno)
    return {name: lines for name, lines in seen.items() if len(lines) > 1}


def test_no_self_shadowing_top_level_definitions_in_grading_or_bot() -> None:
    # scripts/test_deterministic_llm_sampling.py explicitly asserts two
    # top-level clova_semantic_grade definitions in grading/providers/clova.py.
    legacy_test_pinned = {
        "grading/providers/clova.py": {"clova_semantic_grade"},
    }
    targets = [ROOT / "bot.py", *sorted((ROOT / "grading").rglob("*.py"))]
    offenders: dict[str, dict[str, list[int]]] = {}
    for path in targets:
        rel = str(path.relative_to(ROOT))
        dups = {
            name: lines
            for name, lines in _top_level_duplicates(path).items()
            if name not in legacy_test_pinned.get(rel, set())
        }
        if dups:
            offenders[rel] = dups
    assert offenders == {}


def test_logic_check_submodules_reexported() -> None:
    assert (
        logic_check_evaluator._build_canonical_axis_context
        is logic_check_canonical_axis._build_canonical_axis_context
    )
    assert (
        logic_check_evaluator._select_claim_triggered_secondary_profiles
        is logic_check_secondary_profiles._select_claim_triggered_secondary_profiles
    )
    assert (
        logic_check_evaluator._stage25g3f_merge_secondary_fatal_ceiling
        is logic_check_secondary_profiles._stage25g3f_merge_secondary_fatal_ceiling
    )


def test_grading_agents_extracted_submodules_reexported() -> None:
    assert grading_agents.extract_json is json_extraction.extract_json
    assert grading_agents.write_json is json_extraction.write_json
    assert (
        grading_agents._phase8_normalize_originality_evaluation
        is originality_pipeline._phase8_normalize_originality_evaluation
    )
    assert (
        grading_agents._phase8_merge_originality_feedback
        is originality_pipeline._phase8_merge_originality_feedback
    )
    assert (
        grading_agents._phase10_run_semantic_router_shadow
        is model_answer_pipeline._phase10_run_semantic_router_shadow
    )
    assert (
        grading_agents._phase10_merge_model_answer_feedback
        is model_answer_pipeline._phase10_merge_model_answer_feedback
    )


def test_flattened_semantic_question_type_prompt_preserves_contracts() -> None:
    guidance = semantic_question_type_prompt.build_question_type_semantic_guidance(
        "PID 제어기의 각 항의 역할과 튜닝 기준을 설명하시오."
    )
    contract = semantic_question_type_prompt.build_question_type_json_contract(
        "PID 제어기의 각 항의 역할과 튜닝 기준을 설명하시오."
    )
    empty = semantic_question_type_prompt.empty_question_type_coverage(
        "PID 제어기의 각 항의 역할과 튜닝 기준을 설명하시오."
    )

    assert "[Question Type v2 평가 지침]" in guidance
    assert "[계산·설계 기준 요구 및 B/C 역할 분리 계약]" in guidance
    assert "[계산·설계 기준 요구 및 B/C 역할 분리 계약]" in contract
    assert "explicit_requirement_coverage" in empty
    assert json_extraction.extract_json('```json\n{"ok": true}\n```') == {"ok": True}
