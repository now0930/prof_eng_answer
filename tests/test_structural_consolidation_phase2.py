from __future__ import annotations

import ast
import collections
import inspect
from pathlib import Path

import bot
import grading_agents
import grading.evidence.control_valve_formula_checker as control_valve_formula_checker
import grading.evidence.general_evidence_contract as general_evidence_contract
import grading.evidence.layer_evidence_guard as layer_evidence_guard
import grading.evidence.logic_check_canonical_axis as logic_check_canonical_axis
import grading.evidence.logic_check_evaluator as logic_check_evaluator
import grading.evidence.logic_check_secondary_profiles as logic_check_secondary_profiles
import grading.providers.json_extraction as json_extraction
import grading.routing.model_answer_pipeline as model_answer_pipeline
import grading.routing.question_type_router as question_type_router
import grading.routing.semantic_question_type_prompt as semantic_question_type_prompt
import grading.routing.semantic_router_shadow as semantic_router_shadow
import grading.scoring.originality_grader as originality_grader
import grading.scoring.originality_pipeline as originality_pipeline

ROOT = Path(__file__).resolve().parents[1]


def _parse_module(rel_path: str) -> ast.Module:
    return ast.parse((ROOT / rel_path).read_text(encoding="utf-8"))


def _top_level_duplicates(path: Path) -> dict[str, list[int]]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    seen: dict[str, list[int]] = collections.defaultdict(list)
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            seen[node.name].append(node.lineno)
    return {name: lines for name, lines in seen.items() if len(lines) > 1}


def _top_level_def_names(rel_path: str) -> set[str]:
    tree = _parse_module(rel_path)
    return {
        node.name
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
    }


def _imported_module_names(rel_path: str) -> set[str]:
    tree = _parse_module(rel_path)
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imported.add(alias.name)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module)
    return imported


def test_no_self_shadowing_top_level_definitions_in_grading_agents_or_bot() -> None:
    # scripts/test_deterministic_llm_sampling.py explicitly asserts two
    # top-level clova_semantic_grade definitions in grading/providers/clova.py.
    legacy_test_pinned = {
        "grading/providers/clova.py": {"clova_semantic_grade"},
    }
    targets = [
        ROOT / "bot.py",
        ROOT / "grading_agents.py",
        *sorted((ROOT / "grading").rglob("*.py")),
    ]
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


def test_removed_legacy_wrapper_aliases_stay_removed() -> None:
    removed_aliases = {
        "bot.py": ("_ORIGINAL_FORMAT_RESULT_QTYPE_COVERAGE_V2",),
        "grading/evidence/control_valve_formula_checker.py": (
            "_CONTROL_VALVE_CORRECTNESS_PREVIOUS_EVALUATE_V2",
            "_CONTROL_VALVE_PREVIOUS_EVALUATE_NEGATION_V3",
        ),
        "grading/evidence/general_evidence_contract.py": (
            "_formula_integrity_previous_attach_general_evidence_contract",
        ),
        "grading/evidence/layer_evidence_guard.py": (
            "_LAYER_EVIDENCE_PREVIOUS_APPLY_VERIFIED_OWNER_V1",
        ),
        "grading/routing/question_type_router.py": (
            "_stage35e2_previous_detect_question_type",
        ),
        "grading/routing/semantic_question_type_prompt.py": (
            "_ORIGINAL_BUILD_QTYPE_GUIDANCE_EXPLICIT_REQ_V1",
            "_ORIGINAL_BUILD_QTYPE_JSON_CONTRACT_EXPLICIT_REQ_V1",
            "_ORIGINAL_EMPTY_QTYPE_COVERAGE_EXPLICIT_REQ_V1",
            "_ORIGINAL_BUILD_QTYPE_SEMANTIC_GUIDANCE_PLAN_A_V1",
            "_ORIGINAL_BUILD_QTYPE_JSON_CONTRACT_PLAN_A_V1",
        ),
        "grading/routing/semantic_router_shadow.py": (
            "_semantic_router_previous_append_hard_contract",
        ),
    }
    for rel_path, aliases in removed_aliases.items():
        source = (ROOT / rel_path).read_text(encoding="utf-8")
        for alias in aliases:
            assert alias not in source, f"{alias} reappeared in {rel_path}"


def test_logic_check_submodules_own_extracted_symbols_without_cycles() -> None:
    evaluator_defs = _top_level_def_names("grading/evidence/logic_check_evaluator.py")

    canonical_symbols = (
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
    )
    for name in canonical_symbols:
        assert name not in evaluator_defs, f"{name} should live in logic_check_canonical_axis"
        assert getattr(logic_check_evaluator, name) is getattr(logic_check_canonical_axis, name)

    secondary_symbols = (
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
    )
    for name in secondary_symbols:
        assert name not in evaluator_defs, f"{name} should live in logic_check_secondary_profiles"
        assert getattr(logic_check_evaluator, name) is getattr(logic_check_secondary_profiles, name)

    assert callable(logic_check_evaluator.normalize_generic_claim_relations)
    assert "grading.evidence.logic_check_evaluator" not in _imported_module_names(
        "grading/evidence/logic_check_canonical_axis.py"
    )
    assert "grading.evidence.logic_check_evaluator" not in _imported_module_names(
        "grading/evidence/logic_check_secondary_profiles.py"
    )

    evaluator_lines = len(
        (ROOT / "grading/evidence/logic_check_evaluator.py")
        .read_text(encoding="utf-8")
        .splitlines()
    )
    assert evaluator_lines < 4000


def test_grading_agents_submodules_own_extracted_symbols_without_cycles() -> None:
    agents_defs = _top_level_def_names("grading_agents.py")

    json_symbols = ("extract_json", "write_json")
    for name in json_symbols:
        assert name not in agents_defs, f"{name} should live in json_extraction"
        assert getattr(grading_agents, name) is getattr(json_extraction, name)

    originality_symbols = (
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
    )
    for name in originality_symbols:
        assert name not in agents_defs, f"{name} should live in originality_pipeline"
        assert getattr(grading_agents, name) is getattr(originality_pipeline, name)

    model_answer_symbols = (
        "_phase10_run_semantic_router_shadow",
        "_phase10_run_question_demand_shadow",
        "_phase10_subject_rubric_with_model_answer_reference",
        "_phase10_merge_model_answer_feedback",
    )
    for name in model_answer_symbols:
        assert name not in agents_defs, f"{name} should live in model_answer_pipeline"
        assert getattr(grading_agents, name) is getattr(model_answer_pipeline, name)

    for rel_path in (
        "grading/providers/json_extraction.py",
        "grading/scoring/originality_pipeline.py",
        "grading/routing/model_answer_pipeline.py",
    ):
        assert "grading_agents" not in _imported_module_names(rel_path)

    agents_lines = len((ROOT / "grading_agents.py").read_text(encoding="utf-8").splitlines())
    assert agents_lines < 10000


def test_flattened_semantic_question_type_prompt_preserves_all_contract_layers() -> None:
    question = "PID 제어기의 각 항의 역할과 튜닝 기준을 설명하시오."
    guidance = semantic_question_type_prompt.build_question_type_semantic_guidance(question)
    contract = semantic_question_type_prompt.build_question_type_json_contract(question)
    empty = semantic_question_type_prompt.empty_question_type_coverage(question)

    assert "[Question Type v2 평가 지침]" in guidance
    assert "[계산·설계 기준 요구 및 B/C 역할 분리 계약]" in guidance
    assert "[계산·설계 기준 요구 및 B/C 역할 분리 계약]" in contract
    assert "explicit_requirement_coverage" in empty
    assert empty["explicit_requirement_coverage"]["source"] == "fallback"


def test_flattened_prompt_and_router_contracts_remain_intact() -> None:
    prompt = originality_grader.build_originality_prompt("문제", "답안")
    assert "[PLAN_B_ORIGINALITY_OWNERSHIP_V1]" in prompt
    assert callable(originality_grader._PLAN_B_ORIGINAL_BUILD_ORIGINALITY_PROMPT_V1)

    sig = inspect.signature(question_type_router.detect_question_type)
    assert "question_text" in sig.parameters
    detected = question_type_router.detect_question_type("열전대와 RTD를 비교하여 설명하시오.")
    assert detected["question_type"] == "COMPARE_SELECTION"

    hard_prompt = semantic_router_shadow._append_semantic_router_hard_contract(
        "BASE", "문제", {"demands": []}, []
    )
    assert hard_prompt.startswith("BASE")
    assert len(hard_prompt) > len("BASE")


def test_flattened_evidence_and_formatter_contracts_remain_intact() -> None:
    attached = general_evidence_contract.attach_general_evidence_contract(
        {"parsed": {"general_evidence_contract": {}}}
    )
    assert isinstance(attached, dict)
    assert "general_evidence_contract" in attached

    cv_result = control_valve_formula_checker.evaluate_control_valve_formula_check(
        answer_text="일반 텍스트",
        topic_id="unrelated_topic",
    )
    assert isinstance(cv_result, dict)
    assert cv_result.get("applicable") is False

    guarded_layers, diagnostic = layer_evidence_guard.apply_layer_specific_evidence_guard(
        {"A": 2.0, "B": 4.0, "C": 5.0, "D": 3.0, "E": 1.0},
        {"A": 2.0, "B": 4.0, "C": 5.0, "D": 3.0, "E": 1.0},
        {},
        {},
        maximum_resolver=lambda layer, scores, model: 8.0,
    )
    assert isinstance(guarded_layers, dict)
    assert isinstance(diagnostic, dict)

    assert bot.format_result("not-a-dict") == "채점 결과 형식이 올바르지 않습니다."


def test_extracted_json_extraction_and_pipeline_helpers_behavior() -> None:
    assert json_extraction.extract_json('```json\n{"ok": true, "n": 2}\n```') == {
        "ok": True,
        "n": 2,
    }
    assert json_extraction.extract_json('prefix {"a": 1} suffix') == {"a": 1}
    assert json_extraction.extract_json("not json at all") is None

    normalized = originality_pipeline._phase8_normalize_originality_evaluation(
        {"originality_level": "medium", "overall_comment": "현장 적용 조건 제시"}
    )
    assert isinstance(normalized, dict)
    assert normalized.get("originality_level") in {"low", "medium", "high", "fallback"}

    merged = model_answer_pipeline._phase10_merge_model_answer_feedback(
        {"weaknesses": [], "rewrite_advice": []},
        {"reference_found": False},
    )
    assert isinstance(merged, dict)
