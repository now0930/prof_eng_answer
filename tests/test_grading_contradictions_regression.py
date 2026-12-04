import grading.routing.question_type_coverage_score_adjuster as qtcsa
import grading.scoring.deterministic_primary_grader as dpg
import grading.scoring.grade_output_summarizer as gos
import grading.scoring.high_score_eligibility as hse

FLAG_KEYS = (
    "official_pass_met",
    "practical_target_met",
    "average_target_met",
    "high_score_met",
)


def test_high_score_eligibility_respects_passing_score_disallowed():
    payload = {
        "total_score": 21.0,
        "final_total_score": 21.0,
        "max_score": 25.0,
        "passing_score_allowed": False,
        "breakdown": [
            {"layer_id": "A", "score": 2.5, "max": 3.0},
            {"layer_id": "B", "score": 5.5, "max": 6.0},
            {"layer_id": "C", "score": 6.5, "max": 8.0},
            {"layer_id": "D", "score": 4.5, "max": 6.0},
            {"layer_id": "E", "score": 2.0, "max": 2.0},
        ],
    }
    result = hse.apply_high_score_eligibility_cap(payload)
    assert result["high_score_eligibility"]["cap_applied"] is True
    assert result["total_score"] == 19.99
    for key in FLAG_KEYS:
        assert result[key] is False


def test_high_score_eligibility_treats_core_error_as_hard_defect():
    grade = {
        "logic_check_evaluation": {
            "fatal_error_detected": True,
            "mode": "fatal",
            "findings": [
                {
                    "classification": "core_error",
                    "severity": "core_error",
                    "message": "핵심 관계 오류",
                }
            ],
        },
        "breakdown": [
            {"layer_id": "A", "score": 3.0, "max": 3.0},
            {"layer_id": "B", "score": 6.0, "max": 6.0},
            {"layer_id": "C", "score": 7.0, "max": 8.0},
            {"layer_id": "D", "score": 5.0, "max": 6.0},
            {"layer_id": "E", "score": 2.0, "max": 2.0},
        ],
    }
    decision = hse.evaluate_high_score_eligibility(grade)
    assert decision["eligible"] is False
    assert "major_or_fatal_correctness_defect" in decision["reasons"]


def test_question_type_adjuster_respects_passing_disallowed_and_syncs_average_target(monkeypatch):
    monkeypatch.setenv("QUESTION_TYPE_COVERAGE_SCORE_MODE", "strict")
    coverage = {
        "question_type": "compare_selection",
        "name_ko": "비교·선정형",
        "overall_coverage": "weak",
        "coverage_source": "semantic",
        "sub_criteria_coverage": [{"status": "missing"}, {"status": "missing"}],
    }

    blocked = {
        "total_score": 18.0,
        "final_total_score": 18.0,
        "max_score": 25.0,
        "official_pass_score": 15.0,
        "practical_target_score": 17.5,
        "high_score_target": 20.0,
        "passing_score_allowed": False,
        "average_target_met": True,
        "question_type_coverage": coverage,
    }
    res_blocked = qtcsa.apply_question_type_coverage_score_adjustment(blocked)
    assert res_blocked["total_score"] < 18.0
    for key in FLAG_KEYS:
        assert res_blocked[key] is False

    allowed = {
        "total_score": 17.6,
        "final_total_score": 17.6,
        "max_score": 25.0,
        "official_pass_score": 15.0,
        "practical_target_score": 17.5,
        "high_score_target": 20.0,
        "official_pass_met": True,
        "practical_target_met": True,
        "average_target_met": True,
        "high_score_met": False,
        "question_type_coverage": coverage,
    }
    res_allowed = qtcsa.apply_question_type_coverage_score_adjustment(allowed)
    assert res_allowed["total_score"] < 17.5
    assert res_allowed["practical_target_met"] is False
    assert res_allowed["average_target_met"] is False


def test_summarizer_handles_core_error_and_deterministic_ceiling_cap():
    grade = {
        "total_score": 10.0,
        "final_total_score": 10.0,
        "max_score": 25.0,
        "passing_score_allowed": False,
        "deterministic_score": {
            "raw_score": 18.5,
            "total_score": 10.0,
            "applied_ceiling": 10.0,
        },
        "logic_check_evaluation": {
            "fatal_error_detected": True,
            "mode": "fatal",
            "findings": [
                {
                    "classification": "core_error",
                    "severity": "core_error",
                    "message": "INV_CORE_01 결정론 규칙이 검출되었습니다.",
                    "correct_rule": "감쇠비 ζ<1일 때 부족감쇠로 진동 응답이 발생한다.",
                }
            ],
        },
    }

    payload = gos._build_payload(grade)
    assert payload["logic_check"]["fatal"] is True
    assert payload["ceiling"]["cap_applied"] is True
    assert payload["score"]["score_range"] == "10.0점 cap 적용"

    summary = gos._normalise_base_summary(None, payload)
    assert "점수 상한 적용" in summary["headline"]
    assert "추가적인 수치 cap은 적용되지 않았습니다" not in summary["overall"]
    assert any("INV_CORE_01" in reason for reason in summary["key_reasons"])
    assert any("감쇠비" in item for item in summary["improvements"])

    rendered = gos._render_base(summary, payload)
    assert "점수 상한 적용" in rendered
    assert "감쇠비" in rendered


def test_deterministic_primary_grader_bounds_score_range_by_binding_ceiling(monkeypatch):
    monkeypatch.setattr(
        dpg,
        "route_question_topics",
        lambda _q: {
            "status": "ROUTED",
            "primary_topic_id": "test_topic",
            "topic_ids": ["test_topic"],
            "candidates": [],
        },
    )
    monkeypatch.setattr(
        dpg,
        "extract_canonical_claim_evidence",
        lambda _a, **_kw: {
            "marker": "M",
            "canonical_evidence": {"claims": [], "summary": {"claim_count": 0}},
            "unresolved_spans": [],
            "symbolic_formula_candidates": [],
        },
    )
    monkeypatch.setattr(dpg, "evaluate_quantity_dimension_consistency", lambda _e: {"violations": []})
    monkeypatch.setattr(dpg, "evaluate_engineering_invariants", lambda _a, **_kw: {"violations": []})
    monkeypatch.setattr(dpg, "evaluate_cross_topic_question", lambda **_kw: None)
    monkeypatch.setattr(
        dpg,
        "evaluate_fact_anchor_requirements",
        lambda **_kw: {"question_contract_selections": [], "question_scope_diagnostics": []},
    )
    monkeypatch.setattr(dpg, "requirement_scope_by_topic", lambda _fa: {})
    monkeypatch.setattr(
        dpg,
        "evaluate_deterministic_requirements",
        lambda **_kw: {"requirements": [], "summary": {"MISSING": 0}, "findings": [], "fatal_or_core_error": False},
    )
    monkeypatch.setattr(dpg, "augment_requirement_evaluation", lambda req, _fa: req)
    monkeypatch.setattr(
        dpg,
        "calculate_deterministic_score",
        lambda _req, **_kw: {
            "decision": "SCORED",
            "total_score": 14.5,
            "raw_score": 18.0,
            "applied_ceiling": 14.5,
            "score_breakdown": {
                "A_structure": 2.5,
                "B_requirement_completeness": 4.0,
                "C_fact_correctness": 6.0,
                "D_engineering_judgment": 4.0,
                "E_linkage": 1.5,
            },
            "verdict": "FAIL",
            "official_pass_met": False,
            "high_score_met": False,
            "pass_evidence_eligible": False,
        },
    )

    result = dpg.grade_deterministically(
        question_text="테스트 질문",
        answer_text="테스트 답안",
        qualitative_de_mode="off",
    )
    assert result["total_score"] == 14.5
    assert result["score_range"] == "14.0~14.5"
