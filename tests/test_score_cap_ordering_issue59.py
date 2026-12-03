import json
from grading.scoring.difficulty_score_ceiling import apply_difficulty_score_ceiling
from grading.scoring.emc_no_gain_guard import cap_score_to_counterfactual
from grading.scoring.grade_score_reconciler import reconcile_grade_score
from grading.scoring.high_score_eligibility import apply_high_score_eligibility_cap
from grading.scoring.verified_correctness_score_cap import apply_verified_correctness_score_cap


def test_difficulty_ceiling_does_not_raise_lower_coverage_adjusted_score(monkeypatch):
    monkeypatch.setenv("DIFFICULTY_CEILING_MODE", "strict")
    grade = {
        "total_score": 19.0,
        "max_score": 25.0,
        "difficulty_strategy": {
            "difficulty": "THEORY_CORE",
            "topic_id": "second_order_system",
            "default_score_ceiling": 17.5,
        },
        "question_type_coverage_score_adjustment": {
            "mode": "strict",
            "applied": True,
            "adjusted_score": 16.0,
        },
    }
    out = apply_difficulty_score_ceiling(grade, answer_text="전달함수 감쇠비 극점 오버슈트 튜닝")
    assert out["total_score"] == 16.0
    assert out["final_total_score"] == 16.0
    assert out["difficulty_ceiling_evaluation"]["cap_applied"] is False
    assert out["practical_target_met"] is False


def test_difficulty_ceiling_preserves_fractional_score_range_and_applied_caps(monkeypatch):
    monkeypatch.setenv("DIFFICULTY_CEILING_MODE", "strict")
    grade = {
        "total_score": 19.0,
        "max_score": 25.0,
        "difficulty_strategy": {
            "difficulty": "STABLE",
            "topic_id": "rtd",
            "default_score_ceiling": 17.5,
        },
    }
    out = apply_difficulty_score_ceiling(grade)
    assert out["total_score"] == 17.5
    assert out["score_range"] == "17.5~17.5"
    assert out["difficulty_ceiling_evaluation"]["cap_applied"] is True
    assert any(c.get("type") == "difficulty_score_ceiling" for c in out.get("applied_caps", []))


def test_reconciler_cannot_bypass_verified_major_core_cap():
    grade = {
        "total_score": 21.0,
        "max_score": 25.0,
        "uncapped_total_score": 21.0,
        "canonical_evaluation_ledger": {
            "rows": [{"requirement_id": "REQ-1", "is_core": True, "status": "incorrect"}]
        },
        "general_evidence_contract": {
            "defects": [
                {
                    "id": "D-1",
                    "defect_type": "correctness_error",
                    "severity": "major",
                    "requirement_id": "REQ-1",
                }
            ]
        },
    }
    capped = apply_verified_correctness_score_cap(grade)
    assert capped["total_score"] == 17.4
    assert capped["practical_target_met"] is False

    def fake_llm(_prompt: str) -> str:
        return json.dumps({
            "fatal_logic_error": False,
            "cap_decision": "remove",
            "demand_alignment": "full",
            "question_type_decision": "keep",
            "suggested_question_type": "UNKNOWN",
            "confidence": "high",
            "reason": "test remove",
        })

    reconciled = reconcile_grade_score(parsed=capped, raw_text="test", call_llm_fn=fake_llm)
    assert reconciled["total_score"] == 17.4
    assert reconciled["final_total_score"] == 17.4
    assert reconciled["score_range"] == "17.4점 cap 적용"
    assert reconciled["practical_target_met"] is False


def test_high_score_eligibility_cap_updates_flags_and_survives_reconciler():
    grade = {
        "total_score": 21.5,
        "max_score": 25.0,
        "uncapped_total_score": 21.5,
        "high_score_met": True,
        "breakdown": [
            {"layer_id": "A", "score": 3.0, "max": 3.0},
            {"layer_id": "B", "score": 5.5, "max": 6.0},
            {"layer_id": "C", "score": 6.5, "max": 8.0},
            {"layer_id": "D", "score": 4.5, "max": 6.0},
            {"layer_id": "E", "score": 2.0, "max": 2.0},
        ],
    }
    capped = apply_high_score_eligibility_cap(grade)
    assert capped["total_score"] == 19.99
    assert capped["high_score_met"] is False


def test_emc_no_gain_guard_syncs_flags_and_applied_caps():
    score = {
        "total_score": 18.0,
        "max_score": 25.0,
        "official_pass_met": True,
        "practical_target_met": True,
        "high_score_met": False,
    }
    capped, changed = cap_score_to_counterfactual(
        score,
        clean_score_total=16.5,
        fatal_or_core_error=False,
    )
    assert changed is True
    assert capped["total_score"] == 16.5
    assert capped["final_total_score"] == 16.5
    assert capped["practical_target_met"] is False
    assert capped["average_target_met"] is False
    assert any(c.get("type") == "emc_no_gain_guard" for c in capped.get("applied_caps", []))
