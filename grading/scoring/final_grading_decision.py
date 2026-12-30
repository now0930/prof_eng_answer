"""Single source of truth (SSOT) for final grading decision state.

Consolidates severity classification, applied numeric caps, score range,
and pass/target flags so reconciler, verdict consistency, ledger, and
output summarizer never diverge on fatal/core_error or cap semantics.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

VERSION = "final_grading_decision_v1"
MARKER = "FINAL_GRADING_DECISION_V1"

FATAL_OR_CORE_SEVERITIES: frozenset[str] = frozenset({"fatal", "core_error"})
HARD_CORRECTNESS_SEVERITIES: frozenset[str] = frozenset({"fatal", "core_error", "major"})


def _to_float(value: Any, default: float | None = None) -> float | None:
    if value is None or isinstance(value, bool):
        return default
    try:
        return float(value)
    except (TypeError, ValueError, OverflowError):
        return default


def extract_grade_contract(grade: Any, key: str) -> dict[str, Any]:
    if not isinstance(grade, dict):
        return {}
    direct = grade.get(key)
    if isinstance(direct, dict):
        return direct
    parsed = grade.get("parsed")
    if isinstance(parsed, dict) and isinstance(parsed.get(key), dict):
        return parsed[key]
    return {}


def is_fatal_or_core_severity(value: Any) -> bool:
    return str(value or "").strip().casefold() in FATAL_OR_CORE_SEVERITIES


def is_hard_correctness_severity(value: Any) -> bool:
    return str(value or "").strip().casefold() in HARD_CORRECTNESS_SEVERITIES


def logic_check_has_fatal_or_core_error(grade: Any) -> bool:
    """Unified check for fatal/core_error across all logic_check payload shapes."""
    if not isinstance(grade, dict):
        return False
    logic = (
        extract_grade_contract(grade, "logic_check_evaluation")
        or extract_grade_contract(grade, "logic_check_result")
        or extract_grade_contract(grade, "logic_check")
    )
    if not isinstance(logic, dict) or not logic:
        return False

    if logic.get("fatal") is True or logic.get("fatal_error_detected") is True:
        return True

    if is_fatal_or_core_severity(logic.get("verdict")) or is_fatal_or_core_severity(logic.get("mode")):
        return True

    findings = logic.get("findings")
    if isinstance(findings, list):
        for item in findings:
            if not isinstance(item, dict):
                continue
            for field in ("severity", "classification", "verdict"):
                if is_fatal_or_core_severity(item.get(field)):
                    return True
    return False


def applied_upper_cap(grade: Any) -> float | None:
    """Return the lowest active numeric upper cap across all authoritative cap layers."""
    if not isinstance(grade, dict):
        return None
    caps: list[float] = []

    explicit = extract_grade_contract(grade, "explicit_requirement_cap_evaluation")
    if explicit.get("applied") is True:
        cap = _to_float(explicit.get("total_cap"))
        if cap is not None:
            caps.append(cap)

    difficulty = extract_grade_contract(grade, "difficulty_ceiling_evaluation")
    if difficulty.get("cap_applied") is True:
        cap = _to_float(difficulty.get("capped_score") or difficulty.get("recommended_cap"))
        if cap is not None:
            caps.append(cap)

    verified = extract_grade_contract(grade, "verified_correctness_score_cap")
    if verified.get("score_effect") == "hard_cap":
        cap = _to_float(verified.get("cap"))
        if cap is not None:
            caps.append(cap)

    high_elig = extract_grade_contract(grade, "high_score_eligibility")
    if high_elig.get("cap_applied") is True or high_elig.get("score_effect") == "hard_cap":
        cap = _to_float(high_elig.get("cap"))
        if cap is not None:
            caps.append(cap)

    max_score = _to_float(grade.get("max_score"), 25.0) or 25.0
    for ceiling_val in (
        _to_float(grade.get("applied_ceiling")),
        _to_float(extract_grade_contract(grade, "deterministic_score").get("applied_ceiling")),
    ):
        if ceiling_val is not None and ceiling_val < max_score:
            caps.append(ceiling_val)

    return min(caps) if caps else None


@dataclass(frozen=True)
class FinalGradingDecision:
    total_score: float
    max_score: float
    applied_cap: float | None
    cap_applied: bool
    score_range: str
    fatal_or_core_error: bool
    passing_score_allowed: bool
    official_pass_score: float
    practical_target_score: float
    high_score_target: float
    official_pass_met: bool
    practical_target_met: bool
    high_score_met: bool

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": VERSION,
            "marker": MARKER,
            "total_score": self.total_score,
            "max_score": self.max_score,
            "applied_cap": self.applied_cap,
            "cap_applied": self.cap_applied,
            "score_range": self.score_range,
            "fatal_or_core_error": self.fatal_or_core_error,
            "passing_score_allowed": self.passing_score_allowed,
            "official_pass_score": self.official_pass_score,
            "practical_target_score": self.practical_target_score,
            "high_score_target": self.high_score_target,
            "official_pass_met": self.official_pass_met,
            "practical_target_met": self.practical_target_met,
            "high_score_met": self.high_score_met,
        }


def build_final_grading_decision(grade: dict[str, Any]) -> FinalGradingDecision:
    max_score = _to_float(grade.get("max_score"), 25.0) or 25.0
    raw_total = _to_float(grade.get("final_total_score"), None)
    if raw_total is None:
        raw_total = _to_float(grade.get("total_score"), 0.0) or 0.0
    cap = applied_upper_cap(grade)
    total = round(max(0.0, min(raw_total, max_score)), 2)

    cap_applied = cap is not None and total <= cap + 0.011
    if cap_applied:
        score_range = f"{total:g}점 cap 적용"
    else:
        lower = max(0.0, total - 0.5)
        upper = min(max_score, total + 0.5)
        if cap is not None:
            upper = min(upper, cap)
        score_range = f"{lower:.1f}~{upper:.1f}"

    official = _to_float(grade.get("official_pass_score"), round(max_score * 0.60, 2)) or 15.0
    practical = _to_float(grade.get("practical_target_score"), round(max_score * 0.70, 2)) or 17.5
    high = _to_float(grade.get("high_score_target"), round(max_score * 0.80, 2)) or 20.0

    fatal = logic_check_has_fatal_or_core_error(grade)
    flow_blocked = grade.get("question_flow_blocked") is True
    passing_allowed = (
        (grade.get("passing_score_allowed") is not False)
        and not fatal
        and not flow_blocked
    )
    strong_allowed = (
        (grade.get("strong_verdict_allowed") is not False)
        and passing_allowed
    )

    return FinalGradingDecision(
        total_score=total,
        max_score=max_score,
        applied_cap=cap,
        cap_applied=cap_applied,
        score_range=score_range,
        fatal_or_core_error=fatal,
        passing_score_allowed=passing_allowed,
        official_pass_score=official,
        practical_target_score=practical,
        high_score_target=high,
        official_pass_met=passing_allowed and (total >= official),
        practical_target_met=passing_allowed and (total >= practical),
        high_score_met=strong_allowed and (total >= high),
    )
