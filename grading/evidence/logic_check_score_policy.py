"""Fatal B/C layer score ceiling and range preservation policies for logic checks."""

from __future__ import annotations

import copy
import math
import re
from typing import Any


def _logic_normalize_layer_id(value: Any) -> str | None:
    text = str(value or "").strip().upper()

    if text in {"A", "B", "C", "D", "E"}:
        return text

    for separator in (
        ".",
        ":",
        "-",
        "_",
        " ",
    ):
        for layer_id in (
            "A",
            "B",
            "C",
            "D",
            "E",
        ):
            if text.startswith(
                layer_id + separator
            ):
                return layer_id

    return None

def _logic_finite_score(value: Any) -> float | None:
    import math

    if isinstance(value, bool):
        return None

    try:
        score = float(value)
    except (TypeError, ValueError):
        return None

    if not math.isfinite(score):
        return None

    return score

def _logic_entry_score_field(
    entry: dict[str, Any],
) -> str | None:
    preferred_fields = [
        "final_score",
        "score",
        "adjusted_score",
        "weighted_score",
        "layer_score",
        "earned_points",
        "earned",
        "points",
        "obtained",
        "value",
    ]

    for field_name in preferred_fields:
        if (
            field_name in entry
            and _logic_finite_score(
                entry.get(field_name)
            )
            is not None
        ):
            return field_name

    for field_name, value in entry.items():
        lowered = str(field_name).lower()

        if (
            "score" not in lowered
            and "point" not in lowered
            and "earned" not in lowered
        ):
            continue

        if any(
            token in lowered
            for token in [
                "max",
                "maximum",
                "cap",
                "limit",
                "before",
                "base",
                "raw",
                "possible",
                "total",
            ]
        ):
            continue

        if _logic_finite_score(value) is not None:
            return str(field_name)

    return None

def _logic_find_layer_targets(
    breakdown: Any,
) -> dict[str, tuple[Any, Any]]:
    targets: dict[str, tuple[Any, Any]] = {}

    def visit(
        value: Any,
        inherited_layer: str | None = None,
    ) -> None:
        if isinstance(value, dict):
            explicit_layer = None

            for identity_field in [
                "id",
                "layer",
                "layer_id",
                "code",
                "category",
                "name",
                "label",
                "title",
            ]:
                candidate = _logic_normalize_layer_id(
                    value.get(identity_field)
                )

                if candidate:
                    explicit_layer = candidate
                    break

            active_layer = (
                explicit_layer
                or inherited_layer
            )

            if (
                active_layer
                and active_layer not in targets
            ):
                score_field = (
                    _logic_entry_score_field(value)
                )

                if score_field:
                    targets[active_layer] = (
                        value,
                        score_field,
                    )

            for key, child in value.items():
                key_layer = (
                    _logic_normalize_layer_id(key)
                )

                if (
                    key_layer
                    and key_layer not in targets
                ):
                    if (
                        _logic_finite_score(child)
                        is not None
                    ):
                        targets[key_layer] = (
                            value,
                            key,
                        )

                    elif isinstance(child, dict):
                        score_field = (
                            _logic_entry_score_field(
                                child
                            )
                        )

                        if score_field:
                            targets[key_layer] = (
                                child,
                                score_field,
                            )

                visit(
                    child,
                    key_layer or active_layer,
                )

        elif isinstance(value, list):
            for child in value:
                visit(
                    child,
                    inherited_layer,
                )

    visit(breakdown)

    return targets

def _logic_layer_score_snapshot(
    grade: dict[str, Any],
) -> dict[str, float | None]:
    breakdown = grade.get("breakdown")
    targets = _logic_find_layer_targets(
        breakdown
    )

    snapshot: dict[str, float | None] = {}

    for layer_id in [
        "A",
        "B",
        "C",
        "D",
        "E",
    ]:
        target = targets.get(layer_id)

        if not target:
            snapshot[layer_id] = None
            continue

        container, key = target
        snapshot[layer_id] = (
            _logic_finite_score(
                container.get(key)
            )
        )

    return snapshot

def _logic_preserve_score_range_width(
    previous_range: Any,
    total_score: float,
) -> str:
    import re

    text = str(previous_range or "").strip()

    match = re.fullmatch(
        r"\s*(-?\d+(?:\.\d+)?)\s*~\s*"
        r"(-?\d+(?:\.\d+)?)\s*",
        text,
    )

    if match:
        lower = float(match.group(1))
        upper = float(match.group(2))
        half_width = max(
            0.0,
            (upper - lower) / 2.0,
        )
    else:
        half_width = 0.5

    new_lower = max(
        0.0,
        total_score - half_width,
    )
    new_upper = total_score + half_width

    return (
        f"{new_lower:.1f}~"
        f"{new_upper:.1f}"
    )

def _logic_apply_fatal_bc_score_policy(
    grade: dict[str, Any],
    logic_eval: dict[str, Any],
) -> dict[str, Any]:
    if not isinstance(grade, dict):
        return grade

    if not isinstance(logic_eval, dict):
        return grade

    fatal = bool(
        logic_eval.get(
            "fatal_error_detected"
        )
    ) or (
        str(
            logic_eval.get("verdict")
            or logic_eval.get("mode")
            or ""
        )
        .strip()
        .lower()
        == "fatal"
    )

    score_policy = logic_eval.get(
        "score_policy"
    )

    if not isinstance(score_policy, dict):
        score_policy = {}
    else:
        score_policy = dict(score_policy)

    logic_eval["score_policy"] = (
        score_policy
    )

    score_effect = str(
        score_policy.get("score_effect")
        or ""
    ).strip()

    diagnostic_only = (
        score_effect == "diagnostic_only"
        or score_policy.get(
            "direct_score_application"
        )
        is False
    )

    if diagnostic_only:
        score_policy["score_effect"] = (
            "diagnostic_only"
        )
        score_policy[
            "direct_score_application"
        ] = False
        score_policy["layer_caps"] = {}
        score_policy[
            "recommended_ceiling"
        ] = None

        logic_eval["score_policy"] = (
            score_policy
        )

        grade[
            "logic_score_adjustment"
        ] = {
            "applied": False,
            "policy": "diagnostic_only",
            "status": score_policy.get(
                "status",
                "provisional",
            ),
            "reason": (
                score_policy.get("reason")
                or (
                    "Logic 오류는 진단에만 사용하며 "
                    "calibration 전에는 점수를 변경하지 않는다."
                )
            ),
            "affected_layers": [],
            "diagnostic_focus_layers": [
                "B",
                "C",
            ],
            "preserved_layers": [
                "A",
                "B",
                "C",
                "D",
                "E",
            ],
            "direct_score_application": False,
            "direct_d_e_effect": "none",
        }

        if fatal:
            grade["grade_confidence"] = (
                "low"
            )
            grade["logic_trust_status"] = (
                "limited"
            )

        return grade

    scope = str(
        score_policy.get("scope")
        or ""
    ).strip()

    score_effect = str(
        score_policy.get("score_effect")
        or ""
    ).strip()

    theory_core_fatal = bool(
        score_policy.get(
            "theory_core_fatal_error"
        )
    )

    raw_caps = score_policy.get(
        "layer_caps"
    )

    configured_caps: dict[
        str,
        float,
    ] = {}

    if isinstance(raw_caps, dict):
        for layer_id in ("B", "C"):
            value = _logic_finite_score(
                raw_caps.get(layer_id)
            )

            if value is not None and value >= 0.0:
                configured_caps[layer_id] = value

    applicable = (
        fatal
        and theory_core_fatal
        and scope
        == "theory_core_topic_profile"
        and score_effect == "B_C_only"
        and set(configured_caps)
        == {"B", "C"}
    )

    if not applicable:
        grade[
            "logic_score_adjustment"
        ] = {
            "applied": False,
            "reason": (
                "Topic Profile에 명시된 THEORY_CORE "
                "fatal B/C cap이 없어 점수를 변경하지 않았다."
            ),
            "affected_layers": [],
            "preserved_layers": [
                "A",
                "B",
                "C",
                "D",
                "E",
            ],
            "scope": scope or "unscoped",
            "direct_d_e_effect": "none",
        }

        return grade

    targets = _logic_find_layer_targets(
        grade.get("breakdown")
    )

    before = _logic_layer_score_snapshot(
        grade
    )

    required_layers = {
        "A",
        "B",
        "C",
        "D",
        "E",
    }

    if not required_layers.issubset(
        targets
    ):
        missing = sorted(
            required_layers - set(targets)
        )

        grade[
            "logic_score_adjustment"
        ] = {
            "applied": False,
            "reason": (
                "B/C cap 적용에 필요한 layer "
                "score path를 찾지 못했다."
            ),
            "missing_layers": missing,
            "affected_layers": [],
            "preserved_layers": [
                "A",
                "D",
                "E",
            ],
            "scope": scope,
            "direct_d_e_effect": "none",
        }

        return grade

    applied_caps: dict[
        str,
        dict[str, float],
    ] = {}

    for layer_id in ("B", "C"):
        cap = configured_caps[layer_id]
        container, key = targets[layer_id]
        current = _logic_finite_score(
            container.get(key)
        )

        if current is None:
            continue

        adjusted = min(
            current,
            cap,
        )

        container[key] = round(
            adjusted,
            2,
        )

        applied_caps[layer_id] = {
            "before": round(
                current,
                2,
            ),
            "cap": round(
                cap,
                2,
            ),
            "after": round(
                adjusted,
                2,
            ),
        }

    after = _logic_layer_score_snapshot(
        grade
    )

    if any(
        after.get(layer_id) is None
        for layer_id in required_layers
    ):
        grade[
            "logic_score_adjustment"
        ] = {
            "applied": False,
            "reason": (
                "B/C cap 적용 후 layer score "
                "snapshot이 불완전하다."
            ),
            "affected_layers": [],
            "preserved_layers": [
                "A",
                "D",
                "E",
            ],
            "before": before,
            "after": after,
            "scope": scope,
            "direct_d_e_effect": "none",
        }

        return grade

    total_before = _logic_finite_score(
        grade.get("total_score")
    )

    recalculated_total = round(
        sum(
            float(after[layer_id])
            for layer_id in [
                "A",
                "B",
                "C",
                "D",
                "E",
            ]
        ),
        2,
    )

    grade["total_score"] = (
        recalculated_total
    )

    applied_cap_record = {
        "id": (
            "logic_theory_core_fatal_bc_caps"
        ),
        "reason": (
            score_policy.get("reason")
            or (
                "THEORY_CORE fatal 오류로 "
                "B/C layer cap을 적용함."
            )
        ),
        "affected_layers": [
            "B",
            "C",
        ],
        "layer_caps": {
            layer_id: round(
                configured_caps[layer_id],
                2,
            )
            for layer_id in ("B", "C")
        },
        "direct_d_e_effect": "none",
    }

    applied_caps = grade.get(
        "applied_caps"
    )

    if not isinstance(applied_caps, list):
        applied_caps = []

    applied_caps = [
        item
        for item in applied_caps
        if not (
            isinstance(item, dict)
            and item.get("id")
            == applied_cap_record["id"]
        )
    ]

    applied_caps.append(
        applied_cap_record
    )
    grade["applied_caps"] = applied_caps

    adjustment = {
        "applied": True,
        "policy": (
            "topic_profile_theory_core_fatal_B_C"
        ),
        "scope": scope,
        "reason": (
            score_policy.get("reason")
            or (
                "THEORY_CORE fatal 오류가 문제 요구의 "
                "정확한 이해와 Fact 정확성을 훼손했다."
            )
        ),
        "affected_layers": [
            "B",
            "C",
        ],
        "preserved_layers": [
            "A",
            "D",
            "E",
        ],
        "layer_caps": applied_caps
        and applied_caps[-1].get(
            "layer_caps"
        ),
        "layer_adjustments": applied_caps
        and applied_caps[-1].get(
            "layer_caps"
        ),
        "before": before,
        "after": after,
        "total_before": total_before,
        "total_after": recalculated_total,
        "recommended_ceiling": (
            score_policy.get(
                "recommended_ceiling"
            )
        ),
        "direct_d_e_effect": "none",
    }

    grade[
        "logic_score_adjustment"
    ] = adjustment

    # Canonical final writer synchronizes total_score, final_total_score,
    # score_range and every threshold flag.
    from grading.scoring.grade_score_reconciler import (
        _apply_numeric_flags,
    )

    grade = _apply_numeric_flags(grade)

    adjustment[
        "total_after"
    ] = grade.get("total_score")
    adjustment[
        "final_total_after"
    ] = grade.get(
        "final_total_score"
    )
    adjustment[
        "score_range_after"
    ] = grade.get("score_range")

    grade[
        "logic_score_adjustment"
    ] = adjustment

    return grade
