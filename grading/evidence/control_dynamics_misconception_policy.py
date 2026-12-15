"""Bounded misconception guards for PID tuning and second-order dynamics."""

from __future__ import annotations

import re
import unicodedata

PID_TUNING_TOPIC_ID = "pid_controller_tuning_sequence_gain_effects"
RESONANCE_TOPIC_ID = "second_order_system_resonance_frequency_response"
DAMPING_RATIO_TOPIC_ID = "second_order_lag_response_by_damping_ratio"

CONTROL_DYNAMICS_MISCONCEPTION_TOPICS = frozenset({
    PID_TUNING_TOPIC_ID,
    RESONANCE_TOPIC_ID,
    DAMPING_RATIO_TOPIC_ID,
})

_QUOTED_OR_NEGATED = re.compile(
    r'["“”「」『』\'`]|(?:라고|라는)\s*(?:주장|가정|인용|오해|표현|단정|오류|생각|말)|'
    r"틀린\s*(?:주장|예|표현|논리|생각)|잘못된\s*(?:주장|예|표현|논리|생각)|"
    r"오개념|오해|혼동|오류|금지|피해야|"
    r"(?:해서는\s*안|아니다|아니며|아니라|아니고|아니므로|볼\s*수\s*없|볼\s*것이\s*아니|"
    r"단정(?:하|할\s*수)\s*(?:없|않|지\s*않)|틀리|잘못)"
)

_HAS_RESONANCE_THRESHOLD_RE = re.compile(
    r"0\.707|1\s*/\s*(?:√\s*2|sqrt\s*\(?\s*2)|(?:ζ|zeta)\s*<\s*0\.707"
)

_UNDERDAMPED_UNCONDITIONAL_RESONANCE_RE = re.compile(
    r"부족\s*감쇠(?:이면|일\s*때|에서).{0,18}공진(?:이|을)?\s*(?:나타난|발생)"
)

_ANCHOR_RULES: dict[tuple[str, str], tuple[re.Pattern[str], ...]] = {
    (PID_TUNING_TOPIC_ID, "general_tuning_sequence"): (
        re.compile(
            r"(?:(?<![a-z])d\s*(?:게인|제어|항)|미분\s*(?:게인|제어|항)).{0,25}"
            r"(?:먼저|우선|선행).{0,35}(?:(?<![a-z])(?:p|i)|조정|튜닝|확보)"
        ),
    ),
    (PID_TUNING_TOPIC_ID, "i_action_effect"): (
        re.compile(
            r"(?:(?<![a-z])(?:i\s*(?:게인|제어|동작|항|인자)|\$?k_?\{?i\}?\$?(?![a-z]))|"
            r"적분\s*(?:게인|제어|동작|항|인자))(?:\s*\([^)]{1,18}\))?.{0,30}"
            r"(?:(?:감쇠비|damping\s*ratio).{0,15}증가|"
            r"(?:오버슈트|overshoot).{0,15}(?:줄|감소|억제)|"
            r"안정성.{0,12}(?:개선|향상|증가))"
        ),
    ),
    (PID_TUNING_TOPIC_ID, "d_action_effect"): (
        re.compile(
            r"(?:(?<![a-z])(?:d\s*(?:게인|제어|동작|항)|k_?d(?![a-z]))|미분\s*(?:게인|제어|동작|항)).{0,25}"
            r"(?:정상\s*상태\s*오차|steady[\s-]*state\s*error|오프셋|offset).{0,15}"
            r"(?:제거|없애|해소|없앤)"
        ),
    ),
    (PID_TUNING_TOPIC_ID, "pid_controller_definition"): (
        re.compile(
            r"(?<![a-z])pd\s*제어기.{0,20}존재하지\s*않|반드시\s*(?<![a-z])i\s*항이\s*있어야"
        ),
    ),
    (RESONANCE_TOPIC_ID, "F3"): (
        re.compile(
            r"(?:(?:ζ|zeta|감쇠비)\s*=\s*1.{0,30}|임계\s*감쇠.{0,25})"
            r"공진(?:\s*(?:peak|피크|조건)|[이가]?\s*(?:발생|존재|나타)|.{0,10}정의)"
            r"(?!.{0,16}(?:하지\s*않|않는|없|아니))"
        ),
        re.compile(
            r"(?:ω_?r|wr|공진\s*주파수).{0,20}(?:=|는|은)\s*"
            r"(?:ω_?n|wn)\s*(?:√|sqrt)\s*\(\s*1\s*-\s*(?:ζ|zeta)\s*\^?\s*2\s*\)|"
            r"공진\s*주파수.{0,30}(?:감쇠\s*(?:고유\s*)?진동수|ω_?d|wd).{0,15}(?:같|동일)"
        ),
    ),
    (DAMPING_RATIO_TOPIC_ID, "so2_damping_ratio_definition"): (
        re.compile(r"감쇠비.{0,25}정상\s*상태\s*오차.{0,15}결정"),
        re.compile(r"(?:감쇠비|ζ|zeta).{0,20}(?:클수록|증가하면).{0,25}(?:진동|오버슈트).{0,15}증가"),
        re.compile(r"(?:ζ|zeta|감쇠비)\s*=\s*(?:\\?sin\s*\^\s*\{?\s*-\s*1\s*\}?|arcsin)"),
        re.compile(r"(?:\\?zeta|ζ|zeta)\s*=\s*(?:30|45|60|90|180)\s*(?:°|\^\s*\{?\s*\\?circ\s*\}?|도)"),
    ),
    (DAMPING_RATIO_TOPIC_ID, "so2_pole_response_relationship"): (
        re.compile(r"(?:ζ|zeta|감쇠비)\s*(?:가|는)?\s*(?:0\s*보다\s*작|<\s*0).{0,25}(?:(?<![가-힣])안정|수렴)"),
    ),
    (DAMPING_RATIO_TOPIC_ID, "so2_negative_damping_instability"): (
        re.compile(r"(?:ζ|zeta|감쇠비)\s*(?:가|는)?\s*(?:0\s*보다\s*작|<\s*0).{0,25}(?:(?<![가-힣])안정|수렴)"),
    ),
    (DAMPING_RATIO_TOPIC_ID, "so2_zero_negative_damping"): (
        re.compile(r"(?:ζ|zeta|감쇠비)\s*(?:가|는)?\s*(?:0\s*보다\s*작|<\s*0).{0,25}(?:(?<![가-힣])안정|수렴)"),
        re.compile(r"(?:ζ|zeta|감쇠비)\s*=\s*0.{0,20}(?:과감쇠|over\s*damp)"),
    ),
    (DAMPING_RATIO_TOPIC_ID, "so2_underdamped_response"): (
        re.compile(
            r"0\s*<\s*(?:ζ|zeta)\s*<\s*1.{0,30}"
            r"(?:임계\s*감쇠|critical\s*damp|중근|오버슈트.{0,12}발생하지\s*않)"
        ),
        re.compile(
            r"(?:부족\s*감쇠|과소\s*감쇠|under\s*damp).{0,45}"
            r"(?:(?:\\?omega_?d|ω_?d|wd)\s*=\s*0|(?:\\?zeta|ζ|zeta)\s*=\s*90\s*(?:°|\^\s*\{?\s*\\?circ\s*\}?|도))"
        ),
    ),
    (DAMPING_RATIO_TOPIC_ID, "so2_critical_damping_response"): (
        re.compile(
            r"(?:ζ|zeta|감쇠비)\s*=\s*1.{0,25}"
            r"(?:부족\s*감쇠|과감쇠|under\s*damp|over\s*damp|복소\s*극점|진동)"
        ),
        re.compile(
            r"(?:임계\s*감쇠|critical\s*damp).{0,45}"
            r"(?:(?:\\?omega_?d|ω_?d|wd)\s*=\s*(?:\\?sigma|σ)|(?:\\?zeta|ζ|zeta)\s*=\s*45\s*(?:°|\^\s*\{?\s*\\?circ\s*\}?|도))"
        ),
    ),
    (DAMPING_RATIO_TOPIC_ID, "so2_overdamped_response"): (
        re.compile(r"(?:ζ|zeta|감쇠비)\s*>\s*1.{0,25}(?:무감쇠|undamp|계속\s*진동)"),
    ),
}


def _norm(value: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", value).casefold()).strip()


def _find_wrong_spans(
    answer_text: str,
    patterns: tuple[re.Pattern[str], ...],
) -> list[dict[str, int]]:
    rows: list[tuple[int, int, str, str, bool]] = []
    start = 0
    for raw_line in answer_text.splitlines(keepends=True):
        raw_content = raw_line.rstrip("\r\n")
        end = start + len(raw_content)
        norm = _norm(raw_content)
        if norm:
            negated = bool(_QUOTED_OR_NEGATED.search(raw_content) or _QUOTED_OR_NEGATED.search(norm))
            rows.append((start, end, raw_content, norm, negated))
        start += len(raw_line)

    spans: list[dict[str, int]] = []
    seen: set[tuple[int, int]] = set()
    for start, end, _raw, norm, negated in rows:
        if not negated and any(pat.search(norm) for pat in patterns):
            spans.append({"start": start, "end": end})
            seen.add((start, end))

    for i in range(len(rows) - 1):
        s1, _e1, _r1, n1, neg1 = rows[i]
        s2, e2, _r2, n2, neg2 = rows[i + 1]
        if neg1 or neg2 or (s2, e2) in seen:
            continue
        pair_norm = f"{n1} {n2}"
        if any(pat.search(pair_norm) for pat in patterns):
            spans.append({"start": s2, "end": e2})
            seen.add((s2, e2))
    return spans


def evaluate_damping_definition_precision(
    topic_id: str,
    anchor_id: str,
    answer_text: str,
    base_status: str,
) -> tuple[str, list[dict[str, int]]] | None:
    """Prevent superficial 2-sentence damping answers from receiving full SATISFIED credit."""
    if (
        topic_id != DAMPING_RATIO_TOPIC_ID
        or anchor_id != "so2_damping_ratio_definition"
        or base_status != "SATISFIED"
    ):
        return None
    full = _norm(answer_text)
    has_formula = bool(
        re.search(
            r"2\s*(?:\\?zeta|ζ|zeta)\s*(?:\\?omega|ω|wn)|"
            r"(?<![a-z])c\s*/\s*c_?c(?![a-z])|"
            r"cos\s*(?:\(|θ|\\?theta)|"
            r"(?:\\?zeta|ζ|zeta)\s*[=<>]",
            full,
        )
    )
    regimes = sum(
        int(bool(re.search(pat, full)))
        for pat in (
            r"과소\s*감쇠|부족\s*감쇠|under\s*damp",
            r"임계\s*감쇠|critical\s*damp",
            r"과대\s*감쇠|과감쇠|over\s*damp",
            r"무감쇠|undamp",
        )
    )
    if has_formula or regimes >= 2:
        return None
    return "PARTIAL", []


def evaluate_control_dynamics_misconception(
    topic_id: str,
    anchor_id: str,
    answer_text: str,
) -> tuple[str, list[dict[str, int]]] | None:
    """Return ('WRONG', spans) when a control-dynamics misconception is asserted."""
    patterns = _ANCHOR_RULES.get((topic_id, anchor_id))
    if not patterns:
        return None
    effective_patterns = list(patterns)
    if (
        topic_id == RESONANCE_TOPIC_ID
        and anchor_id == "F3"
        and not _HAS_RESONANCE_THRESHOLD_RE.search(_norm(answer_text))
    ):
        effective_patterns.append(_UNDERDAMPED_UNCONDITIONAL_RESONANCE_RE)
    spans = _find_wrong_spans(answer_text, tuple(effective_patterns))
    if spans:
        return "WRONG", spans
    return None
