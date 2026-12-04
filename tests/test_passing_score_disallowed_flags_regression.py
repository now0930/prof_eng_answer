import grading.scoring.difficulty_score_ceiling as dsc
import grading.scoring.explicit_requirement_cap as erc
import grading.scoring.grade_score_reconciler as gsr
import grading.scoring.verified_correctness_score_cap as vcsc

FLAG_KEYS = (
    "official_pass_met",
    "practical_target_met",
    "average_target_met",
    "high_score_met",
)


def test_explicit_requirement_cap_respects_passing_score_disallowed():
    blocked = {
        "total_score": 21.0,
        "max_score": 25.0,
        "passing_score_allowed": False,
    }
    erc._update_score_flags(blocked)
    for key in FLAG_KEYS:
        assert blocked[key] is False

    allowed = {
        "total_score": 21.0,
        "max_score": 25.0,
        "passing_score_allowed": True,
    }
    erc._update_score_flags(allowed)
    for key in FLAG_KEYS:
        assert allowed[key] is True


def test_grade_score_reconciler_respects_passing_score_disallowed():
    sync_fn = getattr(gsr, "_apply_numeric_flags")
    blocked = {
        "total_score": 21.0,
        "final_total_score": 21.0,
        "max_score": 25.0,
        "passing_score_allowed": False,
    }
    result = sync_fn(blocked)
    for key in FLAG_KEYS:
        assert result[key] is False

    allowed = {
        "total_score": 21.0,
        "final_total_score": 21.0,
        "max_score": 25.0,
    }
    result_allowed = sync_fn(allowed)
    for key in FLAG_KEYS:
        assert result_allowed[key] is True


def test_difficulty_score_ceiling_respects_passing_score_disallowed(monkeypatch):
    monkeypatch.setenv("DIFFICULTY_CEILING_MODE", "strict")
    grade = {
        "total_score": 21.0,
        "final_total_score": 21.0,
        "max_score": 25.0,
        "passing_score_allowed": False,
        "difficulty_strategy": {
            "difficulty": "THEORY_CORE",
            "score_ceiling": 18.0,
        },
    }
    result = dsc.apply_difficulty_score_ceiling(grade)
    for key in FLAG_KEYS:
        assert result[key] is False


def test_verified_correctness_score_cap_respects_passing_score_disallowed(monkeypatch):
    monkeypatch.setattr(
        vcsc,
        "evaluate_verified_correctness_score_cap",
        lambda _payload: {
            "version": "test_v1",
            "version": "test_v1",
            "applicable": True,
            "cap": 18.0,
            "reason_codes": ["verified_major_defect"],
            "source_ids": ["unit_test_source"],
            "score_effect": "hard_cap",
        },
    )
    payload = {
        "total_score": 22.0,
        "final_total_score": 22.0,
        "max_score": 25.0,
        "passing_score_allowed": False,
    }
    result = vcsc.apply_verified_correctness_score_cap(payload)
    assert result["total_score"] == 18.0
    for key in FLAG_KEYS:
        assert result[key] is False
