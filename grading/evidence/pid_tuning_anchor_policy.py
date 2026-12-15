"""Bounded LaTeX and Korean action-effect evidence policy for PID controller tuning."""

from __future__ import annotations

import re
import unicodedata

PID_TUNING_TOPIC_ID = "pid_controller_tuning_sequence_gain_effects"

_STATUS_RANK = {"MISSING": 0, "PARTIAL": 1, "SATISFIED": 2}


def _norm(value: str) -> str:
    cleaned = re.sub(r"\\(?:frac|rightarrow|leftarrow|to|Rightarrow)\b", " ", value)
    cleaned = re.sub(r"[$}{]", "", cleaned)
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", cleaned).casefold()).strip()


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


def evaluate_pid_tuning_evidence(
    anchor_id: str,
    answer_text: str,
    base_status: str,
) -> tuple[str, list[dict[str, int]]] | None:
    """Only upgrade base_status when grounded LaTeX/Korean PID action effects are asserted."""
    if base_status in {"SATISFIED", "WRONG"}:
        return None
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)
    if not full or len(full) < 25:
        return None

    target_status: str | None = None
    spans: list[dict[str, int]] = []

    if anchor_id == "i_action_effect":
        i_tok = re.compile(r"(?<![a-z])k_?i(?![a-z])|(?<![a-z])i\s*(?:게인|항|동작|제어)|적분\s*(?:게인|항|동작|제어|오차|인자)")
        ess_pat = re.compile(r"(?<![a-z])e_?ss(?![a-z])|steady[\s-]*state\s*error|정상\s*상태\s*오차|잔류\s*편차")
        windup_pat = re.compile(r"wind[\s-]*up|와인드업|오차\s*누적")
        has_i = bool(i_tok.search(full))
        has_ess = bool(ess_pat.search(full))
        has_windup = bool(windup_pat.search(full))
        if has_ess and has_windup and (has_i or "integral" in full):
            target_status = "SATISFIED"
            spans = _ordered_spans(lines, i_tok, ess_pat, windup_pat)
        elif has_i and (has_ess or has_windup):
            target_status = "PARTIAL"
            spans = _ordered_spans(lines, i_tok, ess_pat, windup_pat)

    elif anchor_id == "p_action_effect":
        p_tok = re.compile(r"(?<![a-z])k_?p(?![a-z])|(?<![a-z])p\s*(?:게인|항|동작|제어)|비례\s*(?:게인|항|동작|제어|인자)")
        speed_pat = re.compile(r"(?:반응|응답)\s*속도|상승\s*시간|rise\s*time|오차\s*감소")
        instab_pat = re.compile(r"오버\s*슈트|overshoot|진동|헌팅|안정성|안정")
        if p_tok.search(full) and speed_pat.search(full) and instab_pat.search(full):
            target_status = "SATISFIED"
            spans = _ordered_spans(lines, p_tok, speed_pat, instab_pat)
        elif p_tok.search(full) and (speed_pat.search(full) or instab_pat.search(full)):
            target_status = "PARTIAL"
            spans = _ordered_spans(lines, p_tok, speed_pat, instab_pat)

    elif anchor_id == "d_action_effect":
        d_tok = re.compile(r"(?<![a-z])k_?d(?![a-z])|(?<![a-z])d\s*(?:게인|항|동작|제어)|미분\s*(?:게인|항|동작|제어|인자)")
        damp_pat = re.compile(r"감쇠|예측|오버\s*슈트|진동\s*(?:억제|감소)|(?:반응|응답)\s*속도")
        noise_pat = re.compile(r"노이즈|잡음|noise|고주파\s*증폭|필터")
        if d_tok.search(full) and damp_pat.search(full) and noise_pat.search(full):
            target_status = "SATISFIED"
            spans = _ordered_spans(lines, d_tok, damp_pat, noise_pat)
        elif d_tok.search(full) and (damp_pat.search(full) or noise_pat.search(full)):
            target_status = "PARTIAL"
            spans = _ordered_spans(lines, d_tok, damp_pat, noise_pat)

    if target_status is None:
        return None
    if _STATUS_RANK.get(target_status, 0) <= _STATUS_RANK.get(base_status, 0):
        return None
    return target_status, spans
