"""Structural and behavioral lock-in tests for phase-2 consolidation."""

from __future__ import annotations

import ast
import collections
from dataclasses import dataclass
from functools import lru_cache
import inspect
from pathlib import Path
from types import ModuleType

import pytest

import bot
import grading_agents
from grading.evidence import control_valve_formula_checker
from grading.evidence import general_evidence_contract
from grading.evidence import layer_evidence_guard
from grading.evidence import logic_check_canonical_axis
from grading.evidence import logic_check_evaluator
from grading.evidence import logic_check_secondary_profiles
from grading.providers import json_extraction
from grading.routing import model_answer_pipeline
from grading.routing import question_type_router
from grading.routing import semantic_question_type_prompt
from grading.routing import semantic_router_shadow
from grading.scoring import originality_grader
from grading.scoring import originality_pipeline

ROOT = Path(__file__).resolve().parents[1]

# scripts/test_deterministic_llm_sampling.py explicitly asserts two
# top-level clova_semantic_grade definitions in grading/providers/clova.py.
LEGACY_DUPLICATE_ALLOWLIST: dict[str, set[str]] = {
    "grading/providers/clova.py": {"clova_semantic_grade"},
}

REMOVED_WRAPPER_ALIASES: list[tuple[str, tuple[str, ...]]] = [
    ("bot.py", ("_ORIGINAL_FORMAT_RESULT_QTYPE_COVERAGE_V2",)),
    (
        "grading/evidence/control_valve_formula_checker.py",
        (
            "_CONTROL_VALVE_CORRECTNESS_PREVIOUS_EVALUATE_V2",
            "_CONTROL_VALVE_PREVIOUS_EVALUATE_NEGATION_V3",
        ),
    ),
    (
        "grading/evidence/general_evidence_contract.py",
        ("_formula_integrity_previous_attach_general_evidence_contract",),
    ),
    (
        "grading/evidence/layer_evidence_guard.py",
        ("_LAYER_EVIDENCE_PREVIOUS_APPLY_VERIFIED_OWNER_V1",),
    ),
    (
        "grading/routing/question_type_router.py",
        ("_stage35e2_previous_detect_question_type",),
    ),
    (
        "grading/routing/semantic_question_type_prompt.py",
        (
            "_ORIGINAL_BUILD_QTYPE_GUIDANCE_EXPLICIT_REQ_V1",
            "_ORIGINAL_BUILD_QTYPE_JSON_CONTRACT_EXPLICIT_REQ_V1",
            "_ORIGINAL_EMPTY_QTYPE_COVERAGE_EXPLICIT_REQ_V1",
            "_ORIGINAL_BUILD_QTYPE_SEMANTIC_GUIDANCE_PLAN_A_V1",
            "_ORIGINAL_BUILD_QTYPE_JSON_CONTRACT_PLAN_A_V1",
        ),
    ),
    (
        "grading/routing/semantic_router_shadow.py",
        ("_semantic_router_previous_append_hard_contract",),
    ),
]


@dataclass(frozen=True)
class SubmoduleSlice:
    rel_path: str
    module: ModuleType
    symbols: tuple[str, ...]


@dataclass(frozen=True)
class ExtractionContract:
    id: str
    parent_rel_path: str
    parent_import_name: str
    parent_module: ModuleType
    max_parent_lines: int
    slices: tuple[SubmoduleSlice, ...]


EXTRACTION_CONTRACTS: tuple[ExtractionContract, ...] = (
    ExtractionContract(
        id="logic_check_evaluator",
        parent_rel_path="grading/evidence/logic_check_evaluator.py",
        parent_import_name="grading.evidence.logic_check_evaluator",
        parent_module=logic_check_evaluator,
        max_parent_lines=4000,
        slices=(
            SubmoduleSlice(
                rel_path="grading/evidence/logic_check_canonical_axis.py",
                module=logic_check_canonical_axis,
                symbols=(
                    "_stage22_clean_refs",
                    "_stage22_confidence",
                    "_stage22_tokens",
                    "_stage22_axis_id",
                    "_build_canonical_axis_context",
                    "_rebind_exclusive_relation_rows_to_source_owner",
                    "_normalize_canonical_axis_alignment_response",
                    "_canonical_axis_alignment_to_findings",
                    "_stage22_extend_batch_schema",
                    "_stage22_extend_batch_prompt",
                    "_generic_alignment_status",
                    "_generic_relation_type",
                    "_generic_evidence_trust_tier",
                    "_mode_from_findings",
                    "_append_unique",
                ),
            ),
            SubmoduleSlice(
                rel_path="grading/evidence/logic_check_secondary_profiles.py",
                module=logic_check_secondary_profiles,
                symbols=(
                    "_copy_optional_fatal_rule_metadata",
                    "_logic_answer_segment",
                    "_secondary_profile_group_matches",
                    "_secondary_profile_rule_match",
                    "_select_claim_triggered_secondary_profiles",
                    "_merge_secondary_logic_evaluations",
                    "_stage25g3e2_read_internal_transport_value",
                    "_stage25g3e_candidate_topic_id",
                    "_stage25g3e_compact_profile_v2",
                    "_stage25g3e_preselect_compact_secondary",
                    "_stage25g3e_multi_topic_batch_ids",
                    "_stage25g3e_pass_profile_evaluation",
                    "_stage25g3f_merge_secondary_fatal_ceiling",
                ),
            ),
        ),
    ),
    ExtractionContract(
        id="grading_agents",
        parent_rel_path="grading_agents.py",
        parent_import_name="grading_agents",
        parent_module=grading_agents,
        max_parent_lines=10000,
        slices=(
            SubmoduleSlice(
                rel_path="grading/providers/json_extraction.py",
                module=json_extraction,
                symbols=("extract_json", "write_json"),
            ),
            SubmoduleSlice(
                rel_path="grading/scoring/originality_pipeline.py",
                module=originality_pipeline,
                symbols=(
                    "_phase8_clamp",
                    "_phase8_normalize_originality_evaluation",
                    "_phase8_get_layer_id",
                    "_phase8_find_layer",
                    "_phase8_layer_score",
                    "_phase8_layer_max",
                    "_phase8_add_reason",
                    "_phase8_fallback_originality_evaluation",
                    "_phase8_originality_question_type_id",
                    "_phase8_build_question_type_originality_scope_contract",
                    "_phase8_project_question_type_originality_scope",
                    "_phase8_merge_originality_feedback",
                ),
            ),
            SubmoduleSlice(
                rel_path="grading/routing/model_answer_pipeline.py",
                module=model_answer_pipeline,
                symbols=(
                    "_phase10_run_semantic_router_shadow",
                    "_phase10_run_question_demand_shadow",
                    "_phase10_subject_rubric_with_model_answer_reference",
                    "_phase10_merge_model_answer_feedback",
                ),
            ),
        ),
    ),
)


@lru_cache(maxsize=None)
def _read_source(rel_path: str) -> str:
    return (ROOT / rel_path).read_text(encoding="utf-8")


@lru_cache(maxsize=None)
def _parse_module(rel_path: str) -> ast.Module:
    return ast.parse(_read_source(rel_path), filename=rel_path)


def _top_level_def_lines(rel_path: str) -> dict[str, list[int]]:
    seen: dict[str, list[int]] = collections.defaultdict(list)
    for node in _parse_module(rel_path).body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            seen[node.name].append(node.lineno)
    return dict(seen)


def _imported_modules(rel_path: str) -> set[str]:
    imported: set[str] = set()
    for node in ast.walk(_parse_module(rel_path)):
        if isinstance(node, ast.Import):
            imported.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module)
    return imported


def test_no_self_shadowing_top_level_definitions() -> None:
    targets = [
        "bot.py",
        "grading_agents.py",
        *(str(p.relative_to(ROOT)) for p in sorted((ROOT / "grading").rglob("*.py"))),
    ]
    offenders: dict[str, dict[str, list[int]]] = {}
    for rel_path in targets:
        allowed = LEGACY_DUPLICATE_ALLOWLIST.get(rel_path, set())
        dups = {
            name: lines
            for name, lines in _top_level_def_lines(rel_path).items()
            if len(lines) > 1 and name not in allowed
        }
        if dups:
            offenders[rel_path] = dups
    assert offenders == {}


@pytest.mark.parametrize(("rel_path", "aliases"), REMOVED_WRAPPER_ALIASES, ids=lambda x: x if isinstance(x, str) else "aliases")
def test_removed_legacy_wrapper_aliases_stay_removed(
    rel_path: str,
    aliases: tuple[str, ...],
) -> None:
    source = _read_source(rel_path)
    present = [alias for alias in aliases if alias in source]
    assert present == [], f"removed wrapper aliases reappeared in {rel_path}: {present}"


@pytest.mark.parametrize("contract", EXTRACTION_CONTRACTS, ids=lambda c: c.id)
def test_extracted_submodules_own_symbols_without_cycles(
    contract: ExtractionContract,
) -> None:
    parent_defs = set(_top_level_def_lines(contract.parent_rel_path))
    for sub in contract.slices:
        inline_overlap = sorted(parent_defs & set(sub.symbols))
        assert not inline_overlap, f"{contract.parent_rel_path} redefined {inline_overlap}"
        for name in sub.symbols:
            assert getattr(contract.parent_module, name) is getattr(sub.module, name), (
                f"{contract.id}.{name} is not re-exported from {sub.rel_path}"
            )
        assert contract.parent_import_name not in _imported_modules(sub.rel_path), (
            f"circular import detected: {sub.rel_path} -> {contract.parent_import_name}"
        )

    assert len(_read_source(contract.parent_rel_path).splitlines()) < contract.max_parent_lines


def test_flattened_routing_and_prompt_contracts() -> None:
    question = "PID 제어기의 각 항의 역할과 튜닝 기준을 설명하시오."
    guidance = semantic_question_type_prompt.build_question_type_semantic_guidance(question)
    contract = semantic_question_type_prompt.build_question_type_json_contract(question)
    empty = semantic_question_type_prompt.empty_question_type_coverage(question)

    assert "[Question Type v2 평가 지침]" in guidance
    assert "[계산·설계 기준 요구 및 B/C 역할 분리 계약]" in guidance
    assert "[계산·설계 기준 요구 및 B/C 역할 분리 계약]" in contract
    assert empty["explicit_requirement_coverage"]["source"] == "fallback"

    prompt = originality_grader.build_originality_prompt("문제", "답안")
    assert "[PLAN_B_ORIGINALITY_OWNERSHIP_V1]" in prompt
    assert callable(originality_grader._PLAN_B_ORIGINAL_BUILD_ORIGINALITY_PROMPT_V1)

    assert "question_text" in inspect.signature(question_type_router.detect_question_type).parameters
    assert question_type_router.detect_question_type("열전대와 RTD를 비교하여 설명하시오.")["question_type"] == "COMPARE_SELECTION"

    hard_prompt = semantic_router_shadow._append_semantic_router_hard_contract(
        "BASE", "문제", {"demands": []}, []
    )
    assert hard_prompt.startswith("BASE") and len(hard_prompt) > len("BASE")


def test_flattened_evidence_and_formatter_contracts() -> None:
    attached = general_evidence_contract.attach_general_evidence_contract(
        {"parsed": {"general_evidence_contract": {}}}
    )
    assert isinstance(attached, dict) and "general_evidence_contract" in attached

    cv_result = control_valve_formula_checker.evaluate_control_valve_formula_check(
        answer_text="일반 텍스트",
        topic_id="unrelated_topic",
    )
    assert cv_result.get("applicable") is False

    base_layers = {"A": 2.0, "B": 4.0, "C": 5.0, "D": 3.0, "E": 1.0}
    guarded_layers, diagnostic = layer_evidence_guard.apply_layer_specific_evidence_guard(
        base_layers,
        base_layers,
        {},
        {},
        maximum_resolver=lambda layer, scores, model: 8.0,
    )
    assert isinstance(guarded_layers, dict) and isinstance(diagnostic, dict)

    assert bot.format_result("not-a-dict") == "채점 결과 형식이 올바르지 않습니다."
    assert callable(logic_check_evaluator.normalize_generic_claim_relations)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ('```json\n{"ok": true, "n": 2}\n```', {"ok": True, "n": 2}),
        ('prefix {"a": 1} suffix', {"a": 1}),
        ("not json at all", None),
    ],
)
def test_extracted_json_extraction_behavior(raw: str, expected: dict | None) -> None:
    assert json_extraction.extract_json(raw) == expected


def test_extracted_pipeline_helpers_behavior() -> None:
    normalized = originality_pipeline._phase8_normalize_originality_evaluation(
        {"originality_level": "medium", "overall_comment": "현장 적용 조건 제시"}
    )
    assert normalized.get("originality_level") in {"low", "medium", "high", "fallback"}

    merged = model_answer_pipeline._phase10_merge_model_answer_feedback(
        {"weaknesses": [], "rewrite_advice": []},
        {"reference_found": False},
    )
    assert isinstance(merged, dict)
