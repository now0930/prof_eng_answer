from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from grading.evidence.logic_check_canonical_axis import (
    _append_unique,
    _mode_from_findings,
)


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


_OPTIONAL_FATAL_RULE_METADATA_FIELDS = (
    "error_class",
    "claim_signature",
    "anchor_refs",
    "demand_refs",
)


def _copy_optional_fatal_rule_metadata(
    finding: dict[str, Any],
    source_rule: dict[str, Any],
) -> dict[str, Any]:
    # Source-owned metadata is copied only when explicitly present.
    if not isinstance(finding, dict) or not isinstance(source_rule, dict):
        return finding

    for field_name in ("error_class", "claim_signature"):
        value = source_rule.get(field_name)
        if isinstance(value, str) and value.strip():
            finding[field_name] = value.strip()

    for field_name in ("anchor_refs", "demand_refs"):
        raw_values = source_rule.get(field_name)
        if not isinstance(raw_values, list):
            continue

        cleaned: list[str] = []
        for raw_value in raw_values:
            if not isinstance(raw_value, str):
                continue
            value = raw_value.strip()
            if value and value not in cleaned:
                cleaned.append(value)

        if cleaned:
            finding[field_name] = cleaned

    return finding



# STAGE25G3_FAIL_CLOSED_SECONDARY_PROFILE_SELECTION_V1
_SECONDARY_PROFILE_ACTIVATION_SCOPE = (
    "claim_triggered_secondary_profile_v1"
)


def _logic_answer_segment(value: str) -> str:
    text = str(value or "").replace("\r\n", "\n").replace("\r", "\n")
    marker = re.search(
        r"\[\s*답안\s*\]\s*",
        text,
        flags=re.IGNORECASE,
    )
    if marker:
        return text[marker.end():].strip()

    marker = re.search(
        r"^/grade\b.*$",
        text,
        flags=re.IGNORECASE | re.MULTILINE,
    )
    if marker:
        return text[marker.end():].strip()

    return text.strip()


def _secondary_profile_group_matches(
    answer_text: str,
    groups: Any,
) -> list[str]:
    if not isinstance(groups, list):
        return []

    matched: list[str] = []
    for index, group in enumerate(groups, start=1):
        if not isinstance(group, dict):
            continue
        group_id = str(group.get("id") or f"group_{index}").strip()
        patterns = group.get("patterns")
        if not group_id or not isinstance(patterns, list):
            continue

        for raw_pattern in patterns:
            pattern = str(raw_pattern or "").strip()
            if not pattern:
                continue
            try:
                found = re.search(
                    pattern,
                    answer_text,
                    flags=re.IGNORECASE,
                )
            except re.error:
                found = None
            if found:
                matched.append(group_id)
                break

    return matched


def _secondary_profile_rule_match(
    answer_text: str,
    rule: Any,
) -> dict[str, Any]:
    if (
        not isinstance(rule, dict)
        or str(rule.get("activation_scope") or "").strip()
        != _SECONDARY_PROFILE_ACTIVATION_SCOPE
    ):
        return {"matched": False}

    strong = _secondary_profile_group_matches(
        answer_text,
        rule.get("strong_pattern_groups"),
    )
    relation = _secondary_profile_group_matches(
        answer_text,
        rule.get("relation_pattern_groups"),
    )
    try:
        minimum = max(
            1,
            int(rule.get("min_strong_groups") or 2),
        )
    except (TypeError, ValueError, OverflowError):
        minimum = 2

    matched = len(strong) >= minimum
    if (
        not matched
        and bool(
            rule.get(
                "single_strong_requires_relation_group",
                True,
            )
        )
        and len(strong) >= 1
        and len(relation) >= 1
    ):
        matched = True

    return {
        "matched": matched,
        "rule_id": str(rule.get("id") or "").strip(),
        "strong_groups": strong,
        "relation_groups": relation,
        "strong_count": len(strong),
        "relation_count": len(relation),
    }


def _select_claim_triggered_secondary_profiles(
    answer_text: str,
    primary_topic_id: str | None,
    topic_checks: Any,
) -> list[dict[str, Any]]:
    if not isinstance(topic_checks, list):
        return []

    allowed = {
        str(row.get("topic_id") or "").strip()
        for row in topic_checks
        if isinstance(row, dict)
        and str(row.get("topic_id") or "").strip()
    }
    if not allowed:
        return []

    try:
        from grading.evidence.logic_llm_verifier import LOGIC_CHECK_PROFILE_PATH

        profile_bank = _load_json(Path(LOGIC_CHECK_PROFILE_PATH))
    except Exception:
        return []

    profiles = profile_bank.get("profiles")
    if not isinstance(profiles, list):
        return []

    answer = _logic_answer_segment(answer_text)
    if not answer:
        return []

    selected: list[dict[str, Any]] = []
    for profile in profiles:
        if not isinstance(profile, dict):
            continue
        current_topic_id = str(profile.get("topic_id") or "").strip()
        if (
            not current_topic_id
            or current_topic_id == str(primary_topic_id or "").strip()
            or current_topic_id not in allowed
            or not bool(profile.get("enabled", True))
        ):
            continue

        extraction = profile.get("secondary_profile_activation")
        rules = (
            extraction.get("rules")
            if isinstance(extraction, dict)
            else None
        )
        if not isinstance(rules, list):
            continue

        # The activation rule is the authority for secondary diagnostic
        # execution. The profile's primary score policy is not imported.
        eligible_rules = [
            rule
            for rule in rules
            if isinstance(rule, dict)
            and str(
                rule.get("score_effect_requirement")
                or ""
            ).strip()
            == "diagnostic_only"
        ]
        if not eligible_rules:
            continue

        matches = [
            _secondary_profile_rule_match(answer, rule)
            for rule in eligible_rules
        ]
        matches = [
            match
            for match in matches
            if match.get("matched")
        ]
        if not matches:
            continue

        matches.sort(
            key=lambda row: (
                -int(row.get("strong_count") or 0),
                -int(row.get("relation_count") or 0),
                str(row.get("rule_id") or ""),
            )
        )
        selected.append(
            {
                "topic_id": current_topic_id,
                "activation": matches[0],
                "score_effect": "diagnostic_only",
            }
        )

    selected.sort(
        key=lambda row: (
            -int(
                row.get("activation", {}).get("strong_count")
                or 0
            ),
            -int(
                row.get("activation", {}).get("relation_count")
                or 0
            ),
            str(row.get("topic_id") or ""),
        )
    )
    return selected[:1]


def _merge_secondary_logic_evaluations(
    primary_result: dict[str, Any],
    secondary_rows: list[dict[str, Any]],
) -> dict[str, Any]:
    result = dict(primary_result)
    primary_topic_id = str(result.get("topic_id") or "").strip()
    findings = [
        dict(row)
        for row in result.get("findings", [])
        if isinstance(row, dict)
    ]

    def identity(row: dict[str, Any], fallback: str) -> tuple[str, str]:
        return (
            str(row.get("source_topic_id") or fallback or "").strip(),
            str(
                row.get("source_rule_id")
                or row.get("rule_id")
                or row.get("id")
                or ""
            ).strip(),
        )

    seen = {
        identity(row, primary_topic_id)
        for row in findings
    }
    deductions = [
        str(value)
        for value in result.get("deduction_elements", [])
        if str(value or "").strip()
    ]
    practice = [
        str(value)
        for value in result.get("next_practice_points", [])
        if str(value or "").strip()
    ]
    evaluated = [primary_topic_id] if primary_topic_id else []
    summaries: list[dict[str, Any]] = []

    for item in secondary_rows:
        topic_id = str(item.get("topic_id") or "").strip()
        evaluation = item.get("evaluation")
        if not topic_id or not isinstance(evaluation, dict):
            continue

        if topic_id not in evaluated:
            evaluated.append(topic_id)

        merged_ids: list[str] = []
        for raw in evaluation.get("findings", []):
            if not isinstance(raw, dict):
                continue
            row = dict(raw)
            row["source_topic_id"] = topic_id
            row["secondary_profile"] = True
            key = identity(row, topic_id)
            if not key[1] or key in seen:
                continue
            seen.add(key)
            findings.append(row)
            merged_ids.append(key[1])

        for value in evaluation.get("deduction_elements", []):
            _append_unique(deductions, str(value or ""))
        for value in evaluation.get("next_practice_points", []):
            _append_unique(practice, str(value or ""))

        summaries.append(
            {
                "topic_id": topic_id,
                "mode": evaluation.get("mode"),
                "fatal_error_detected": evaluation.get(
                    "fatal_error_detected"
                ),
                "finding_count": len(
                    [
                        row
                        for row in evaluation.get("findings", [])
                        if isinstance(row, dict)
                    ]
                ),
                "merged_finding_ids": merged_ids,
                "activation": item.get("activation"),
                "score_effect": "diagnostic_only",
            }
        )

    result["findings"] = findings
    result["deduction_elements"] = deductions
    result["next_practice_points"] = practice
    result["evaluated_topic_ids"] = evaluated
    result["secondary_profile_evaluations"] = summaries
    result["secondary_profile_selection"] = {
        "version": _SECONDARY_PROFILE_ACTIVATION_SCOPE,
        "score_effect": "diagnostic_only",
        "selected_topic_ids": [
            row["topic_id"]
            for row in summaries
        ],
        "selected_count": len(summaries),
    }
    result["mode"] = _mode_from_findings(findings)

    fatal = any(
        row.get("severity") == "fatal"
        for row in findings
        if isinstance(row, dict)
    )
    major = any(
        row.get("severity") == "major"
        for row in findings
        if isinstance(row, dict)
    )
    minor = any(
        row.get("severity") in {"minor", "warn", "warning"}
        for row in findings
        if isinstance(row, dict)
    )
    result["fatal_error_detected"] = fatal

    score_policy = result.get("score_policy")
    if isinstance(score_policy, dict):
        score_policy = dict(score_policy)
        score_policy["secondary_profile_score_effect"] = "diagnostic_only"
        score_policy[
            "secondary_profile_direct_score_application"
        ] = False
        result["score_policy"] = score_policy

    if fatal:
        status = "limited"
        message = (
            "Primary 또는 진단 전용 secondary Logic Check에서 "
            "fatal이 감지되어 D/E 주장은 제한적으로 신뢰합니다."
        )
    elif major:
        status = "not_invalidated"
        message = (
            "Logic Check major gap이 있어 D/E 주장을 "
            "충분히 입증된 것으로 보지 않습니다."
        )
    elif minor:
        status = "trusted_with_notes"
        message = "Logic Check 보완 지점이 남아 있습니다."
    else:
        status = "trusted"
        message = "Logic Check finding이 없습니다."

    result["de_claim_trust_evaluation"] = {
        "enabled": bool(evaluated),
        "target_layers": ["D", "E"],
        "score_effect": "none",
        "status": status,
        "message": message,
        "rule": (
            "D/E 점수는 A/B/C/D/E scoring model에서만 산정하며 "
            "Logic Check는 D/E claim trust만 제공합니다."
        ),
    }
    return result

# STAGE25G3E_SINGLE_CALL_FULL_LOGIC_OWNER_V1
_STAGE25G3E_INTERNAL_COMPACT_SECONDARY_KEY = (
    "_stage25g3e_compact_secondary_internal_topic_id"
)


# STAGE25G3E2_INTERNAL_TRANSPORT_KEYS_FAIL_SAFE_V1
def _stage25g3e2_read_internal_transport_value(
    grade: Any,
    key: str,
    default: Any = None,
    *,
    normalize_string: bool = False,
) -> Any:
    if not isinstance(grade, dict):
        return default

    try:
        # Internal transport keys are implementation details. Bypass an
        # overridden dict-subclass get() so they cannot consume or alter
        # the public topic-routing failure boundary.
        value = dict.get(
            grade,
            key,
            default,
        )
    except Exception:
        return default

    if not normalize_string:
        return value

    try:
        return str(value or "").strip()
    except Exception:
        return default


def _stage25g3e_candidate_topic_id(
    value: Any,
    *,
    _depth: int = 0,
) -> str:
    if _depth > 8:
        return ""

    if isinstance(value, dict):
        for key in (
            "logic_check_topic_id",
            "topic_id",
            "primary_topic_id",
            "inferred_topic_id",
        ):
            candidate = value.get(key)
            if (
                isinstance(candidate, str)
                and candidate.strip()
            ):
                return candidate.strip()

        for key in (
            "topic_check",
            "profile",
            "candidate",
            "answer",
            "primary_reference",
        ):
            if key not in value:
                continue
            nested = _stage25g3e_candidate_topic_id(
                value.get(key),
                _depth=_depth + 1,
            )
            if nested:
                return nested

        for nested_value in value.values():
            nested = _stage25g3e_candidate_topic_id(
                nested_value,
                _depth=_depth + 1,
            )
            if nested:
                return nested

    elif isinstance(value, (list, tuple)):
        for item in value:
            nested = _stage25g3e_candidate_topic_id(
                item,
                _depth=_depth + 1,
            )
            if nested:
                return nested

    return ""


def _stage25g3e_compact_profile_v2(
    topic_id: str,
) -> dict[str, Any] | None:
    normalized_topic_id = str(
        topic_id or ""
    ).strip()
    if not normalized_topic_id:
        return None

    try:
        from grading.evidence.logic_llm_verifier import (
            load_logic_check_profile,
        )

        profile = load_logic_check_profile(
            normalized_topic_id
        )
    except Exception:
        return None

    if not isinstance(profile, dict):
        return None

    compact_config = profile.get(
        "compact_batch_verification"
    )
    if not isinstance(compact_config, dict):
        return None
    if compact_config.get("enabled", True) is not True:
        return None
    if compact_config.get("version") != 2:
        return None
    if compact_config.get("max_llm_calls") != 1:
        return None

    return profile


def _stage25g3e_preselect_compact_secondary(
    answer_text: str,
    primary_topic_id: str,
    topic_logic_checks: Any,
) -> tuple[list[Any], str]:
    raw_candidates = (
        _select_claim_triggered_secondary_profiles(
            answer_text,
            str(primary_topic_id or "").strip(),
            topic_logic_checks,
        )
    )
    if not isinstance(raw_candidates, list):
        return [], ""

    candidates = list(raw_candidates)
    for candidate in candidates:
        candidate_topic_id = (
            _stage25g3e_candidate_topic_id(
                candidate
            )
        )
        if (
            _stage25g3e_compact_profile_v2(
                candidate_topic_id
            )
            is None
        ):
            continue

        # One activated compact secondary owns the sole semantic LLM call.
        return [candidate], candidate_topic_id

    return candidates, ""


def _stage25g3e_multi_topic_batch_ids(
    grade: dict[str, Any],
    answer_text: str,
    primary_topic_id: str,
    topic_logic_checks: Any,
) -> list[str]:
    try:
        contract = grade.get("question_contract") if isinstance(grade, dict) else None
    except Exception:
        return []
    summary = (
        contract.get("multi_topic_grading_context_summary")
        if isinstance(contract, dict)
        else None
    )
    if not isinstance(summary, dict) or summary.get("routing_mode") != "MULTI_TOPIC":
        return []
    topic_ids = [
        str(value).strip()
        for value in summary.get("primary_topic_ids") or []
        if str(value or "").strip()
    ]
    for candidate in _select_claim_triggered_secondary_profiles(
        answer_text,
        str(primary_topic_id or "").strip(),
        topic_logic_checks,
    ):
        topic_id = _stage25g3e_candidate_topic_id(candidate)
        if topic_id and topic_id not in topic_ids:
            topic_ids.append(topic_id)
    return list(dict.fromkeys(topic_ids)) if len(set(topic_ids)) >= 2 else []


def _stage25g3e_pass_profile_evaluation() -> dict[str, Any]:
    return {
        "verdict": "pass",
        "confidence": "high",
        "reason": (
            "Primary generic semantic verifier skipped because "
            "an activated compact secondary owns the single LLM call."
        ),
        "checks": [],
        "findings": [],
        "alignments": [],
    }


# STAGE25G3F_SECONDARY_FATAL_CEILING_MERGE_V1
def _stage25g3f_merge_secondary_fatal_ceiling(
    parent_result: dict[str, Any],
    secondary_evaluation: Any,
    secondary_topic_id: str,
) -> dict[str, Any]:
    if not isinstance(parent_result, dict):
        return parent_result
    if not isinstance(secondary_evaluation, dict):
        return parent_result

    raw_findings = secondary_evaluation.get(
        "findings"
    )
    if not isinstance(raw_findings, list):
        raw_findings = []

    fatal_findings = [
        row
        for row in raw_findings
        if isinstance(row, dict)
        and str(
            row.get("severity") or ""
        ).strip().lower()
        == "fatal"
    ]
    if not fatal_findings:
        return parent_result

    candidate_ceilings: list[float] = []
    fatal_finding_ids: list[str] = []

    for row in fatal_findings:
        finding_id = str(
            row.get("id") or ""
        ).strip()
        if (
            finding_id
            and finding_id
            not in fatal_finding_ids
        ):
            fatal_finding_ids.append(
                finding_id
            )

        value = row.get(
            "recommended_ceiling"
        )
        if (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and float(value) >= 0.0
        ):
            candidate_ceilings.append(
                float(value)
            )

    secondary_policy = secondary_evaluation.get(
        "score_policy"
    )
    if not isinstance(secondary_policy, dict):
        secondary_policy = {}

    secondary_policy_ceiling = (
        secondary_policy.get(
            "recommended_ceiling"
        )
    )
    if (
        secondary_policy.get(
            "theory_core_fatal_error"
        )
        is True
        and isinstance(
            secondary_policy_ceiling,
            (int, float),
        )
        and not isinstance(
            secondary_policy_ceiling,
            bool,
        )
        and float(
            secondary_policy_ceiling
        )
        >= 0.0
    ):
        candidate_ceilings.append(
            float(
                secondary_policy_ceiling
            )
        )

    distinct_ceilings = sorted(
        set(candidate_ceilings)
    )
    if not distinct_ceilings:
        return parent_result

    secondary_ceiling = min(
        distinct_ceilings
    )

    parent_policy = parent_result.get(
        "score_policy"
    )
    if not isinstance(parent_policy, dict):
        parent_policy = {}
    else:
        parent_policy = dict(
            parent_policy
        )

    existing_ceiling = parent_policy.get(
        "recommended_ceiling"
    )
    if (
        isinstance(existing_ceiling, (int, float))
        and not isinstance(existing_ceiling, bool)
        and float(existing_ceiling) >= 0.0
    ):
        applied_ceiling = min(
            float(existing_ceiling),
            secondary_ceiling,
        )
    else:
        applied_ceiling = secondary_ceiling

    preserve_existing_direct_caps = bool(
        parent_policy.get(
            "direct_score_application"
        )
    ) and str(
        parent_policy.get(
            "score_effect"
        )
        or ""
    ).strip() == "B_C_only"

    parent_policy[
        "theory_core_fatal_error"
    ] = True
    parent_policy[
        "recommended_ceiling"
    ] = applied_ceiling
    parent_policy["reason"] = (
        str(
            parent_policy.get("reason")
            or secondary_policy.get("reason")
            or (
                "Secondary Logic Check fatal이 "
                "감지되어 총점 ceiling을 적용합니다."
            )
        ).strip()
    )
    parent_policy[
        "direct_d_e_effect"
    ] = "none"

    if not preserve_existing_direct_caps:
        parent_policy[
            "score_effect"
        ] = "none"
        parent_policy[
            "direct_score_application"
        ] = False
        parent_policy[
            "layer_caps"
        ] = {}

    previous_merge = parent_policy.get(
        "secondary_fatal_ceiling_merge"
    )
    previous_ids: list[str] = []
    previous_ceilings: list[float] = []
    previous_count = 0

    if isinstance(previous_merge, dict):
        raw_previous_ids = previous_merge.get(
            "fatal_finding_ids"
        )
        if isinstance(raw_previous_ids, list):
            previous_ids = [
                str(value)
                for value in raw_previous_ids
                if str(value).strip()
            ]

        raw_previous_ceilings = (
            previous_merge.get(
                "distinct_candidate_ceilings"
            )
        )
        if isinstance(
            raw_previous_ceilings,
            list,
        ):
            previous_ceilings = [
                float(value)
                for value in raw_previous_ceilings
                if (
                    isinstance(
                        value,
                        (int, float),
                    )
                    and not isinstance(
                        value,
                        bool,
                    )
                )
            ]

        raw_count = previous_merge.get(
            "merge_count"
        )
        if (
            isinstance(raw_count, int)
            and not isinstance(raw_count, bool)
            and raw_count >= 0
        ):
            previous_count = raw_count

    merged_ids = list(previous_ids)
    for finding_id in fatal_finding_ids:
        if finding_id not in merged_ids:
            merged_ids.append(finding_id)

    merged_candidate_ceilings = sorted(
        set(
            previous_ceilings
            + distinct_ceilings
        )
    )

    parent_policy[
        "secondary_fatal_ceiling_merge"
    ] = {
        "version": (
            "stage25g3f_secondary_fatal_"
            "ceiling_merge_v1"
        ),
        "secondary_topic_id": str(
            secondary_topic_id or ""
        ).strip(),
        "fatal_finding_ids": merged_ids,
        "fatal_finding_count": len(
            merged_ids
        ),
        "distinct_candidate_ceilings": (
            merged_candidate_ceilings
        ),
        "applied_ceiling": (
            applied_ceiling
        ),
        "applied_once_per_secondary_evaluation": (
            True
        ),
        "merge_count": previous_count + 1,
        "secondary_score_effect": str(
            secondary_policy.get(
                "score_effect"
            )
            or ""
        ).strip(),
        "secondary_direct_score_application": (
            bool(
                secondary_policy.get(
                    "direct_score_application"
                )
            )
        ),
        "parent_direct_score_application": (
            bool(
                parent_policy.get(
                    "direct_score_application"
                )
            )
        ),
        "direct_d_e_effect": "none",
    }

    parent_result[
        "score_policy"
    ] = parent_policy
    return parent_result

