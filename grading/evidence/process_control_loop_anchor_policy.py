"""Question-scope and bounded Korean evidence policy for process control loops."""

from __future__ import annotations

import re
import unicodedata

PROCESS_CONTROL_LOOP_TOPIC_ID = (
    "process_control_loop_architecture_cascade_ratio_feedforward_override_split_range"
)

_FB_CUE = re.compile(r"피드\s*백|feed\s*back|단일\s*루프|single[\s-]*loop")
_CAS_CUE = re.compile(r"[케캐]스케이드|cascade")
_FF_CUE = re.compile(r"피드\s*포워드|feed\s*forward")
_OTHER_ARCH_CUE = re.compile(
    r"(?<![a-z])(?:ratio|override|selective|split[\s-]*range|relation|limit)(?![a-z])|"
    r"비율|오버라이드|스플릿"
)

_STATUS_RANK = {"MISSING": 0, "PARTIAL": 1, "SATISFIED": 2}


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


def _matching_spans(
    lines: list[tuple[int, int, str]],
    *patterns: re.Pattern[str],
    limit: int = 4,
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


_HEADING_ARCH_RE = re.compile(
    r"^(?:#{1,4}\s*|\d+[.)]\s*)?(?:피드\s*백|feed\s*back|[케캐]스케이드|cascade|"
    r"피드\s*포워드|feed\s*forward|결론|요약|비교|종합)"
)


def _section_lines(
    lines: list[tuple[int, int, str]],
    keyword_pat: re.Pattern[str],
) -> list[tuple[int, int, str]]:
    """Return lines mentioning the architecture keyword or following its subheading."""
    matched: list[tuple[int, int, str]] = []
    active = False
    for row in lines:
        _, _, norm = row
        if keyword_pat.search(norm) and (not active or _HEADING_ARCH_RE.match(norm)):
            active = True
            matched.append(row)
        elif active and _HEADING_ARCH_RE.match(norm) and not keyword_pat.search(norm):
            active = False
        elif active:
            matched.append(row)
    return matched


def select_process_control_loop_scope(
    topic_id: str,
    question_text: str,
) -> set[str] | None:
    """Return scoped anchors for multi-loop Korean questions combining FB/Cascade/FF."""
    if topic_id != PROCESS_CONTROL_LOOP_TOPIC_ID or not question_text:
        return None
    norm = _norm(question_text)
    if _OTHER_ARCH_CUE.search(norm):
        return None
    has_fb = bool(_FB_CUE.search(norm))
    has_cas = bool(_CAS_CUE.search(norm))
    has_ff = bool(_FF_CUE.search(norm))
    if sum((has_fb, has_cas, has_ff)) < 2:
        return None

    selected: set[str] = set()
    if has_fb:
        selected.update({"single_loop_architecture", "process_loop_signal_chain"})
    if has_cas:
        selected.update({
            "cascade_structure",
            "cascade_secondary_faster",
            "cascade_disturbance_condition",
        })
    if has_ff:
        selected.update({
            "feedforward_principle",
            "feedforward_feedback_combination",
            "feedforward_dynamic_compensation_timing",
        })
    return selected


def _evaluate_candidate(anchor_id: str, answer_text: str) -> tuple[str, list[dict[str, int]]] | None:
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)
    if not full:
        return None

    if anchor_id == "single_loop_architecture":
        fb_lines = _section_lines(lines, _FB_CUE)
        fb_text = " ".join(norm for _, _, norm in fb_lines)
        has_simple = bool(re.search(r"기본|단순", fb_text))
        has_post = bool(re.search(r"오차.{0,12}(?:보정|감지|발생\s*후|줄)|pid", fb_text))
        if fb_lines and has_simple and has_post:
            return "SATISFIED", _matching_spans(fb_lines, _FB_CUE, re.compile(r"기본|단순|pid"))
        if fb_lines:
            return "PARTIAL", _matching_spans(fb_lines, _FB_CUE)
        return None

    if anchor_id == "process_loop_signal_chain":
        cues = (
            re.compile(r"(?<![a-z])pv(?![a-z])|공정\s*변수|측정값|측정"),
            re.compile(r"(?<![a-z])sp(?![a-z])|설정값|목표값|목표"),
            re.compile(r"제어기|controller|(?<![a-z])co(?![a-z])|제어\s*출력"),
            re.compile(r"(?<![a-z])mv(?![a-z])|조작\s*변수|밸브|최종\s*제어"),
        )
        matched = sum(1 for pat in cues if pat.search(full))
        if matched >= 4 and re.search(r"측정|비교|출력|조작", full):
            return "SATISFIED", _matching_spans(lines, *cues)
        if matched >= 2:
            return "PARTIAL", _matching_spans(lines, *cues)
        return None

    if anchor_id == "cascade_structure":
        cas_lines = _section_lines(lines, _CAS_CUE)
        cas_text = " ".join(norm for _, _, norm in cas_lines)
        dual_pat = re.compile(r"이중|중첩|내부|외부|주\s*제어|종\s*제어|primary|secondary|master|slave")
        link_pat = re.compile(
            r"(?:주|primary|master|외부).{0,30}(?:출력|co).{0,30}(?:종|secondary|slave|내부).{0,20}(?:sp|설정값|목표)"
        )
        if cas_lines and link_pat.search(cas_text):
            return "SATISFIED", _matching_spans(cas_lines, link_pat, _CAS_CUE)
        if cas_lines and dual_pat.search(cas_text):
            return "PARTIAL", _matching_spans(cas_lines, dual_pat, _CAS_CUE)
        return None

    if anchor_id == "cascade_secondary_faster":
        cas_lines = _section_lines(lines, _CAS_CUE)
        cas_text = " ".join(norm for _, _, norm in cas_lines)
        inner = re.compile(r"내부|안쪽|secondary|slave|종\s*루프|2차\s*루프")
        speed = re.compile(r"빠르|fast|시정수.{0,12}작|속도\s*차|5배|3~5배|외부.{0,15}느리|바깥.{0,15}느리")
        stability = re.compile(r"상호\s*작용|진동|헌팅|불안정|추종|동특성|시정수")
        if cas_lines and inner.search(cas_text) and speed.search(cas_text):
            if stability.search(cas_text):
                return "SATISFIED", _matching_spans(cas_lines, inner, speed, stability)
            return "PARTIAL", _matching_spans(cas_lines, inner, speed)
        return None

    if anchor_id == "cascade_disturbance_condition":
        cas_lines = _section_lines(lines, _CAS_CUE)
        early_pat = re.compile(
            r"외란.{0,24}(?:먼저|선행|조기|내부\s*루프|안쪽\s*루프|1차).{0,15}(?:감지|제거|보상|억제)"
        )
        dist_spans = _matching_spans(cas_lines, early_pat)
        if dist_spans:
            return "SATISFIED", dist_spans
        part_pat = re.compile(r"외란")
        if _matching_spans(cas_lines, part_pat):
            return "PARTIAL", _matching_spans(cas_lines, part_pat)
        return None

    if anchor_id == "feedforward_principle":
        ff_lines = _section_lines(lines, _FF_CUE)
        ff_text = " ".join(norm for _, _, norm in ff_lines)
        proactive = re.compile(r"외란.{0,24}(?:측정|예측|파악).{0,35}(?:미리|선제|선행|사전|영향\s*전|발생\s*전)")
        model_pat = re.compile(r"g_?ff|g_?d|g_?u|모델.{0,10}기반|전달함수")
        if ff_lines and proactive.search(ff_text) and model_pat.search(ff_text):
            return "SATISFIED", _matching_spans(ff_lines, proactive, model_pat)
        if ff_lines and re.search(r"외란.{0,24}(?:측정|예측|반영|미리|선제|제거)", ff_text):
            return "PARTIAL", _matching_spans(ff_lines, _FF_CUE, re.compile(r"외란"))
        return None

    if anchor_id == "feedforward_feedback_combination":
        comb_pat = re.compile(r"결합|조합|병행|함께\s*사용|보완|잔여|모델\s*오차|미측정\s*외란")
        both_lines = [
            row for row in lines
            if (_FF_CUE.search(row[2]) or comb_pat.search(row[2]))
        ]
        ff_text = " ".join(norm for _, _, norm in _section_lines(lines, _FF_CUE))
        if _FF_CUE.search(full) and _FB_CUE.search(full) and re.search(r"모델\s*오차|미측정\s*외란|잔여", ff_text):
            return "SATISFIED", _matching_spans(both_lines, comb_pat)
        if _FF_CUE.search(full) and _FB_CUE.search(full) and comb_pat.search(ff_text):
            return "PARTIAL", _matching_spans(both_lines, comb_pat)
        return None

    if anchor_id == "feedforward_dynamic_compensation_timing":
        ff_lines = _section_lines(lines, _FF_CUE)
        ff_text = " ".join(norm for _, _, norm in ff_lines)
        strong = re.compile(r"lead[\s-]*lag|리드[\s-]*래그|동적\s*보상|시정수.{0,15}차이|시점\s*정렬|실현\s*가능")
        weak = re.compile(r"시간\s*지연|dead[\s-]*time|지연|타이밍|시점")
        if ff_lines and strong.search(ff_text):
            return "SATISFIED", _matching_spans(ff_lines, strong)
        if ff_lines and weak.search(ff_text):
            return "PARTIAL", _matching_spans(ff_lines, weak)
        return None

    return None


def evaluate_process_control_loop_evidence(
    anchor_id: str,
    answer_text: str,
    base_status: str,
) -> tuple[str, list[dict[str, int]]] | None:
    """Only upgrade base_status on strong Korean/English control-loop evidence."""
    if base_status in {"SATISFIED", "WRONG"}:
        return None
    candidate = _evaluate_candidate(anchor_id, answer_text)
    if candidate is None:
        return None
    new_status, spans = candidate
    if _STATUS_RANK.get(new_status, 0) <= _STATUS_RANK.get(base_status, 0):
        return None
    return new_status, spans
