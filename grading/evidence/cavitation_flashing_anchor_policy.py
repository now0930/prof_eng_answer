"""Bounded Korean/LaTeX evidence and cavitation-only scope policy."""

from __future__ import annotations

import re
import unicodedata

CAVITATION_FLASHING_TOPIC_ID = (
    "control_valve_cavitation_flashing_choked_flow_damage_prevention"
)

_STATUS_RANK = {"MISSING": 0, "PARTIAL": 1, "SATISFIED": 2}

_CAVITATION_ONLY_ANCHORS = frozenset({
    "cavitation_classification",
    "vapor_formation_condition",
    "downstream_pressure_recovery",
    "pressure_drop_staging_prevention",
    "higher_fl_low_recovery_selection",
})

_NON_CAVITATION_ONLY_CUE_RE = re.compile(
    r"플래싱|flashing|초크|choked|차이|비교|"
    r"(?<![a-z])(?:reducer|expander|fp|flp)(?![a-z])"
)

_FORMATION_PAT = re.compile(
    r"(?:포화\s*증기압\s*이하|증기압\s*이하.{0,12}(?:기포|기화|발생|저하)|"
    r"p_?\{?vc\}?\s*(?:<=|≤|<|\\leq|\\le)\s*p_?\{?v\}?|"
    r"p_?\{?(?:1|vc)\}?.{0,12}(?:→|->)\s*p_?\{?v\}?|"
    r"p_?\{?vc\}?.{0,14}(?:증기압|p_?\{?v\}?).{0,8}(?:이하|낮|작))"
)
_COLLAPSE_PAT = re.compile(
    r"(?:(?:압력\s*회복|후단\s*압력.{0,22}(?:증기압|p_?\{?v\}?).{0,10}(?:높|크|상승)|"
    r"p_?\{?v\}?\s*<\s*p_?\{?2\}?|p_?\{?2\}?\s*>\s*p_?\{?v\}?).{0,45}"
    r"(?:붕괴|파열|터지|터짐|소멸|implosion|액체로\s*복귀)|"
    r"기포.{0,22}(?:하류\s*압력\s*회복|압력\s*회복).{0,22}(?:붕괴|파열|터지|터짐|소멸))"
)
_LOCAL_DROP_PAT = re.compile(
    r"국부\s*압력|베나\s*콘트랙타|vena\s*contracta|교축|p_?\{?vc\}?"
)
_VAPOR_FORM_PAT = re.compile(r"기포|기화|증기")
_RECOVERY_PAT = re.compile(
    r"하류\s*압력\s*회복|압력\s*회복|pressure\s*recovery|후단\s*압력.{0,14}(?:복구|회복|상승)"
)
_RECOVERY_CTX_PAT = re.compile(r"속도|유로|p_?\{?2\}?|p_?\{?vc\}?|정압|확대")
_STAGING_PAT = re.compile(
    r"다단\s*감압|다단\s*압력\s*저감|multi[\s-]*stage\s*trim|다단\s*트림|"
    r"(?:밸브\s*전후\s*)?차압.{0,12}(?:분할|저감|줄이)"
)
_HIGH_FL_PAT = re.compile(
    r"(?:높은|고)\s*\$?f_?\{?l\}?\$?(?:\([^)]{0,20}\))?|저회복|low[\s-]*recovery"
)
_TEMP_REDUCE_PAT = re.compile(
    r"온도.{0,14}(?:낮추|저하|저감|감소)|reduce\s*liquid\s*temperature"
)
_PV_PAT = re.compile(r"증기압|p_?\{?v\}?")


def _norm(value: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", value).casefold()).strip()


def _iter_line_spans(answer_text: str) -> list[tuple[int, int, str]]:
    rows: list[tuple[int, int, str]] = []
    start = 0
    for raw_line in answer_text.splitlines(keepends=True):
        raw = raw_line.rstrip("\r\n")
        end = start + len(raw)
        norm = _norm(raw)
        if norm:
            rows.append((start, end, norm))
        start += len(raw_line)
    return rows


def _ordered_spans(
    lines: list[tuple[int, int, str]],
    *patterns: re.Pattern[str],
    limit: int = 4,
) -> list[dict[str, int]]:
    spans: list[dict[str, int]] = []
    seen: set[tuple[int, int]] = set()
    for pat in patterns:
        for start, end, norm in lines:
            if pat.search(norm) and (start, end) not in seen:
                seen.add((start, end))
                spans.append({"start": start, "end": end})
                if len(spans) >= limit:
                    return spans
    return spans


def select_cavitation_only_scope(
    topic_id: str,
    question_text: str,
) -> set[str] | None:
    """Return scoped anchors for cavitation-only cause/prevention questions."""
    if topic_id != CAVITATION_FLASHING_TOPIC_ID or not question_text:
        return None
    norm = _norm(question_text)
    if _NON_CAVITATION_ONLY_CUE_RE.search(norm):
        return None
    if (
        re.search(r"캐비테이션|cavitation", norm)
        and re.search(r"원인|발생", norm)
        and re.search(r"방지|저감|대책", norm)
    ):
        return set(_CAVITATION_ONLY_ANCHORS)
    return None


def _evaluate_candidate(
    anchor_id: str,
    answer_text: str,
) -> tuple[str, list[dict[str, int]]] | None:
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)
    if not full:
        return None

    if anchor_id == "cavitation_classification":
        if _FORMATION_PAT.search(full) and _COLLAPSE_PAT.search(full):
            return "SATISFIED", _ordered_spans(lines, _COLLAPSE_PAT, _FORMATION_PAT)
        if _COLLAPSE_PAT.search(full):
            return "PARTIAL", _ordered_spans(lines, _COLLAPSE_PAT)
        return None

    if anchor_id == "vapor_formation_condition":
        if _LOCAL_DROP_PAT.search(full) and _FORMATION_PAT.search(full) and _VAPOR_FORM_PAT.search(full):
            return "SATISFIED", _ordered_spans(lines, _FORMATION_PAT, _LOCAL_DROP_PAT)
        return None

    if anchor_id == "downstream_pressure_recovery":
        if _RECOVERY_PAT.search(full):
            spans = _ordered_spans(lines, _RECOVERY_PAT)
            if _RECOVERY_CTX_PAT.search(full):
                return "SATISFIED", spans
            return "PARTIAL", spans
        return None

    if anchor_id == "pressure_drop_staging_prevention":
        if _STAGING_PAT.search(full):
            return "SATISFIED", _ordered_spans(lines, _STAGING_PAT)
        return None

    if anchor_id == "higher_fl_low_recovery_selection":
        if _HIGH_FL_PAT.search(full):
            return "SATISFIED", _ordered_spans(lines, _HIGH_FL_PAT)
        return None

    if anchor_id == "reduce_liquid_temperature_prevention":
        if _TEMP_REDUCE_PAT.search(full) and _PV_PAT.search(full):
            return "SATISFIED", _ordered_spans(lines, _TEMP_REDUCE_PAT, _PV_PAT)
        return None

    return None


def evaluate_cavitation_flashing_evidence(
    anchor_id: str,
    answer_text: str,
    base_status: str,
) -> tuple[str, list[dict[str, int]]] | None:
    """Only upgrade base_status on strong Korean/LaTeX cavitation evidence."""
    if base_status in {"SATISFIED", "WRONG"}:
        return None
    candidate = _evaluate_candidate(anchor_id, answer_text)
    if candidate is None:
        return None
    new_status, spans = candidate
    if _STATUS_RANK.get(new_status, 0) <= _STATUS_RANK.get(base_status, 0):
        return None
    return new_status, spans
