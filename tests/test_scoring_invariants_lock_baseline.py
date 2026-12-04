"""End-to-end invariant lock for scoring config wiring, flag consistency,
core_error handling, and deterministic ceiling reporting (PR #67, #68 baseline).
"""

import copy

import grading_agents
import grading.routing.question_type_coverage_score_adjuster as qtcsa
import grading.scoring.difficulty_score_ceiling as dsc
import grading.scoring.explicit_requirement_cap as erc
import grading.scoring.grade_output_summarizer as gos
import grading.scoring.grade_score_reconciler as gsr
import grading.scoring.grading_config as gc
import grading.scoring.high_score_eligibility as hse
import grading.scoring.verified_correctness_score_cap as vcsc

FLAG_KEYS = (
    "official_pass_met",
    "practical_target_met",
    "average_target_met",
    "high_score_met",
)


def _make_layers(c_score: float):
    return [
        {"layer_id": "A", "score": 2.8},
        {"layer_id": "B", "score": 5.5},
        {"layer_id": "C", "score": c_score},
        {"layer_id": "D", "score": 5.8},
        {"layer_id": "E", "score": 1.9},
    ]


def test_lock_active_default_json_cap_rules_wiring():
    """Lock actual rubrics/scoring_model/default.json cap_rules execution."""
    active = gc.load_active_config()
    scoring_model = active["scoring_model"]

    expected_bands = [
        (2.5, 2.0, 0.5),
        (4.5, 3.0, 1.0),
        (6.0, 4.5, 1.5),
    ]
    for c_score, exp_d, exp_e in expected_bands:
        layers = _make_layers(c_score)
        grading_agents._phase2_apply_caps(
            layers,
            {"cap": None, "level": "three_page", "reason": ""},
            topic_cap_context=None,
            scoring_model=scoring_model,
        )
        by_id = {row["layer_id"]: row["score"] for row in layers}
        assert by_id["D"] == exp_d
        assert by_id["E"] == exp_e


def test_lock_sequential_pipeline_monotonic_and_passing_disallowed(monkeypatch):
    """Lock cross-module chain: score never increases and pass flags never revive."""
    monkeypatch.setenv("QUESTION_TYPE_COVERAGE_SCORE_MODE", "strict")
    monkeypatch.setenv("DIFFICULTY_CEILING_MODE", "strict")
    monkeypatch.setattr(
        vcsc,
        "evaluate_verified_correctness_score_cap",
        lambda _payload: {
            "version": "lock_v1",
            "applicable": True,
            "cap": 16.0,
            "reason_codes": ["verified_major_defect"],
            "source_ids": ["baseline_lock"],
            "score_effect": "hard_cap",
        },
    )

    grade = {
        "total_score": 22.0,
        "final_total_score": 22.0,
        "max_score": 25.0,
        "official_pass_score": 15.0,
        "practical_target_score": 17.5,
        "high_score_target": 20.0,
        "passing_score_allowed": False,
        "breakdown": [
            {"layer_id": "A", "score": 2.8, "max": 3.0},
            {"layer_id": "B", "score": 5.5, "max": 6.0},
            {"layer_id": "C", "score": 7.0, "max": 8.0},
            {"layer_id": "D", "score": 4.9, "max": 6.0},
            {"layer_id": "E", "score": 1.8, "max": 2.0},
        ],
        "question_type_coverage": {
            "question_type": "compare_selection",
            "name_ko": "비교·선정형",
            "overall_coverage": "weak",
            "coverage_source": "semantic",
            "sub_criteria_coverage": [{"status": "missing"}, {"status": "missing"}],
        },
        "difficulty_strategy": {
            "difficulty": "THEORY_CORE",
            "score_ceiling": 18.0,
        },
    }

    prev_score = grade["total_score"]

    def _assert_stage_invariants(current_grade: dict, prev: float) -> float:
        curr = float(current_grade["total_score"])
        assert curr <= prev
        for key in FLAG_KEYS:
            assert current_grade.get(key) is False
        return curr

    # 1) High-score eligibility cap (22.0 -> 19.99)
    grade = hse.apply_high_score_eligibility_cap(grade)
    prev_score = _assert_stage_invariants(grade, prev_score)

    # 2) Question-type coverage strict adjustment
    grade = qtcsa.apply_question_type_coverage_score_adjustment(grade)
    prev_score = _assert_stage_invariants(grade, prev_score)

    # 3) Difficulty score ceiling (strict)
    grade = dsc.apply_difficulty_score_ceiling(grade)
    prev_score = _assert_stage_invariants(grade, prev_score)

    # 4) Verified correctness score cap (-> 16.0, still above 15.0 pass line)
    grade = vcsc.apply_verified_correctness_score_cap(grade)
    prev_score = _assert_stage_invariants(grade, prev_score)
    assert prev_score == 16.0

    # 5) Explicit requirement cap flag sync
    erc._update_score_flags(grade)
    prev_score = _assert_stage_invariants(grade, prev_score)

    # 6) Reconciler numeric flag sync
    grade = gsr._apply_numeric_flags(grade)
    prev_score = _assert_stage_invariants(grade, prev_score)

    # 7) Output summarizer final rendering boundary
    payload = gos._build_payload(grade)
    assert payload["score"]["official_pass_met"] is False
    assert payload["score"]["practical_target_met"] is False
    assert payload["score"]["high_score_met"] is False

    rendered = gos._render(gos._normalise_summary(None, payload), payload)
    assert "(미달)" in rendered
    assert "(달성)" not in rendered


def test_lock_core_error_and_deterministic_ceiling_end_to_end():
    """Lock core_error severity & deterministic ceiling propagation across modules."""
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
                    "message": "INV_CORE_LOCK_01 결정론 규칙이 검출되었습니다.",
                    "correct_rule": "핵심 물리 법칙의 방향을 반대로 기술할 수 없다.",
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

    eligibility = hse.evaluate_high_score_eligibility(copy.deepcopy(grade))
    assert eligibility["eligible"] is False
    assert "major_or_fatal_correctness_defect" in eligibility["reasons"]

    reconciled = gsr._apply_numeric_flags(copy.deepcopy(grade))
    for key in FLAG_KEYS:
        assert reconciled[key] is False

    payload = gos._build_payload(reconciled)
    assert payload["logic_check"]["fatal"] is True
    assert payload["ceiling"]["cap_applied"] is True
    assert payload["score"]["score_range"] == "10.0점 cap 적용"

    rendered = gos._render(gos._normalise_summary(None, payload), payload)
    assert "점수 상한 적용" in rendered
    assert "INV_CORE_LOCK_01" in rendered
    assert "핵심 물리 법칙의 방향" in rendered
    assert "추가적인 수치 cap은 적용되지 않았습니다" not in rendered
    assert "(달성)" not in rendered


def test_lock_round2_modules_consistency_chain():
    """Lock emc_no_gain_guard, verdict_consistency, and evidence_calibration invariants."""
    import grading.scoring.emc_no_gain_guard as emc_guard
    import grading.scoring.evidence_calibration as ec
    import grading.scoring.verdict_consistency as vc

    capped, applied = emc_guard.cap_score_to_counterfactual(
        {
            "total_score": 20.0,
            "max_score": 25.0,
            "official_pass_met": False,
            "high_score_met": False,
            "passing_score_allowed": False,
        },
        clean_score_total=18.5,
        fatal_or_core_error=True,
    )
    assert applied is True
    for key in FLAG_KEYS:
        assert capped[key] is False

    grade = {
        **capped,
        "verdict": "strong",
        "confidence": "high",
        "explicit_requirement_projection_validation": {"valid": True},
        "canonical_evaluation_ledger": {
            "marker": "CANONICAL_EVALUATION_LEDGER_V1",
            "status": "ok",
            "summary": {
                "complete_assessment": True,
                "total": 1,
                "status_counts": {
                    "correct": 1,
                    "partial": 0,
                    "incorrect": 0,
                    "missing": 0,
                    "unknown": 0,
                },
                "conflict_count": 0,
                "unmatched_coverage_count": 0,
                "unresolved_verified_defect_count": 0,
            },
            "rows": [],
        },
        "logic_check_evaluation": {
            "findings": [
                {
                    "classification": "core_error",
                    "severity": "core_error",
                    "message": "핵심 오류",
                }
            ]
        },
    }
    grade = vc.enforce_final_decision_consistency(grade)
    grade = ec.apply_evidence_based_calibration(grade)

    assert grade["passing_score_allowed"] is False
    assert grade["strong_verdict_allowed"] is False
    assert grade["confidence"] == "medium"
    assert grade["final_score_status"] == "BELOW_PASS"
    for key in FLAG_KEYS:
        assert grade[key] is False


def test_lock_evaluation_ledger_core_error_chain():
    """Lock core_error propagation from evaluation_ledger through calibration and consistency."""
    import grading.scoring.evaluation_ledger as el
    import grading.scoring.evidence_calibration as ec
    import grading.scoring.verdict_consistency as vc

    grade = {
        "total_score": 20.5,
        "final_total_score": 20.5,
        "max_score": 25.0,
        "confidence": "high",
        "verdict": "strong",
        "official_pass_met": True,
        "practical_target_met": True,
        "average_target_met": True,
        "high_score_met": True,
        "explicit_requirement_projection_validation": {"valid": True},
        "question_demand_contract": {
            "question_hash": "hash_lock_core",
            "contract_marker": "QUESTION_DEMAND_CONTRACT_V1",
            "requirements": [
                {
                    "requirement_id": "req_core",
                    "requirement_text": "핵심 원리 설명",
                    "object_text": "핵심 원리",
                    "demand_kind": "explain",
                    "is_core": True,
                }
            ],
        },
        "question_type_coverage": {
            "explicit_requirement_coverage": {
                "requirements": [
                    {
                        "requirement_id": "req_core",
                        "requirement_text": "핵심 원리 설명",
                        "status": "correct",
                        "evidence": "핵심 원리 서술",
                    }
                ]
            }
        },
        "logic_check_evaluation": {
            "fatal_error_detected": True,
            "mode": "fatal",
            "findings": [
                {
                    "finding_id": "INV_CORE_LOCK_LEDGER",
                    "classification": "core_error",
                    "severity": "core_error",
                    "demand_refs": ["req_core"],
                    "message": "핵심 원리 오류",
                }
            ],
        },
    }

    grade = el.attach_canonical_evaluation_ledger(grade)
    assert grade["canonical_evaluation_ledger"]["summary"]["status_counts"]["incorrect"] == 1

    grade = vc.enforce_final_decision_consistency(grade)
    grade = ec.apply_evidence_based_calibration(grade)

    assert grade["passing_score_allowed"] is False
    assert grade["strong_verdict_allowed"] is False
    assert grade["confidence"] == "medium"
    assert grade["final_score_status"] == "BELOW_PASS"
    for key in FLAG_KEYS:
        assert grade[key] is False
