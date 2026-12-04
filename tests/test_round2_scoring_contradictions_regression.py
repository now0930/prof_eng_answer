import grading.scoring.emc_no_gain_guard as emc_guard
import grading.scoring.evidence_calibration as ec
import grading.scoring.verdict_consistency as vc

FLAG_KEYS = (
    "official_pass_met",
    "practical_target_met",
    "average_target_met",
    "high_score_met",
)


def test_emc_no_gain_guard_blocks_practical_target_when_fatal_or_unpassed():
    base_score = {
        "total_score": 20.0,
        "max_score": 25.0,
        "official_pass_met": False,
        "high_score_met": False,
        "verdict": "NEEDS_CORRECTION",
    }
    capped_fatal, applied = emc_guard.cap_score_to_counterfactual(
        base_score,
        clean_score_total=18.5,
        fatal_or_core_error=True,
    )
    assert applied is True
    assert capped_fatal["total_score"] == 18.5
    assert capped_fatal["verdict"] == "NEEDS_CORRECTION"
    for key in FLAG_KEYS:
        assert capped_fatal[key] is False

    nonfatal_unpassed = {
        "total_score": 20.0,
        "max_score": 25.0,
        "official_pass_met": False,
        "high_score_met": False,
        "verdict": "FAIL",
    }
    capped_unpassed, applied2 = emc_guard.cap_score_to_counterfactual(
        nonfatal_unpassed,
        clean_score_total=18.0,
        fatal_or_core_error=False,
    )
    assert applied2 is True
    for key in FLAG_KEYS:
        assert capped_unpassed[key] is False


def test_verdict_consistency_handles_core_error_and_passing_score_disallowed():
    core_error_payload = {
        "total_score": 18.0,
        "final_total_score": 18.0,
        "max_score": 25.0,
        "verdict": "strong",
        "confidence": "high",
        "official_pass_met": True,
        "practical_target_met": True,
        "average_target_met": True,
        "high_score_met": False,
        "logic_check_evaluation": {
            "findings": [
                {
                    "classification": "core_error",
                    "severity": "core_error",
                    "message": "핵심 물리 관계 오류",
                }
            ]
        },
    }
    enforced = vc.enforce_final_decision_consistency(core_error_payload)
    assert enforced["passing_score_allowed"] is False
    assert enforced["strong_verdict_allowed"] is False
    assert enforced["confidence"] == "medium"
    assert enforced["final_score_status"] == "BELOW_PASS"
    for key in FLAG_KEYS:
        assert enforced[key] is False

    provisional_payload = {
        "total_score": 19.0,
        "final_total_score": 19.0,
        "max_score": 25.0,
        "passing_score_allowed": False,
        "official_pass_met": True,
        "practical_target_met": True,
        "average_target_met": True,
        "high_score_met": False,
    }
    synced = vc.enforce_final_decision_consistency(provisional_payload)
    assert synced["final_score_status"] == "BELOW_PASS"
    for key in FLAG_KEYS:
        assert synced[key] is False


def test_evidence_calibration_handles_core_error_and_passing_disallowed():
    perfect_ledger = {
        "marker": "CANONICAL_EVALUATION_LEDGER_V1",
        "status": "ok",
        "summary": {
            "complete_assessment": True,
            "total": 2,
            "status_counts": {
                "correct": 2,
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
    }

    passing_blocked = {
        "total_score": 21.0,
        "confidence": "high",
        "verdict": "strong",
        "passing_score_allowed": False,
        "explicit_requirement_projection_validation": {"valid": True},
        "canonical_evaluation_ledger": perfect_ledger,
    }
    cal_blocked = ec.apply_evidence_based_calibration(passing_blocked)
    assert cal_blocked["strong_verdict_allowed"] is False
    assert cal_blocked["verdict"] == "needs_correction"

    core_error_grade = {
        "total_score": 21.0,
        "confidence": "high",
        "verdict": "strong",
        "explicit_requirement_projection_validation": {"valid": True},
        "canonical_evaluation_ledger": perfect_ledger,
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
    cal_core = ec.apply_evidence_based_calibration(core_error_grade)
    assert cal_core["evidence_based_calibration"]["fatal_error"] is True
    assert cal_core["confidence"] == "medium"
    assert cal_core["strong_verdict_allowed"] is False
