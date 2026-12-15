"""Bounded evidence policy for second_order_system_modeling_electromechanical_analogy."""

from __future__ import annotations

import re
import unicodedata

ELECTROMECHANICAL_ANALOGY_TOPIC_ID = (
    "second_order_system_modeling_electromechanical_analogy"
)

_STATUS_RANK = {"MISSING": 0, "PARTIAL": 1, "SATISFIED": 2}

_PAIR_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(
        r"(?:(?:외력|힘|(?<![a-z])f(?:\(t\))?(?![a-z])).{0,28}"
        r"(?:전압|기전력|전류|(?<![a-z])[evi](?:\(t\))?(?![a-z]))|"
        r"(?:전압|기전력|(?<![a-z])[ev](?:\(t\))?(?![a-z])).{0,28}"
        r"(?:외력|힘|(?<![a-z])f(?:\(t\))?(?![a-z])))"
    ),
    re.compile(
        r"(?:(?:질량|(?<![a-z])m(?![a-z])).{0,28}(?:인덕턴스|인덕터|코일|(?<![a-z])l(?![a-z]))|"
        r"(?:인덕턴스|인덕터|(?<![a-z])l(?![a-z])).{0,28}(?:질량|(?<![a-z])m(?![a-z])))"
    ),
    re.compile(
        r"(?:(?:댐퍼|감쇠|(?<![a-z])[db](?![a-z])).{0,28}(?:저항|컨덕턴스|(?<![a-z])[rg](?![a-z]))|"
        r"(?:저항|(?<![a-z])r(?![a-z])).{0,28}(?:댐퍼|감쇠|(?<![a-z])[db](?![a-z])))"
    ),
    re.compile(
        r"(?:(?:스프링|탄성|(?<![a-z])k(?![a-z])).{0,32}"
        r"(?:커패시터|커패시턴스|정전\s*용량|엘라스턴스|1\s*/\s*c|(?<![a-z])c(?![a-z]))|"
        r"(?:커패시터|커패시턴스|정전\s*용량|1\s*/\s*c).{0,32}"
        r"(?:스프링|탄성|(?<![a-z])k(?![a-z])))"
    ),
    re.compile(
        r"(?:(?:변위|위치|(?<![a-z])x(?![a-z])).{0,28}(?:전하|자속|(?<![a-z])[qλ](?![a-z]))|"
        r"(?:전하|(?<![a-z])q(?![a-z])).{0,28}(?:변위|위치|(?<![a-z])x(?![a-z])))"
    ),
    re.compile(
        r"(?:(?:속도|dx\s*/\s*dt|x[̇˙]).{0,28}(?:전류|전압|dq\s*/\s*dt|q[̇˙]|(?<![a-z])i(?![a-z]))|"
        r"(?:전류|dq\s*/\s*dt|q[̇˙]|(?<![a-z])i(?![a-z])).{0,28}(?:속도|dx\s*/\s*dt|x[̇˙]))"
    ),
)

_ELEC_DOMAIN_CUE = re.compile(
    r"(?<![a-z])rlc(?![a-z])|l\s*d\s*\^?\s*2?\s*q\s*/\s*dt\s*\^?\s*2?|전하|인덕턴스"
)
_MECH_DOMAIN_CUE = re.compile(
    r"질량.{0,20}(?:스프링|댐퍼)|m\s*d\s*\^?\s*2?\s*x\s*/\s*dt\s*\^?\s*2?|기계계"
)
_ELEC_ODE_CUE = re.compile(
    r"l\s*(?:d\s*\^?\s*2?\s*q\s*/\s*dt\s*\^?\s*2?|q[̈]|d\^2q)|"
    r"(?:rlc|전기계).{0,30}미분\s*방정식"
)
_MECH_ODE_CUE = re.compile(
    r"m\s*(?:d\s*\^?\s*2?\s*x\s*/\s*dt\s*\^?\s*2?|x[̈]|d\^2x)|"
    r"(?:질량.{0,15}스프링.{0,15}댐퍼|기계계).{0,30}미분\s*방정식"
)
_COMPARISON_CUE = re.compile(r"유사|대응|상사|비교|같은\s*형태|동일한\s*형태")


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


def _collect_spans(
    lines: list[tuple[int, int, str]],
    patterns: tuple[re.Pattern[str], ...],
    *,
    limit: int = 6,
) -> list[dict[str, int]]:
    spans: list[dict[str, int]] = []
    seen: set[tuple[int, int]] = set()
    for start, end, norm in lines:
        if any(pat.search(norm) for pat in patterns) and (start, end) not in seen:
            seen.add((start, end))
            spans.append({"start": start, "end": end})
            if len(spans) >= limit:
                break
    return spans


def evaluate_electromechanical_analogy_evidence(
    anchor_id: str,
    answer_text: str,
    base_status: str,
) -> tuple[str, list[dict[str, int]]] | None:
    """Evaluate electromechanical analogy claims across Leibniz/Korean phrasings."""
    if base_status in {"SATISFIED", "WRONG"}:
        return None
    full = _norm(answer_text)
    if not full or not (_ELEC_DOMAIN_CUE.search(full) and _MECH_DOMAIN_CUE.search(full)):
        return None
    lines = _iter_line_spans(answer_text)

    candidate: tuple[str, list[dict[str, int]]] | None = None
    if anchor_id == "second_order_system_modeling_electromechanical_analogy_anchor_03":
        matched_pairs = [pat for pat in _PAIR_PATTERNS if pat.search(full)]
        if len(matched_pairs) >= 4:
            candidate = ("SATISFIED", _collect_spans(lines, tuple(matched_pairs)))
        elif len(matched_pairs) >= 2:
            candidate = ("PARTIAL", _collect_spans(lines, tuple(matched_pairs)))
    elif anchor_id == "second_order_system_modeling_electromechanical_analogy_anchor_04":
        if _ELEC_ODE_CUE.search(full) and _MECH_ODE_CUE.search(full) and _COMPARISON_CUE.search(full):
            candidate = (
                "SATISFIED",
                _collect_spans(lines, (_ELEC_ODE_CUE, _MECH_ODE_CUE, _COMPARISON_CUE)),
            )

    if candidate is None:
        return None
    new_status, spans = candidate
    if _STATUS_RANK.get(new_status, 0) <= _STATUS_RANK.get(base_status, 0):
        return None
    return new_status, spans
