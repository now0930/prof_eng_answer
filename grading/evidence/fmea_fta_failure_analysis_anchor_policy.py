"""Bounded deterministic relation policies for Instrumentation FMEA & FTA Topic Pack (FF-01..07).

Enforces:
- Source-grounded SATISFIED / PARTIAL / MISSING boundaries for ff_01..ff_07
- Explicit misconception detection (FF-E001..FF-E006) as WRONG with grounded
  source spans, while excluding quoted or negated misconceptions.
"""

from __future__ import annotations

import re
import unicodedata

FMEA_FTA_TOPIC_ID = (
    "instrumentation_fmea_fta_failure_analysis_procedure_application_differences"
)

_QUOTED_OR_NEGATED = re.compile(
    r'["“”「」『』\'`]|(?:라고|라는)\s*(?:주장|가정|인용|오해|표현|단정|오류|생각)|'
    r"틀린\s*(?:주장|예|표현)|잘못된\s*(?:주장|예|표현)|오개념|오해|혼동|"
    r"(?:금지|해서는\s*안|아니다|아니며|아니라|아니고|볼\s*수\s*없|볼\s*것이\s*아니|"
    r"단정(?:하|할\s*수)\s*(?:없|않|지\s*않)|동일하지\s*않|같지\s*않|"
    r"보장(?:하|되)(?:지\s*않|는\s*것은\s*아니)|보장할\s*수\s*없|입증(?:하|되)(?:지\s*않|는\s*것은\s*아니)|"
    r"생략(?:해|하)(?:도\s*된|서는\s*안)|없다고\s*(?:이해|생각|단정)(?:하면|해서는)\s*안)"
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


def evaluate_ff_01_fmea_definition_inductive_bottom_up(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """FF-01: FMEA is inductive (Bottom-Up), centered on failure modes & effects; flags FF-E001/FF-E002."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    # FF-E001 (FMEA direction inverted) or FF-E002 (FMEA marks no failures/effects or cause-only)
    wrong_pat = re.compile(
        r"fmea.{0,28}(?:연역적|top[\s-]*down|하향식|하향\s*전개)|"
        r"fmea.{0,30}(?:고장(?:이나\s*영향)?|영향)(?:은|는)?\s*(?:표기|분석|평가)(?:하|되)지\s*않|"
        r"fmea.{0,24}(?:단순\s*)?원인만\s*(?:찾|나열)(?:는|하는)\s*(?:기법|절차|분석)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_inductive = bool(
        re.search(r"fmea|고장\s*모드\s*(?:및\s*)?영향\s*분석", full)
        and re.search(
            r"귀납적|bottom[\s-]*up|상향식|상향\s*전개|"
            r"(?:부품|항목|기능)\s*(?:단위|수준).{0,20}(?:상위|시스템)",
            full,
        )
    )
    has_mode_effect = bool(
        re.search(r"fmea|고장\s*모드\s*(?:및\s*)?영향\s*분석", full)
        and re.search(r"고장\s*모드|failure\s*mode", full)
        and re.search(r"영향|effect", full)
        and re.search(r"식별|평가|분석|도출|검토|전개", full)
    )
    spans = _collect_spans(
        lines,
        re.compile(r"fmea|귀납적|bottom[\s-]*up|고장\s*모드|failure\s*mode|영향|effect"),
    )
    if has_inductive and has_mode_effect:
        return "SATISFIED", spans
    if has_inductive or has_mode_effect or (
        re.search(r"fmea", full) and re.search(r"고장\s*모드|failure\s*mode", full)
    ):
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_ff_02_fmea_procedure_boundary_mode_effect_action(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """FF-02: FMEA procedure (boundary/function -> failure mode -> effect/cause -> detection/risk -> action)."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    wrong_pat = re.compile(
        r"fmea.{0,28}(?:영향\s*평가|검출|개선\s*조치).{0,14}(?:불필요|생략|하지\s*않)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_fmea = bool(re.search(r"fmea|고장\s*모드\s*(?:및\s*)?영향\s*분석", full))
    has_boundary_and_mode = bool(
        has_fmea
        and re.search(r"분석\s*(?:범위|수준|경계)|시스템\s*경계|기능.{0,18}기준|대상\s*(?:부품|항목|기능)", full)
        and re.search(r"고장\s*모드|failure\s*mode", full)
        and re.search(r"식별|도출|정의|목록|정리", full)
    )
    has_effect_risk_action = bool(
        has_fmea
        and re.search(r"(?:국부|상위|최종)?\s*영향|effect", full)
        and re.search(r"원인|메커니즘|cause", full)
        and re.search(r"예방|검출|심각도|발생도|위험도|rpn|fmeca|개선\s*조치|완화", full)
    )
    spans = _collect_spans(
        lines,
        re.compile(r"fmea|분석\s*(?:범위|경계)|고장\s*모드|국부|상위.{0,8}영향|검출|위험도|개선\s*조치|fmeca"),
    )
    if has_boundary_and_mode and has_effect_risk_action:
        return "SATISFIED", spans
    if has_boundary_and_mode or has_effect_risk_action or (
        has_fmea and re.search(r"절차|모드|설계.{0,12}고장|원인.{0,12}대응", full)
    ):
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_ff_03_function_signal_mode_cause_boundary(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """FF-03: Separate Function, Signal (4-20 mA), Failure Mode, and Cause by analysis boundary; flags FF-E005."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    # FF-E005: 4-20 mA is the function itself, or impulse line blockage unconditionally goes Output High
    wrong_pat = re.compile(
        r"4\s*[~–-]\s*20\s*ma.{0,18}(?:신호\s*범위가?\s*아니라\s*)?(?:계측\s*)?기능\s*(?:자체|그\s*자체|이다)|"
        r"(?:도압관|impulse\s*line).{0,20}막힘.{0,22}(?:무조건|항상|반드시).{0,20}(?:output\s*high|최대\s*출력|상한|20\s*ma\s*초과)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_func_signal_mode = bool(
        re.search(r"기능|function", full)
        and re.search(r"4\s*[~–-]\s*20\s*ma|신호\s*범위|전류\s*신호|0\s*ma", full)
        and re.search(r"출력\s*고정|편향|드리프트|간헐\s*단절|단절|잡음|응답\s*지연|고장\s*모드|failure\s*mode", full)
    )
    has_boundary_cause = bool(
        re.search(r"도압관|impulse\s*line|압력\s*측정\s*루프|분석\s*(?:수준|경계)", full)
        and re.search(r"막힘|원인|메커니즘|cause", full)
        and re.search(r"(?:수준|경계|위치|공정\s*조건|장비\s*사양|설정).{0,24}(?:달라|구분|확인|고장\s*모드|오차\s*방향)", full)
    )
    spans = _collect_spans(
        lines,
        re.compile(r"4\s*[~–-]\s*20\s*ma|신호\s*범위|출력\s*고정|편향|드리프트|도압관|impulse\s*line|분석\s*(?:수준|경계)"),
    )
    if has_func_signal_mode and has_boundary_cause:
        return "SATISFIED", spans
    if has_func_signal_mode or has_boundary_cause:
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_ff_04_fta_definition_deductive_top_down_gates(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """FF-04: FTA is deductive (Top-Down) from Top Event with AND/OR gates & multiple paths; flags FF-E001/FF-E003/FF-E004."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    # FF-E001 (FTA direction inverted), FF-E003 (AND/OR inverted), FF-E004 (FTA single cause only)
    wrong_pat = re.compile(
        r"fta.{0,28}(?:귀납적|bottom[\s-]*up|상향식|상향\s*전개)|"
        r"and\s*(?:게이트|논리|gate).{0,24}(?:하나만|어느\s*하나|둘\s*중\s*하나)(?:라도)?\s*(?:발생|성립)|"
        r"or\s*(?:게이트|논리|gate).{0,24}(?:모두|동시에|전부)\s*(?:발생|성립)해야|"
        r"fta.{0,30}(?:하나의\s*원인만\s*표현|단일\s*원인만\s*표현|복합\s*원인.{0,16}(?:표현|나타낼)\s*수\s*없)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_deductive_top = bool(
        re.search(r"fta|결함수", full)
        and re.search(r"연역적|top[\s-]*down|하향식|하향\s*전개|위에서\s*아래", full)
        and re.search(r"top\s*event|정상\s*사건|최상위\s*사건|최상위\s*사고|root", full)
    )
    has_gates_and_paths = bool(
        re.search(r"and|or", full)
        and re.search(r"게이트|논리|gate", full)
        and re.search(r"중간\s*사건|기본\s*사건|원인\s*경로|여러\s*갈래|복합\s*원인|원인\s*조합|leaf", full)
        and re.search(r"모두|동시|하나\s*이상|어느\s*하나|조합|성립", full)
    )
    spans = _collect_spans(
        lines,
        re.compile(r"fta|연역적|top[\s-]*down|top\s*event|정상\s*사건|and|or|중간\s*사건|기본\s*사건"),
    )
    if has_deductive_top and has_gates_and_paths:
        return "SATISFIED", spans
    if has_deductive_top or has_gates_and_paths or (
        re.search(r"fta|결함수", full)
        and re.search(r"top\s*event|root|최상위", full)
        and re.search(r"and|or", full)
    ):
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_ff_05_fta_procedure_top_event_tree_evaluation(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """FF-05: FTA procedure (unambiguous Top Event & boundary -> tree with AND/OR -> MCS / quantitative eval -> action)."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    has_fta = bool(re.search(r"fta|결함수", full))
    has_top_event_tree = bool(
        has_fta
        and re.search(r"top\s*event|정상\s*사건|최상위\s*사건|root", full)
        and re.search(
            r"불필요한\s*(?:오동작\s*)?정지|오동작\s*정지|정지\s*실패|정상\s*보호\s*정지|"
            r"시스템\s*경계|운전\s*조건|모호하지\s*않|정의|설정",
            full,
        )
        and re.search(r"and|or", full)
    )
    has_eval_action = bool(
        has_fta
        and re.search(
            r"minimal\s*cut\s*set|최소\s*절단\s*집합|"
            r"(?:정성적?|정량적?)\s*(?:분석|평가)|"
            r"기본\s*사건\s*(?:확률|고장률)|종속성|공통원인|ccf|취약\s*경로|개선\s*대책",
            full,
        )
    )
    spans = _collect_spans(
        lines,
        re.compile(r"top\s*event|불필요한.{0,8}정지|정지\s*실패|시스템\s*경계|minimal\s*cut\s*set|최소\s*절단\s*집합|정량적|정성적|기본\s*사건"),
    )
    if has_top_event_tree and has_eval_action:
        return "SATISFIED", spans
    if has_top_event_tree or has_eval_action or (
        has_fta and re.search(r"원인.{0,12}나열|leaf|하부\s*노드|조합", full)
    ):
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_ff_06_fmea_fta_application_differences(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """FF-06: Application differences between FMEA and FTA (direction, starting question, strengths/limits); flags FF-E001/FF-E006."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    wrong_pat = re.compile(
        r"(?:fmea.{0,16}fta|fta.{0,16}fmea).{0,26}(?:완전히\s*동일|같은\s*기법|동일한\s*기법|차이가\s*없)|"
        r"fmea.{0,24}(?:연역적|top[\s-]*down)|fta.{0,24}(?:귀납적|bottom[\s-]*up)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_direction_contrast = bool(
        re.search(r"fmea", full)
        and re.search(r"fta", full)
        and re.search(r"귀납적|bottom[\s-]*up|상향", full)
        and re.search(r"연역적|top[\s-]*down|하향", full)
    )
    has_strength_limit_contrast = bool(
        re.search(r"fmea", full)
        and re.search(r"fta", full)
        and re.search(r"고장\s*모드.{0,16}영향|빠짐없이|체계적|망라적|단일\s*고장", full)
        and re.search(r"조합|and/or|복수\s*사건|사고\s*경로|top\s*event.{0,20}(?:누락|경계|한계)", full)
    )
    spans = _collect_spans(
        lines,
        re.compile(r"차이점|귀납적|연역적|bottom[\s-]*up|top[\s-]*down|망라적|조합|사고\s*경로|강점|한계"),
    )
    if has_direction_contrast and has_strength_limit_contrast:
        return "SATISFIED", spans
    if has_direction_contrast or has_strength_limit_contrast or (
        re.search(r"fmea", full)
        and re.search(r"fta", full)
        and re.search(r"차이|단순화|명확|고장\s*모드", full)
    ):
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_ff_07_complementary_use_and_lifecycle_reliability_boundary(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """FF-07: Complementary FMEA+FTA use across lifecycle & reliability/SIL verification boundary; flags FF-E006."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    wrong_pat = re.compile(
        r"(?:fmea|fta|이중화|중복|voting|투표).{0,32}"
        r"(?:만으로.{0,20}(?:시스템\s*신뢰도|신뢰도|sil).{0,16}(?:자동\s*)?(?:보장|만족|달성|입증)|"
        r"(?:적용|수행)하면.{0,20}(?:시스템\s*신뢰도|신뢰도|sil).{0,16}자동\s*(?:보장|만족|달성|입증))"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_complementary_lifecycle = bool(
        re.search(r"fmea", full)
        and re.search(r"fta", full)
        and re.search(r"상호\s*보완|보완|함께\s*사용|연계|상세화", full)
        and re.search(r"수명\s*주기|life\s*cycle|설계|운전|피드백", full)
    )
    has_verification_boundary = bool(
        re.search(r"ccf|공통원인고장|진단|기능\s*시험|proof[\s-]*test|v&v|검증|운영\s*자료|운전\s*이력", full)
        and re.search(r"보장(?:하|되)지\s*않|단독.{0,12}(?:불가|부족)|종합\s*검증|함께\s*검토|redundancy|voting|투표", full)
    )
    spans = _collect_spans(
        lines,
        re.compile(r"상호\s*보완|수명\s*주기|life\s*cycle|ccf|공통원인고장|v&v|voting|redundancy|종합\s*검증"),
    )
    if has_complementary_lifecycle and has_verification_boundary:
        return "SATISFIED", spans
    if has_complementary_lifecycle or has_verification_boundary or (
        re.search(r"수명\s*주기|life\s*cycle|설계.{0,12}제작.{0,12}폐기", full)
        and re.search(r"voting|redundancy|v&v|신뢰도", full)
    ):
        return "PARTIAL", spans
    return "MISSING", []
