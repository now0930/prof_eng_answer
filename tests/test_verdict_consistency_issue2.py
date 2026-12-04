from grading.scoring.verdict_consistency import (
    enforce_final_decision_consistency,
)


def test_fatal_error_keeps_pass_flags_false_after_score_consistency():
    payload = {
        "total_score": 16.5,
        "final_total_score": 16.5,
        "max_score": 25.0,
        "official_pass_met": True,
        "practical_target_met": False,
        "average_target_met": True,
        "high_score_met": False,
        "logic_check_evaluation": {
            "fatal_error_detected": True,
            "findings": [
                {
                    "severity": "fatal",
                    "message": "핵심 공식 부호 반전",
                }
            ],
        },
        "summary": "정확한 Fact를 기반으로 잘 서술했습니다.",
    }
    out = enforce_final_decision_consistency(payload)
    assert out["passing_score_allowed"] is False
    assert out["official_pass_met"] is False
    assert out["practical_target_met"] is False
    assert out["average_target_met"] is False
    assert out["high_score_met"] is False
    assert out["final_score_status"] == "BELOW_PASS"
    assert out["score_status"] == "BELOW_PASS"


def test_rejected_keyword_explanation_blocks_positive_accuracy_narrative():
    payload = {
        "total_score": 18.0,
        "final_total_score": 18.0,
        "max_score": 25.0,
        "summary": "핵심 사실이 정확하게 설명되었습니다.",
        "strengths": ["정확하게 설명한 점이 우수함"],
        "keyword_explanation_evaluation": {
            "score_effect": "none",
            "authority": "diagnostic_only",
            "items": [
                {
                    "requirement_id": "REQ-1",
                    "mention_status": "MENTIONED",
                    "explanation_status": "REJECTED",
                }
            ],
        },
    }
    out = enforce_final_decision_consistency(payload)
    assert out["final_consistency_evaluation"]["structured_accuracy_conflict"] is True
    assert "keyword_explanation_evaluation.items" in out["final_consistency_evaluation"]["conflict_sources"]
    assert "정확성 보완이 필요합니다" in out["summary"]
    assert "정확성 보완이 필요합니다" in out["strengths"][0]
