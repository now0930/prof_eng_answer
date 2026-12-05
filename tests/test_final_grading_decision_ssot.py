"""Lock tests for FinalGradingDecision SSOT parity across grading modules."""

from __future__ import annotations

import dataclasses
import pytest

from grading.scoring import evaluation_ledger as el
from grading.scoring import final_grading_decision as fgd
from grading.scoring import grade_score_reconciler as gsr
from grading.scoring import verdict_consistency as vc


def test_final_grading_decision_is_immutable() -> None:
    decision = fgd.build_final_grading_decision({"total_score": 16.0, "max_score": 25.0})
    with pytest.raises(dataclasses.FrozenInstanceError):
        decision.total_score = 20.0  # type: ignore[misc]


def test_core_error_parity_across_reconciler_verdict_and_ledger() -> None:
    """Prevent recurrence of core_error being dropped by reconciler or ledger."""
    grade = {
        "total_score": 14.0,
        "max_score": 25.0,
        "logic_check_evaluation": {
            "findings": [
                {
                    "rule_id": "INV_CORE_SSOT_01",
                    "classification": "core_error",
                    "severity": "core_error",
                    "message": "핵심 물리 관계 오류",
                }
            ]
        },
    }
    assert fgd.logic_check_has_fatal_or_core_error(grade) is True
    assert gsr._logic_check_has_fatal(grade) is True
    assert vc._logic_fatal(grade) is True
    defects = el._verified_defects(grade)
    assert any(d.get("defect_id") == "INV_CORE_SSOT_01" for d in defects)


def test_deterministic_applied_ceiling_propagates_to_upper_cap_and_decision() -> None:
    """Prevent deterministic_score.applied_ceiling from being ignored in cap calculations."""
    grade = {
        "total_score": 14.5,
        "max_score": 25.0,
        "deterministic_score": {
            "raw_score": 19.0,
            "total_score": 14.5,
            "applied_ceiling": 14.5,
        },
    }
    assert fgd.applied_upper_cap(grade) == 14.5
    assert gsr._applied_upper_cap(grade) == 14.5

    decision = fgd.build_final_grading_decision(grade)
    assert decision.cap_applied is True
    assert decision.applied_cap == 14.5
    assert decision.score_range == "14.5점 cap 적용"


def test_passing_score_disallowed_forces_all_threshold_flags_false() -> None:
    grade = {
        "total_score": 22.0,
        "max_score": 25.0,
        "passing_score_allowed": False,
    }
    decision = fgd.build_final_grading_decision(grade)
    assert decision.passing_score_allowed is False
    assert decision.official_pass_met is False
    assert decision.practical_target_met is False
    assert decision.high_score_met is False
