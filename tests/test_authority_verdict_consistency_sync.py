"""Cross-module consistency checks aligned with FinalGradingDecision SSOT (#60)."""

from __future__ import annotations

import pytest

from grading.scoring.final_grading_decision import build_final_grading_decision
from grading.scoring.telegram_formatter import _format_result_core
from grading.scoring.verdict_consistency import (
    enforce_final_decision_consistency,
    enforce_final_score_status_narrative_consistency,
)


def _blank_summary(*_args, **_kwargs) -> str:
    return ""


@pytest.mark.parametrize(
    "extra",
    [
        {"question_flow_blocked": True},
        {
            "logic_check_evaluation": {
                "fatal_error_detected": True,
                "findings": [{"severity": "fatal", "message": "핵심 부호 반전"}],
            }
        },
        {
            "logic_check_evaluation": {
                "findings": [{"severity": "core_error", "message": "핵심 공식 오류"}],
            }
        },
    ],
)
def test_verdict_consistency_and_ssot_block_pass_flags(extra: dict) -> None:
    payload = {
        "total_score": 21.0,
        "final_total_score": 21.0,
        "max_score": 25.0,
        "official_pass_met": True,
        "practical_target_met": True,
        "average_target_met": True,
        "high_score_met": True,
        **extra,
    }
    decision = build_final_grading_decision(payload)
    out = enforce_final_decision_consistency(payload)

    assert decision.passing_score_allowed is False
    assert decision.official_pass_met is False
    assert decision.practical_target_met is False
    assert decision.high_score_met is False

    assert out["official_pass_met"] is False
    assert out["practical_target_met"] is False
    assert out["average_target_met"] is False
    assert out["high_score_met"] is False
    assert out["final_score_status"] == "BELOW_PASS"
    assert out["score_status"] == "BELOW_PASS"


def test_strong_verdict_disallowed_clears_only_high_score_met_when_passing_allowed() -> None:
    payload = {
        "total_score": 21.0,
        "final_total_score": 21.0,
        "max_score": 25.0,
        "passing_score_allowed": True,
        "strong_verdict_allowed": False,
        "official_pass_met": True,
        "practical_target_met": True,
        "high_score_met": True,
    }
    out = enforce_final_decision_consistency(payload)

    assert out["official_pass_met"] is True
    assert out["practical_target_met"] is True
    assert out["average_target_met"] is True
    assert out["high_score_met"] is False


@pytest.mark.parametrize(
    "marker",
    ["DETERMINISTIC_GRADING_PRIMARY_V1", "LEGACY_GRADER_V1"],
)
@pytest.mark.parametrize(
    "extra",
    [
        {"question_flow_blocked": True},
        {
            "logic_check_evaluation": {
                "findings": [{"severity": "core_error", "message": "핵심 물리법칙 위배"}],
            }
        },
        {
            "logic_check_evaluation": {
                "fatal_error_detected": True,
                "findings": [{"severity": "fatal", "message": "치명 오류"}],
            }
        },
    ],
)
def test_telegram_formatter_displays_unmet_on_core_error_or_flow_blocked(
    marker: str,
    extra: dict,
) -> None:
    payload = {
        "marker": marker,
        "total_score": 21.0,
        "final_total_score": 21.0,
        "max_score": 25.0,
        "official_pass_met": True,
        "practical_target_met": True,
        "high_score_met": True,
        **extra,
    }
    rendered = _format_result_core(payload, summarize_fn=_blank_summary)

    assert "15점 (미달)" in rendered
    assert "17.5점 (미달)" in rendered
    assert "20점 (미달)" in rendered
    assert "달성" not in rendered.split("[항목별")[0]


def test_ssot_and_verdict_consistency_agree_on_cap_applied_payload() -> None:
    payload = {
        "total_score": 13.0,
        "final_total_score": 13.0,
        "max_score": 25.0,
        "applied_ceiling": 13.0,
        "explicit_requirement_cap_evaluation": {
            "applied": True,
            "total_cap": 13.0,
        },
    }
    decision = build_final_grading_decision(payload)
    out = enforce_final_score_status_narrative_consistency(payload)

    assert decision.cap_applied is True
    assert decision.applied_cap == 13.0
    assert decision.official_pass_met is False
    assert out["official_pass_met"] is False
    assert out["practical_target_met"] is False
    assert out["high_score_met"] is False
    assert out["final_score_status"] == "BELOW_PASS"
