"""Bounded deterministic relation policies for Magnetostrictive level anchors.

Clarifies SATISFIED / PARTIAL / WRONG / MISSING boundaries so incomplete
explanations of related concepts become PARTIAL rather than over-classified
MISSING, while explicit technical misconceptions become WRONG with grounded
source spans.
"""

from __future__ import annotations

import re
import unicodedata

MAGNETOSTRICTIVE_TOPIC_ID = "magnetostrictive_level_transmitter_principle_ullage"

_QUOTED_MISCONCEPTION = re.compile(
    r'["“”「」『』]|(?:라고|라는)\s*(?:주장|가정|인용|오해)|'
    r"틀린\s*(?:주장|예|표현)|잘못된\s*(?:주장|예|표현)|오개념"
)
_QUOTED_OR_CORRECTED = re.compile(
    r'["“”「」『』]|(?:라고|라는)\s*(?:주장|가정|인용|오해)|'
    r"틀린\s*(?:주장|예|표현)|잘못된\s*(?:주장|예|표현)|오개념|"
    r"(?:가|이)?\s*아니(?:라|며|다)|(?:향상|발생|유발)(?:하|되)지\s*않"
)


def _norm(value: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", value).casefold()).strip()


def _iter_line_spans(answer_text: str) -> list[tuple[int, int, str, str]]:
    rows: list[tuple[int, int, str, str]] = []
    start = 0
    for raw_line in answer_text.splitlines(keepends=True):
        raw_content = raw_line.rstrip("\r\n")
        end = start + len(raw_content)
        norm = _norm(raw_content)
        if norm:
            rows.append((start, end, raw_content, norm))
        start += len(raw_line)
    return rows


def _collect_spans(
    lines: list[tuple[int, int, str, str]],
    pattern: re.Pattern[str],
    *,
    limit: int = 5,
) -> list[dict[str, int]]:
    spans: list[dict[str, int]] = []
    for start, end, _, norm in lines:
        if pattern.search(norm):
            spans.append({"start": start, "end": end})
            if len(spans) >= limit:
                break
    return spans


def _is_quoted_or_negated(raw_content: str, norm: str) -> bool:
    return bool(_QUOTED_OR_CORRECTED.search(raw_content) or _QUOTED_OR_CORRECTED.search(norm))


def evaluate_ms_principle_torsional_wave_tof(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    wrong_pat = re.compile(
        r"토크\s*튜브|torque\s*tube|"
        r"(?:float|플로트).{0,24}기계적(?:으로)?\s*(?:연결|결합).{0,24}토크|"
        r"직접\s*토크.{0,12}전달"
    )
    wrong_spans = [
        {"start": s, "end": e}
        for s, e, raw, norm in lines
        if wrong_pat.search(norm)
        and not (_QUOTED_MISCONCEPTION.search(raw) or _QUOTED_MISCONCEPTION.search(norm))
    ]
    if wrong_spans:
        return "WRONG", wrong_spans

    has_pulse_magnetic = bool(
        re.search(r"interrogation\s*pulse|전류\s*펄스|구동\s*펄스|pulse\s*자기장|waveguide.{0,20}전류", full)
        and re.search(r"float|플로트|영구자석|자계|자기장", full)
    )
    has_torsional = bool(
        re.search(
            r"torsional\s*(?:stress\s*)?(?:pulse|wave)|비틀림\s*(?:탄성|응력)?\s*(?:파|펄스)|"
            r"(?:자기변형|magnetostrictive).{0,24}(?:탄성파|응력파|비틀림)",
            full,
        )
    )
    has_tof_detection = bool(
        re.search(r"time\s*of\s*flight|\btof\b|전달\s*시간|도달\s*시간|시간\s*차|δt|Δt", full)
        and re.search(r"sensing\s*head|센싱\s*헤드|상부|수신|검출|ullage|액위|거리", full)
    )

    evidence_pat = re.compile(
        r"interrogation|waveguide|torsional|비틀림|dampener|damper|sensing\s*head|"
        r"time\s*of\s*flight|\btof\b|전류|자기장|자계|float|플로트|guide|ullage|보낸\s*시간|받은\s*시간"
    )
    spans = _collect_spans(lines, evidence_pat)

    if has_pulse_magnetic and has_torsional and has_tof_detection:
        return "SATISFIED", spans

    partial_cues = sum(
        bool(cond)
        for cond in (
            re.search(r"(?:자기장|자계|magnetostrictive|자기변형).{0,30}(?:전류|pulse|펄스|힘)", full),
            re.search(r"(?:float|플로트).{0,25}(?:guide|waveguide|가이드)", full),
            re.search(r"dampener|damper|하부.{0,18}(?:흡수|처리)|양쪽|양방향", full),
            re.search(r"보낸\s*시간|받은\s*시간|시간\s*차|time\s*of\s*flight|\btof\b|ullage|전달\s*시간", full),
        )
    )
    if has_pulse_magnetic or has_torsional or has_tof_detection or partial_cues >= 2:
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_ms_wave_velocity_and_medium_stability(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    # Explicit misconception: slow wave speed improves the timer/electronics
    # time-measurement resolution itself (instead of reducing distance error Δd = v*Δt).
    wrong_pat = re.compile(
        r"(?:타이머|전자\s*회로|계측\s*회로).{0,20}(?:시간\s*(?:측정\s*)?분해능|타이머\s*분해능).{0,16}(?:향상|높아|개선|좋아|증가)|"
        r"(?:속도.{0,22}(?:느리|느려|느린|늦)|(?:느리|느려|느린|늦).{0,12}속도).{0,45}"
        r"(?:시간\s*(?:측정\s*)?분해능|타이머\s*분해능).{0,16}(?:향상|높아|개선|좋아|증가)"
    )
    wrong_spans = [
        {"start": s, "end": e}
        for s, e, raw, norm in lines
        if wrong_pat.search(norm)
        and not (_QUOTED_MISCONCEPTION.search(raw) or _QUOTED_MISCONCEPTION.search(norm))
    ]
    if wrong_spans:
        return "WRONG", wrong_spans

    has_speed_distance = bool(
        re.search(r"2,?850|느리|느려|느린|늦|전자파보다", full)
        and re.search(r"거리\s*(?:환산\s*)?오차|공간\s*분해능|거리\s*분해능|δd\s*=\s*v|Δd\s*=\s*v", full)
    )
    has_medium_stability = bool(
        re.search(r"금속\s*waveguide|동일\s*금속|매질|유체\s*조성|교정\s*안정성|온도.{0,8}압력\s*영향", full)
        and re.search(r"안정|영향.{0,10}(?:작|적|없)|반복성|정밀도", full)
    )

    evidence_pat = re.compile(
        r"2,?850|전파\s*속도|파동\s*속도|전달\s*속도|속도가\s*(?:느|늦)|"
        r"거리\s*(?:환산\s*)?오차|공간\s*분해능|교정\s*안정성|유체\s*조성|반복성|정밀도|저가\s*전자\s*회로"
    )
    spans = _collect_spans(lines, evidence_pat)

    if has_speed_distance and has_medium_stability:
        return "SATISFIED", spans

    has_partial_speed_or_stability = bool(
        (
            re.search(r"(?:속도|전달\s*속도|파동\s*속도).{0,18}(?:느리|느려|느린|늦)", full)
            and re.search(r"전자\s*회로|타이밍|저가|정확|정밀|측정|대응|유리", full)
        )
        or re.search(r"높은\s*(?:정밀도|반복성|정확도)|교정\s*안정성|온도.{0,8}압력\s*영향.{0,8}(?:작|적)", full)
    )
    if has_speed_distance or has_medium_stability or has_partial_speed_or_stability:
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_ms_mechanical_interference_binding_limit(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    wrong_pat = re.compile(
        r"(?:float|플로트).{0,18}(?:고착|binding|sticking).{0,14}(?:발생하지\s*않|생기지\s*않|없다)|"
        r"(?:슬러지|고형물|파울링).{0,24}(?:고착|binding|sticking).{0,14}(?:발생하지\s*않|생기지\s*않|없)"
    )
    wrong_spans = [
        {"start": s, "end": e}
        for s, e, raw, norm in lines
        if wrong_pat.search(norm)
        and not (_QUOTED_MISCONCEPTION.search(raw) or _QUOTED_MISCONCEPTION.search(norm))
    ]
    if wrong_spans:
        return "WRONG", wrong_spans

    has_contaminant = bool(
        re.search(r"sludge|슬러지|fouling|파울링|suspended\s*solid|부유물|고형물|점착|오염|침적|이물질", full)
    )
    has_binding_interference = bool(
        re.search(r"binding|sticking|고착|걸림|끼임|기계적\s*간섭|mechanical\s*interference", full)
        and re.search(r"float|플로트|waveguide|간극|추종|오차", full)
    )

    evidence_pat = re.compile(
        r"mechanical\s*interference|기계적\s*간섭|binding|sticking|고착|sludge|슬러지|"
        r"fouling|파울링|suspended\s*solid|부유물|고형물|간극|유격|float.{0,20}(?:고정|상태|위치|유지보수|점검)"
    )
    spans = _collect_spans(lines, evidence_pat)

    if has_contaminant and has_binding_interference:
        return "SATISFIED", spans

    has_partial_limit = bool(
        has_contaminant
        or has_binding_interference
        or (
            re.search(r"float|플로트", full)
            and re.search(r"유격|간극|고정.{0,14}어렵|상태.{0,10}위치|유지보수|주기적.{0,8}점검|운영상\s*문제", full)
        )
    )
    if has_partial_limit:
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_ms_dual_float_interface_and_gwr_comparison(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    wrong_pat = re.compile(
        r"모든\s*(?:공정|조건|환경).{0,24}(?:자기변형|magnetostrictive).{0,24}gwr.{0,14}(?:무조건|항상)\s*우수"
    )
    wrong_spans = [
        {"start": s, "end": e}
        for s, e, raw, norm in lines
        if wrong_pat.search(norm)
        and not (_QUOTED_MISCONCEPTION.search(raw) or _QUOTED_MISCONCEPTION.search(norm))
    ]
    if wrong_spans:
        return "WRONG", wrong_spans

    has_gwr_dielectric_reflection = bool(
        re.search(r"\bgwr\b|guided\s*wave\s*radar|레이더|전자파", full)
        and re.search(r"유전율|εr|\\varepsilon_r|dielectric", full)
        and re.search(r"반사|echo|에코|유전율\s*차|계면\s*반사|신호\s*감쇠|해석", full)
    )
    has_float_density_condition = bool(
        (
            re.search(r"(?<!정)밀도|비중|density|부력|ρ", full)
            and re.search(r"float|플로트", full)
            and re.search(r"사이|상층|하층|두\s*(?:액체|유체)|계면|interface|light\s*float|heavy\s*float", full)
        )
    )
    has_binding_tradeoff = bool(
        re.search(r"binding|sticking|고착|기계적\s*간섭|mechanical\s*interference|가동부|sludge|fouling", full)
    )

    evidence_pat = re.compile(
        r"\bgwr\b|guided\s*wave\s*radar|유전율|εr|\\varepsilon_r|interface|계면|"
        r"light\s*float|heavy\s*float|dual\s*float|밀도.{0,15}float|float.{0,15}밀도"
    )
    spans = _collect_spans(lines, evidence_pat)

    if has_gwr_dielectric_reflection and has_float_density_condition and has_binding_tradeoff:
        return "SATISFIED", spans

    has_partial_comparison = bool(
        has_gwr_dielectric_reflection
        or has_float_density_condition
        or re.search(r"(?:\bgwr\b|guided\s*wave\s*radar).{0,40}(?:비교|장점|한계|차이|interface|계면|전자파|εr|유전율)", full)
        or (re.search(r"light\s*float", full) and re.search(r"heavy\s*float", full))
    )
    if has_partial_comparison:
        return "PARTIAL", spans
    return "MISSING", []
