"""Bounded deterministic relation policies for Orifice DP Flowmeter Topic Pack (ODP-01..07).

Enforces:
- Source-grounded SATISFIED / PARTIAL / MISSING boundaries for odp_01..odp_07
- Explicit misconception detection (ODP-E001..ODP-E006) as WRONG with grounded
  source spans, while excluding quoted or negated misconceptions.
"""

from __future__ import annotations

import re
import unicodedata

ORIFICE_DP_FLOWMETER_TOPIC_ID = (
    "orifice_dp_flowmeter_principle_system_accuracy_field_application"
)

_QUOTED_OR_NEGATED = re.compile(
    r'["“”「」『』\'`]|(?:라고|라는)\s*(?:주장|가정|인용|오해|표현|단정|오류)|'
    r"틀린\s*(?:주장|예|표현)|잘못된\s*(?:주장|예|표현)|오개념|오해|"
    r"(?:금지|해서는\s*안|아니다|아니며|아니라|아니고|볼\s*수\s*없|"
    r"결정하지\s*않|입증(?:하|되)(?:는\s*것은\s*)?않|보장(?:하|되)지\s*않|"
    r"제거(?:하|되)지\s*못|제거할\s*수\s*없|해결(?:하|되)지\s*못|"
    r"충분하지\s*않|단정할\s*수\s*없|불필요하다고\s*볼\s*수\s*없|영향이\s*없다고\s*볼\s*수\s*없)"
)

_SHORT_HEADING_PAT = re.compile(
    r"^\s*(?:#{1,4}\s*|\d+[.)]\s*|[ⅠⅡⅢⅣⅤⅥ]+[.)]?\s*)[^.!?。]{1,38}$"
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
    body_spans: list[dict[str, int]] = []
    heading_spans: list[dict[str, int]] = []
    for start, end, raw, norm in lines:
        if not pattern.search(norm):
            continue
        span = {"start": start, "end": end}
        if _SHORT_HEADING_PAT.match(raw):
            heading_spans.append(span)
        else:
            body_spans.append(span)
    selected = body_spans if body_spans else heading_spans
    return selected[:limit]


def _find_wrong_spans(
    lines: list[tuple[int, int, str, str]],
    pattern: re.Pattern[str],
) -> list[dict[str, int]]:
    return [
        {"start": s, "end": e}
        for s, e, raw, norm in lines
        if pattern.search(norm)
        and not (_QUOTED_OR_NEGATED.search(raw) or _QUOTED_OR_NEGATED.search(norm))
    ]


def evaluate_odp_01_bernoulli_continuity_square_root_principle(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """ODP-01: Continuity + Bernoulli contraction + ΔP ∝ Q^2 / sqrt processing; flags ODP-E001."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    # ODP-E001: linear Q ∝ ΔP or square-root processing unnecessary
    wrong_pat = re.compile(
        r"(?:유량.{0,18}차압.{0,18}선형\s*비례|(?<![a-z])q\s*(?:∝|=)\s*(?:k\s*)?(?:Δ|delta)?\s*p(?!\s*(?:\^|\*\*|0\.5|1/2|제곱근)))|"
        r"(?:제곱근|루트|square\s*root).{0,20}(?:연산|처리|추출).{0,16}(?:불필요|필요\s*없|사용하지\s*않)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_constriction_flow = bool(
        re.search(
            r"유로.{0,8}축소|단면적.{0,8}(?:축소|감소)|vena\s*contracta|q\s*=\s*a\s*\*?\s*v|연속\s*방정식|베르누이|bernoulli",
            full,
        )
        and re.search(
            r"(?:유속|속도).{0,14}(?:증가|빨라|높아)|정압.{0,14}(?:감소|낮아|하강)|차압.{0,16}(?:유량|간접\s*측정)",
            full,
        )
    )
    has_sqrt_relation = bool(
        re.search(
            r"(?:Δp|delta\s*p|차압).{0,16}(?:q\^?2|q²|유량의?\s*제곱)|"
            r"(?:q|유량).{0,20}(?:제곱근|루트|√|\\sqrt|square\s*root)|"
            r"제곱근\s*(?:처리|연산|추출)",
            full,
        )
    )
    spans = _collect_spans(
        lines,
        re.compile(
            r"유로.{0,8}축소|vena\s*contracta|q\s*=\s*a\s*\*?\s*v|베르누이|bernoulli|제곱근|\\sqrt|Δp|차압으로\s*유량"
        ),
    )
    if has_constriction_flow and has_sqrt_relation:
        return "SATISFIED", spans
    if has_constriction_flow or has_sqrt_relation:
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_odp_02_measurement_system_architecture_signal_chain(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """ODP-02: Orifice plate, taps, impulse line, DP transmitter, signal processor/DCS & single sqrt."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    wrong_pat = re.compile(
        r"(?:차압\s*전송기|전송기).{0,18}(?:와|및|과).{0,18}dcs.{0,22}모두.{0,18}제곱근.{0,14}(?:중복|동시|이중)\s*적용|"
        r"오리피스판.{0,20}(?:직접\s*전기\s*신호|도압관.{0,12}불필요)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_primary_and_impulse = bool(
        re.search(r"오리피스\s*판|압력\s*탭|pressure\s*tap", full)
        and re.search(r"impulse\s*line|도압관", full)
    )
    has_secondary_and_dcs = bool(
        re.search(r"차압\s*전송기|차압전송기|dp\s*transmitter|압력\s*계|diaphram|다이어프램|정전\s*용량|capacitance", full)
        and re.search(r"신호\s*처리|신호처리기|(?<![a-z])dcs(?![a-z])|전기\s*신호|제곱근\s*연산", full)
    )
    spans = _collect_spans(
        lines,
        re.compile(r"오리피스\s*판|압력\s*탭|impulse\s*line|도압관|차압\s*전송기|차압전송기|신호\s*처리|(?<![a-z])dcs(?![a-z])"),
    )
    if has_primary_and_impulse and has_secondary_and_dcs:
        return "SATISFIED", spans
    if has_primary_and_impulse or has_secondary_and_dcs:
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_odp_03_fluid_properties_density_viscosity_compensation(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """ODP-03: Density/viscosity/T/P effects on Cd/dp and compensation; flags ODP-E006."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    # ODP-E006: fluid density/T/P changes have no effect or need no compensation
    wrong_pat = re.compile(
        r"(?:밀도|점도|온도|압력).{0,24}(?:변화|변동).{0,24}(?:차압|유량\s*측정|정확도).{0,16}(?:영향.{0,6}없|무관)|"
        r"밀도.{0,12}(?:변화|변동).{0,18}보정.{0,12}(?:불필요|필요\s*없)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_property_effect = bool(
        re.search(r"밀도|density|ρ", full)
        and re.search(r"점도|viscosity|유량\s*계수|유량계수|방출\s*계수|reynolds|레이놀즈|차압", full)
        and re.search(r"영향|변화|변동|일정하지\s*않", full)
    )
    has_pt_compensation = bool(
        re.search(r"온도.{0,12}압력|온도.{0,10}밀도|압력.{0,10}밀도", full)
        and re.search(r"보정|보상|일정해야", full)
    )
    spans = _collect_spans(
        lines,
        re.compile(r"밀도.{0,12}점도|유량계수|방출계수|온도.{0,8}압력.{0,16}밀도|보정"),
    )
    if has_property_effect and has_pt_compensation:
        return "SATISFIED", spans
    if has_property_effect or has_pt_compensation:
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_odp_04_installation_straight_run_geometry_orientation(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """ODP-04: Upstream disturbance, standards-based straight run, plate orientation/concentricity/edge/taps; flags ODP-E002."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    # ODP-E002: claims 3~5D straight run alone suffices after elbow/bend
    wrong_pat = re.compile(
        r"(?:곡선부|엘보|벤드|밸브).{0,20}(?:이후|전후|후)?\s*3\s*[~–-]\s*5\s*d.{0,16}(?:직선부|직관부|직관\s*길이).{0,10}(?:필요|충분|적합)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_straight_run_disturbance = bool(
        re.search(r"엘보|밸브|곡선부|상류.{0,12}(?:교란|선회|왜곡)|유속\s*분포", full)
        and re.search(r"직관\s*길이|직관부|직선부", full)
        and re.search(r"설치\s*조건|계기\s*기준|표준|iso\s*5167|β|beta|베타", full)
    )
    has_plate_tap_checks = bool(
        re.search(r"오리피스.{0,10}(?:방향|동심도|모서리)|동심도|베벨|모서리", full)
        and re.search(r"압력\s*탭|탭\s*위치", full)
    )
    spans = _collect_spans(
        lines,
        re.compile(r"직관\s*길이|직관부|유속\s*분포|동심도|모서리|압력\s*탭"),
    )
    if has_straight_run_disturbance and has_plate_tap_checks:
        return "SATISFIED", spans
    if has_straight_run_disturbance or has_plate_tap_checks:
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_odp_05_operating_range_turndown_low_flow_error(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """ODP-05: 1/2 flow -> 1/4 DP low-flow SNR/zero error & span/turndown; flags ODP-E003."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    # ODP-E003: half flow gives half DP, or unlimited turndown without low-flow error
    wrong_pat = re.compile(
        r"유량.{0,12}(?:절반|1\s*/\s*2).{0,18}차압.{0,12}(?:절반|1\s*/\s*2)|"
        r"저유량.{0,20}(?:정밀도|오차).{0,16}(?:저하\s*없|영향\s*없|문제\s*없)|"
        r"turndown.{0,20}(?:제한.{0,6}없|무제한)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_low_flow_quadratic_error = bool(
        re.search(r"(?:절반|1\s*/\s*2|저유량).{0,24}(?:1\s*/\s*4|4분의\s*1|급감|작아|감소)", full)
        and re.search(r"신호\s*대\s*잡음비|(?<![a-z])snr(?![a-z])|영점\s*오차|분해능|정밀도", full)
    )
    has_span_turndown = bool(
        re.search(r"(?:최소|최대).{0,10}유량|유량\s*범위|운전\s*범위", full)
        and re.search(r"전송기\s*범위|span|레인지|turndown|rangeability|레인저빌리티", full)
    )
    spans = _collect_spans(
        lines,
        re.compile(r"1\s*/\s*4|신호\s*대\s*잡음비|(?<![a-z])snr(?![a-z])|영점\s*오차|turndown|전송기\s*범위"),
    )
    if has_low_flow_quadratic_error and has_span_turndown:
        return "SATISFIED", spans
    if has_low_flow_quadratic_error or has_span_turndown:
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_odp_06_field_impulse_line_diagnostics_zero_check(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """ODP-06: Impulse line blockage/leak/gas bubble/condensate causing bias/lag & zero check."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    wrong_pat = re.compile(
        r"(?:도압관|impulse\s*line).{0,20}(?:막히|막힘|기포|응축액).{0,20}차압.{0,14}(?:영향.{0,6}없|정상\s*측정)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_failure_modes = bool(
        re.search(r"impulse\s*line|도압관", full)
        and re.search(r"막힘|폐색|누설|기포|응축액|동결", full)
    )
    has_effect_and_checks = bool(
        re.search(r"편향|오차|응답\s*지연|지시\s*이상|이상", full)
        and re.search(r"점검|영점\s*확인|zero|균압|벤트|드레인|판단", full)
    )
    spans = _collect_spans(
        lines,
        re.compile(r"impulse\s*line|도압관|막힘|누설|기포|응축액|영점\s*확인"),
    )
    if has_failure_modes and has_effect_and_checks:
        return "SATISFIED", spans
    if has_failure_modes or (re.search(r"impulse\s*line|도압관", full) and has_effect_and_checks):
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_odp_07_error_classification_and_sis_sil_boundary(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """ODP-07: Random vs systematic error limits + calibration interval alone cannot establish SIL; flags ODP-E004, ODP-E005."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    # ODP-E004: repeat measurements remove systematic error
    # ODP-E005: shortening inspection/calibration interval alone satisfies SIL grade
    wrong_pat = re.compile(
        r"반복\s*측정.{0,20}계통\s*오차.{0,14}(?:제거|해결|없앨|보정)|"
        r"(?:점검|교정)\s*(?:주기|시점)\s*단축.{0,18}(?<![a-z])sil(?![a-z]).{0,12}(?:만족|달성|충족|보장)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_error_distinction = bool(
        re.search(r"반복\s*측정", full)
        and re.search(r"무작위\s*오차|우연\s*오차|random\s*error", full)
        and re.search(r"계통\s*오차|systematic\s*error", full)
        and re.search(r"제거하지\s*못|제거할\s*수\s*없|교정|점검|한계", full)
    )
    has_sil_boundary = bool(
        re.search(r"(?<![a-z])sil(?![a-z])|안전계장|(?<![a-z])sif(?![a-z])", full)
        and re.search(r"교정\s*주기.{0,14}(?:만족|결정|입증).{0,10}않|단독|proof[\s-]*test|sif.{0,16}(?:요구사항|검증)", full)
    )
    spans = _collect_spans(
        lines,
        re.compile(r"반복\s*측정|무작위\s*오차|계통\s*오차|(?<![a-z])sil(?![a-z])|(?<![a-z])sif(?![a-z])|proof[\s-]*test"),
    )
    if has_error_distinction and has_sil_boundary:
        return "SATISFIED", spans
    if has_error_distinction or has_sil_boundary:
        return "PARTIAL", spans
    return "MISSING", []
