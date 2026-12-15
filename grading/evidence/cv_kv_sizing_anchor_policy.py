"""Bounded anti-false-credit physical unit & conversion precision guard for Cv/Kv sizing."""

from __future__ import annotations

import re
import unicodedata

CV_KV_SIZING_TOPIC_ID = "control_valve_sizing_cv_kv_reynolds_liquid_selection"


def _norm(value: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", value).casefold()).strip()


def evaluate_cv_kv_sizing_precision(
    anchor_id: str,
    answer_text: str,
    base_status: str,
) -> tuple[str, list[dict[str, int]]] | None:
    """Require physical unit or conversion evidence before awarding Cv/Kv anchor credit."""
    if base_status not in {"SATISFIED", "PARTIAL"}:
        return None
    full = _norm(answer_text)
    if not full:
        return None

    if anchor_id == "cv_kv_conversion_relation":
        if not re.search(
            r"1\.15[0-9]|1\.16|1\.17|0\.85[0-9]|0\.86[0-9]?|0\.87|"
            r"(?<![a-z])cv(?![a-z])\s*=\s*1\.|(?<![a-z])kv(?![a-z])\s*=\s*0\.|"
            r"환산\s*(?:계수|공식|비율)|변환\s*(?:식|계수)",
            full,
        ):
            return "MISSING", []
        return None

    if anchor_id == "cv_reference_definition_us_units":
        if not re.search(
            r"(?<![a-z])gpm(?![a-z])|(?<![a-z])psi(?![a-z])|"
            r"60\s*°?\s*f|60\s*℉|화씨|갤런|us\s*gal",
            full,
        ):
            return "MISSING", []
        return None

    if anchor_id == "kv_reference_definition_metric_units":
        if not re.search(
            r"m\s*[³3]\s*/\s*h|m\s*\^\s*3\s*/\s*h|(?<![a-z])bar(?![a-z])|"
            r"(?<![a-z])kpa(?![a-z])|kgf|°\s*c|℃|섭씨",
            full,
        ):
            return "MISSING", []
        return None

    return None
