"""Synthetic regressions for DP-flow impulse-blockage scope."""

from grading.evidence.fact_anchor_evidence_adapter import (
    evaluate_fact_anchor_requirements,
    requirement_scope_by_topic,
)
from grading.evidence.fact_anchor_scoring_exclusions import excluded_from_scoring
from grading.routing.deterministic_topic_router import route_question_topics
from grading.scoring.deterministic_primary_grader import grade_deterministically


FLOW_TOPIC = "flow_measurement_meter_principles_velocity_selection"
LEVEL_TOPIC = (
    "differential_pressure_level_measurement_density_compensation_"
    "wet_leg_dry_leg_remote_seal_error"
)
DIAGNOSTIC_QUESTIONS = (
    "차압식 유량계에서 도압관 막힘으로 발생하는 이상 및 진단 방법을 설명하라.",
    "차압식 유량계에서 도파관 막힘으로 발생하는 이상 및 진단 방법을 설명하라.",
)


def test_flow_blockage_symptoms_and_missing_diagnosis_are_held():
    symptom_only = (
        "도압관이 막히면 압력전달이 지연되거나 고정되어 영점·span 오차와 "
        "응답불량이 발생한다."
    )
    for question in DIAGNOSTIC_QUESTIONS:
        route = route_question_topics(question)
        assert route["primary_topic_id"] == FLOW_TOPIC

        anchors = evaluate_fact_anchor_requirements(
            question_text=question,
            answer_text=symptom_only,
            topic_ids=route["topic_ids"],
        )
        selection = anchors["question_contract_selections"][0]
        assert selection["mode"] == "scope_unresolved"
        assert selection["reason"] == "diagnostic_question_contract_unmatched"
        assert {row["requirement_id"] for row in anchors["requirements"]} == {
            "__question_scope__",
        }
        diagnostic = anchors["question_scope_diagnostics"][0]
        assert diagnostic["status"] == "INCOMPLETE_COMPOSITE_SCOPE"
        assert diagnostic["unsupported_facets"] == [
            "symptoms",
            "diagnostic_methods",
        ]
        assert diagnostic["evidence_status"] == "HOLD"
        assert diagnostic["held_facets"] == [
            "symptoms",
            "diagnostic_methods",
        ]
        assert diagnostic["score_effect"] == "none"
        selected_scope = requirement_scope_by_topic(anchors)
        assert "flow_dp_primary_element_conditions" not in selected_scope.get(
            FLOW_TOPIC, [],
        )

        result = grade_deterministically(
            question_text=question,
            answer_text=symptom_only,
        )
        assert result["question_scope_evaluation"]["resolved"] is False
        assert result["resolution_review"]["score_status"] == "provisional"
        assert result["resolution_review"]["reason"] == "question_scope_incomplete"
        assert result["total_score"] == 4.5
        assert result["deterministic_score"]["coverage_complete"] is False
        assert result["deterministic_score"]["coverage_incomplete_reason"] == (
            "question_scope_incomplete"
        )
        assert set(result["deterministic_score"]["score_breakdown"]) == {
            "A_structure",
            "B_requirement_completeness",
            "C_fact_correctness",
            "D_engineering_judgment",
            "E_linkage",
        }
        assert result["deterministic_score"]["score_breakdown"][
            "D_engineering_judgment"
        ] == 0.0
        assert result["deterministic_score"]["score_breakdown"]["E_linkage"] == 0.0
        assert {
            row["status"] for row in result["requirements"]
            if row["requirement_id"] == "__question_scope__"
        } == {"MISSING", "UNRESOLVED"}
        assert "flow_dp_primary_element_conditions" not in {
            row["requirement_id"] for row in result["requirements"]
        }
        assert result["verdict"] == "REVIEW_REQUIRED"


def test_formula_scope_is_scored_separately_from_unmapped_blockage_demands():
    formula_only = grade_deterministically(
        question_text="차압식 유량계의 원리와 유량 환산 시 적용조건을 설명하시오.",
        answer_text=r"Q = k\sqrt{\frac{\Delta P}{\rho}}",
        qualitative_de_mode="off",
    )
    formula_rows = {
        row["requirement_id"]: row for row in formula_only["requirements"]
    }
    assert set(formula_rows) == {"flow_dp_primary_element_conditions"}
    assert formula_rows["flow_dp_primary_element_conditions"]["status"] == "PARTIAL"
    assert formula_only["deterministic_score"]["coverage_complete"] is True
    assert formula_only["deterministic_score"]["score_breakdown"][
        "B_requirement_completeness"
    ] > 0
    assert formula_only["deterministic_score"]["score_breakdown"][
        "C_fact_correctness"
    ] > 0
    assert formula_only["symbolic_formula_evidence"][0]["unstated_conditions_inferred"] is False

    blockage = grade_deterministically(
        question_text=DIAGNOSTIC_QUESTIONS[0],
        answer_text=(
            "도압관이 막히면 압력전달이 지연되거나 고정되어 영점·span 오차와 "
            "응답불량이 발생한다."
        ),
        qualitative_de_mode="off",
    )
    assert blockage["deterministic_score"]["coverage_complete"] is False
    assert blockage["question_scope_evaluation"]["resolved"] is False
    assert blockage["resolution_review"]["score_status"] == "provisional"
    assert blockage["verdict"] == "REVIEW_REQUIRED"
    assert not {
        row["requirement_id"] for row in blockage["requirements"]
    } & {
        "flow_dp_primary_element_conditions",
        "dp_level_impulse_line_blockage_leak_bubble",
    }


def test_general_dp_flow_and_dp_level_contracts_remain_scoped():
    flow = evaluate_fact_anchor_requirements(
        question_text="차압식 유량계의 원리와 유량 환산 시 적용조건을 설명하시오.",
        answer_text="",
        topic_ids=[FLOW_TOPIC],
    )
    assert flow["question_contract_selections"][0]["mode"] == "explicit_question_contract"
    assert {row["requirement_id"] for row in flow["requirements"]} == {
        "flow_dp_primary_element_conditions",
    }

    level_question = "차압식 액위계의 원리와 밀도 보정 방법을 설명하시오."
    level_route = route_question_topics(level_question)
    assert level_route["primary_topic_id"] == LEVEL_TOPIC
    level = evaluate_fact_anchor_requirements(
        question_text=level_question,
        answer_text="",
        topic_ids=level_route["topic_ids"],
    )
    assert level["question_contract_selections"][0]["mode"] == "explicit_question_contract"
    assert {row["requirement_id"] for row in level["requirements"]} == {
        "dp_level_density_compensation",
        "dp_level_process_temperature_density_error",
    }


def test_blockage_and_freezing_anchors_remain_excluded_from_scoring():
    for anchor_id in (
        "dp_level_impulse_line_blockage_leak_bubble",
        "dp_level_impulse_line_freezing_and_heat_tracing",
    ):
        assert excluded_from_scoring(topic_id=LEVEL_TOPIC, anchor_id=anchor_id)


def test_diagnostic_question_never_selects_only_a_similar_general_contract(tmp_path):
    import json
    from grading.evidence.fact_anchor_evidence_adapter import _required_anchor_ids

    model = tmp_path / "model_answer.json"
    model.write_text(json.dumps({"expected_question_patterns": [{
        "pattern": "차압식 유량계의 원리와 측정 이상에 대해 설명하시오.",
        "required_anchor_ids": ["flow_dp_primary_element_conditions"],
    }]}, ensure_ascii=False), encoding="utf-8")
    ids, selection = _required_anchor_ids(
        tmp_path, "차압식 유량계 도압관 폐색에 따른 측정 이상과 진단 방법을 설명하시오."
    )
    assert ids == set()
    assert selection["mode"] == "scope_unresolved"
    assert selection["reason"] == "diagnostic_question_contract_unmatched"


def test_nested_latex_in_korean_prose_is_not_linear():
    from grading.evidence.canonical_claim_extractor import extract_canonical_claim_evidence

    samples = (
        r"① 기본식은 $Q = K\sqrt{\frac{\Delta P}{\rho}}$ 이다.",
        r"② $Q=K\sqrt{\frac{\Delta P}{\rho}}$이며 \Delta P=P_H-P_L로 정의한다.",
    )
    for sample in samples:
        result = extract_canonical_claim_evidence(
            sample,
            question_text="차압식 유량계의 원리를 설명하시오.",
            topic_ids=[FLOW_TOPIC],
        )
        candidates = result["symbolic_formula_candidates"]
        assert candidates
        assert all(row["relation_family"] == "square_root_pressure_difference" for row in candidates)
        assert all(row["candidate_status"] == "PARTIAL" for row in candidates)


def test_qualitative_recalculation_cannot_mark_unmapped_scope_complete(monkeypatch):
    from grading.qualitative import de_shadow

    monkeypatch.setattr(de_shadow, "evaluate_qualitative_de", lambda *a, **kw: {
        "status": "SHADOW_VALIDATED",
        "provider_calls": 0,
        "input_hash": "synthetic",
        "semantic_truth_verified": False,
        "proposed_d": 0.0,
        "proposed_e": 0.0,
        "criteria": [],
        "interview_questions": [],
    })
    grade = grade_deterministically(
        question_text=DIAGNOSTIC_QUESTIONS[0],
        answer_text="한쪽 압력 전달이 제한되어 지시가 지연된다.",
        qualitative_de_mode="argon",
        qualitative_de_llm_fn=lambda prompt: "{}",
    )
    assert grade["qualitative_de_evaluation"]["status"] == "APPLIED"
    assert grade["deterministic_score"]["coverage_complete"] is False
    assert grade["deterministic_score"]["coverage_incomplete_reason"] == "question_scope_incomplete"
    assert grade["resolution_review"]["score_status"] == "provisional"
    assert grade["verdict"] == "REVIEW_REQUIRED"
