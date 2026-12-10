"""Bounded deterministic relation policies for RBD, Importance Analysis & Redundancy Design Topic Pack (RIR-01..07).

Enforces:
- Source-grounded SATISFIED / PARTIAL / MISSING boundaries for rir_01..rir_07
- Explicit misconception detection (RIR-E001..RIR-E006) as WRONG with grounded
  source spans, while excluding quoted/negated misconceptions, RBD/FTA duality
  explanations, and pure series-system illustrative examples.
"""

from __future__ import annotations

import re
import unicodedata

RBD_IMPORTANCE_REDUNDANCY_TOPIC_ID = (
    "reliability_block_diagram_importance_analysis_redundancy_design"
)

_QUOTED_OR_NEGATED = re.compile(
    r'["“”「」『』\'`]|(?:라고|라는)\s*(?:주장|가정|인용|오해|표현|단정|오류|생각)|'
    r"틀린\s*(?:주장|예|표현)|잘못된\s*(?:주장|예|표현)|오개념|오해|혼동|"
    r"(?:금지|해서는\s*안|아니다|아니며|아니라|아니고|볼\s*수\s*없|볼\s*것이\s*아니|"
    r"단정(?:하|할\s*수)\s*(?:없|않|지\s*않)|동일하지\s*않|같지\s*않|취급하지\s*않|취급해서는\s*안|"
    r"보장(?:하|되)(?:지\s*않|는\s*것은\s*아니)|보장할\s*수\s*없|입증(?:하|되)(?:지\s*않|는\s*것은\s*아니)|"
    r"결정(?:하|되)(?:지\s*않|는\s*것은\s*아니)|최선(?:이|은)\s*아니|항상\s*최선(?:이|은)\s*아니|"
    r"생략(?:해|하)(?:도\s*된|서는\s*안)|없다고\s*(?:이해|생각|단정)(?:하면|해서는)\s*안)"
)

_DUALITY_EXCEPTION = re.compile(
    r"쌍대|dual(?:ity)?|변환\s*(?:가능|할\s*수)|상호\s*변환"
)

_SERIES_ONLY_EXAMPLE = re.compile(
    r"(?:단순\s*|순수\s*)?직렬\s*(?:시스템|구조|계).{0,24}(?:가정|예시|경우|에서는)|"
    r"(?:가정|예시).{0,24}직렬\s*(?:시스템|구조|계)"
)

_SHORT_HEADING_PAT = re.compile(
    r"^\s*(?:#{1,4}\s*|\d+[.)]\s*|[ⅠⅡⅢⅣⅤⅥ]+[.)]?\s*)[^.!?。]{1,42}$"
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
    *,
    extra_guard: re.Pattern[str] | None = None,
) -> list[dict[str, int]]:
    hits: list[dict[str, int]] = []
    for s, e, raw, norm in lines:
        if not pattern.search(norm):
            continue
        if _QUOTED_OR_NEGATED.search(raw) or _QUOTED_OR_NEGATED.search(norm):
            continue
        if extra_guard is not None and (extra_guard.search(raw) or extra_guard.search(norm)):
            continue
        hits.append({"start": s, "end": e})
    return hits


def evaluate_rir_01_rbd_success_logic_and_construction_procedure(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """RIR-01: RBD is a success-logic diagram and follows boundary -> block -> topology -> calc/verify; flags RIR-E001."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    # RIR-E001: RBD treated as failure-path diagram (like FTA) or mere physical wiring diagram
    wrong_pat = re.compile(
        r"(?:rbd|신뢰성\s*블록도).{0,40}(?:실패\s*경로|고장\s*경로)(?:를|을)?\s*(?:전개|표현)하는\s*(?:실패\s*논리|고장\s*논리|도식|그림|모델)|"
        r"(?:rbd|신뢰성\s*블록도).{0,60}(?:단순\s*)?(?:물리적?\s*)?(?:배선도|계통도|회로도)(?:와|과)?\s*(?:동일|같다|이다)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat, extra_guard=_DUALITY_EXCEPTION)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_rbd_success = bool(
        re.search(r"rbd|신뢰성\s*블록도|reliability\s*block\s*diagram", full)
        and re.search(r"성공\s*(?:경로|논리|기능)|success\s*path", full)
    )
    has_procedure = bool(
        re.search(r"경계|요구\s*기능|성공.{0,8}기준|운전\s*조건", full)
        and re.search(r"블록\s*(?:분할|구성|정의)|기능\s*블록", full)
        and re.search(r"직렬|병렬|k[\s-]*out[\s-]*of[\s-]*n|r_s|r_p|∏|\bprod\b", full)
        and re.search(r"독립|신뢰도\s*(?:계산|산정)|수리|ccf|검증", full)
    )
    spans = _collect_spans(
        lines,
        re.compile(r"rbd|신뢰성\s*블록도|성공\s*경로|성공\s*논리|블록\s*분할|직렬|병렬|k[\s-]*out[\s-]*of[\s-]*n"),
    )
    if has_rbd_success and has_procedure:
        return "SATISFIED", spans
    if has_rbd_success or (
        re.search(r"rbd|신뢰성\s*블록도", full)
        and re.search(r"직렬|병렬|성공|작성\s*절차|블록", full)
    ):
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_rir_02_rbd_vs_fta_fmea_role_and_direction(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """RIR-02: Distinguish starting questions & directions of FMEA, FTA, RBD, Importance; flags RIR-E001/RIR-E002."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    # RIR-E001 (RBD==FTA) & RIR-E002 (FMEA/FTA direction inverted or FTA single cause only)
    wrong_pat = re.compile(
        r"(?:rbd|신뢰성\s*블록도).{0,18}(?:와|과)\s*(?:fta|결함수).{0,22}(?:완전히\s*)?(?:동일|같은\s*그림|같은\s*기법|차이가\s*없)|"
        r"fmea.{0,28}(?:연역적|top[\s-]*down|하향식|하향\s*전개)|"
        r"fmea.{0,24}(?:단순\s*)?원인만\s*(?:찾|나열)(?:는|하는)\s*(?:기법|절차|분석)|"
        r"fta.{0,28}(?:귀납적|bottom[\s-]*up|상향식|상향\s*전개)|"
        r"fta.{0,30}(?:하나의\s*원인만\s*표현|단일\s*원인만\s*표현|복합\s*원인.{0,16}(?:표현|나타낼)\s*수\s*없)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat, extra_guard=_DUALITY_EXCEPTION)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_rbd_fta_contrast = bool(
        re.search(r"rbd|신뢰성\s*블록도", full)
        and re.search(r"fta|결함수", full)
        and re.search(r"성공\s*(?:경로|논리|여부)|어떻게.{0,12}성공", full)
        and re.search(r"실패\s*(?:경로|논리)|top\s*event|왜.{0,14}실패|and/or|and·or|논리\s*게이트", full)
    )
    has_fmea_and_importance_role = bool(
        re.search(r"fmea", full)
        and re.search(r"귀납적|bottom[\s-]*up|무엇이\s*고장|고장\s*형태|failure\s*mode", full)
        and re.search(r"중요도\s*분석|우선순위|어떤\s*부품", full)
    )
    spans = _collect_spans(
        lines,
        re.compile(r"fmea|fta|rbd|성공\s*논리|실패\s*논리|귀납적|연역적|top\s*event|출발\s*질문|우선순위"),
    )
    if has_rbd_fta_contrast and has_fmea_and_importance_role:
        return "SATISFIED", spans
    if has_rbd_fta_contrast or (
        re.search(r"rbd|신뢰성\s*블록도", full)
        and re.search(r"fta|fmea", full)
        and re.search(r"성공|실패|고장\s*형태|방향|질문", full)
    ):
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_rir_03_function_mode_cause_effect_separation(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """RIR-03: Separate Function, Signal format (4-20 mA), Failure Mode, Cause, Local/System Effect; flags RIR-E003."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    # RIR-E003: 4-20 mA treated as function itself or impulse line blockage unconditionally goes Output High
    wrong_pat = re.compile(
        r"4\s*[~–-]\s*20\s*ma.{0,18}(?:신호\s*형식|신호\s*범위)이?\s*아니라\s*(?:계측\s*)?기능\s*(?:자체|그\s*자체|이다|이며)|"
        r"4\s*[~–-]\s*20\s*ma\s*(?:출력\s*)?자체가\s*(?:계측기의\s*|계측\s*)?기능(?:이다|이며|이고|임)|"
        r"(?:도압관|impulse\s*line).{0,20}막(?:힘|히면|힐\s*때).{0,22}(?:무조건|항상|반드시).{0,20}(?:output\s*high|압력\s*고지시|최대\s*출력|상한)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_func_signal_mode = bool(
        re.search(r"기능|function", full)
        and re.search(r"4\s*[~–-]\s*20\s*ma|신호\s*형식|신호\s*범위|출력\s*특성", full)
        and re.search(r"고장\s*형태|failure\s*mode|출력\s*고정|output\s*high|편향|드리프트|단절", full)
    )
    has_cause_and_effects = bool(
        re.search(r"원인|cause|도압관|impulse\s*line", full)
        and re.search(r"국부\s*영향|local\s*effect|압력\s*(?:고|오)지시", full)
        and re.search(r"시스템\s*영향|system\s*effect|compressor\s*trip|공정\s*정지|설비\s*트립|트립", full)
    )
    spans = _collect_spans(
        lines,
        re.compile(r"4\s*[~–-]\s*20\s*ma|신호\s*형식|고장\s*형태|failure\s*mode|국부\s*영향|시스템\s*영향|도압관|impulse\s*line"),
    )
    if has_func_signal_mode and has_cause_and_effects:
        return "SATISFIED", spans
    if has_func_signal_mode or has_cause_and_effects:
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_rir_04_component_importance_measures_and_metrics(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """RIR-04: Quantitative importance measures (Birnbaum, Criticality, FV, RAW/RRW) & series vs complex RBD; flags RIR-E004."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    # RIR-E004: Claiming lowest reliability component unconditionally determines importance/priority in ALL structures
    wrong_pat = re.compile(
        r"(?:모든|어떠한|전체)\s*(?:시스템|rbd)?\s*구조(?:에서|와\s*무관하게).{0,28}(?:개별\s*)?신뢰도가\s*가장\s*낮은\s*부품이\s*(?:항상|무조건)\s*(?:가장\s*중요|최우선)|"
        r"rbd\s*구조(?:와|나).{0,16}무관하게.{0,22}신뢰도\s*수치만(?:으로)?\s*(?:중요도|개선\s*우선순위)(?:가|를)\s*(?:결정|확정)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat, extra_guard=_SERIES_ONLY_EXAMPLE)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_measures = bool(
        re.search(r"중요도\s*(?:분석|지표|평가)|importance", full)
        and re.search(r"birnbaum|번바움|i_b|∂r_s/∂r_i|criticality|크리티컬리티|i_cr|fussell[\s-]*vesely|퍼셀[\s-]*베젤리|i_fv|\braw\b|\brrw\b", full)
    )
    has_structure_nuance = bool(
        re.search(r"직렬", full)
        and re.search(r"병렬|복합|중복\s*경로|단일\s*고장점|spof", full)
        and re.search(
            r"민감도|기여도|최소\s*절단\s*집합|minimal\s*cut\s*set|"
            r"신뢰도(?:가|는|의)?\s*(?:가장\s*낮|차이|변화)",
            full,
        )
    )
    spans = _collect_spans(
        lines,
        re.compile(r"birnbaum|criticality|fussell[\s-]*vesely|\braw\b|\brrw\b|중요도|단일\s*고장점|spof|직렬"),
    )
    if has_measures and has_structure_nuance:
        return "SATISFIED", spans
    if has_measures or (
        re.search(r"중요도", full)
        and re.search(r"신뢰도.{0,18}(?:영향|민감|기여|우선|plc)", full)
    ):
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_rir_05_improvement_priority_holistic_criteria(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """RIR-05: Holistic improvement priority (RBD structure, impact severity, importance metrics, CCF, cost); flags RIR-E004."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    # RIR-E004: Single lowest reliability value unconditionally dictates improvement priority
    wrong_pat = re.compile(
        r"(?:고장\s*영향|ccf|비용|구조)(?:을|를)?\s*고려하지\s*않고.{0,22}신뢰도\s*(?:수치)?만(?:으로)?\s*(?:개선\s*)?우선순위를\s*(?:확정|결정)|"
        r"단순\s*신뢰도\s*수치\s*하나만(?:으로)?\s*(?:개선\s*)?우선순위가\s*(?:무조건|항상)\s*확정"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat, extra_guard=_SERIES_ONLY_EXAMPLE)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_priority = bool(
        re.search(r"개선\s*우선순위|우선\s*(?:개선|검토)|우선순위", full)
        and re.search(r"고장\s*영향|심각도|안전|설비\s*정지", full)
        and re.search(r"비용|경제성|개선\s*가능|정비|공간|유지보수", full)
        and re.search(r"ccf|공통원인고장|중요도\s*지표|시스템\s*구성|rbd", full)
    )
    spans = _collect_spans(
        lines,
        re.compile(r"우선순위|우선\s*검토|고장\s*영향|심각도|비용|유지보수|ccf|공통원인고장"),
    )
    if has_priority:
        return "SATISFIED", spans
    if re.search(r"우선순위|우선\s*(?:개선|검토)", full) and re.search(
        r"영향|비용|ccf|구조|중요도", full
    ):
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_rir_06_evidence_based_redundancy_and_voting_selection(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """RIR-06: Why -> What -> How redundancy rationale & active/standby/voting safety-vs-availability tradeoffs; flags RIR-E005."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    # RIR-E005: Single voting scheme (e.g. 1oo2) always optimal, or 1oo2/2oo2 safety vs spurious trip inverted
    wrong_pat = re.compile(
        r"(?:1oo2|2oo2|2oo3).{0,20}(?:구조|방식)?(?:가|는|은)\s*(?:(?:조건과\s*무관하게|모든\s*경우(?:에)?|언제나|항상)\s*)+(?:최선|최적)|"
        r"1oo2.{0,22}2oo2보다.{0,18}(?:불필요\s*트립|오동작\s*트립|spurious\s*trip)(?:이|을|를)?\s*(?:더\s*적|줄이|감소)|"
        r"2oo2.{0,22}1oo2보다.{0,18}(?:안전성|안전측|위험고장\s*억제)(?:이|가)?\s*(?:더\s*높|더\s*우수|유리)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_rationale_flow = bool(
        re.search(r"중복\s*설계|이중화|voting|보팅", full)
        and re.search(r"근거|중요도\s*분석|취약|단일\s*고장|spof", full)
        and re.search(r"능동\s*병렬|대기\s*중복|standby|1oo2|2oo2|2oo3|k[\s-]*out[\s-]*of[\s-]*n", full)
    )
    has_tradeoff = bool(
        re.search(r"안전성|fail[\s-]*safe|안전측|위험\s*고장", full)
        and re.search(r"가용성|spurious\s*trip|불필요(?:한)?\s*트립|오동작\s*트립", full)
        and re.search(r"상충|trade[\s-]*off|균형|허용도|선정|비교", full)
    )
    spans = _collect_spans(
        lines,
        re.compile(r"중복\s*설계|근거|능동\s*병렬|대기\s*중복|1oo2|2oo2|2oo3|voting|상충|trade[\s-]*off|spurious\s*trip|불필요.{0,4}트립"),
    )
    if has_rationale_flow and has_tradeoff:
        return "SATISFIED", spans
    if has_rationale_flow or has_tradeoff:
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_rir_07_redundancy_limits_ccf_and_verification_boundary(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """RIR-07: Independence assumption limits (CCF, switch/voter SPOF) & diagnostic/proof-test verification boundary; flags RIR-E006."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    # RIR-E006: Redundancy or voting alone guarantees reliability/availability/SIL regardless of CCF/SPOF/testing
    wrong_pat = re.compile(
        r"(?:중복\s*설계|이중화|voting|보팅|1oo2|2oo3).{0,32}"
        r"(?:만으로.{0,24}(?:시스템\s*신뢰도|신뢰도|가용도|sil).{0,16}(?:자동\s*)?(?:보장|만족|달성|입증)|"
        r"(?:적용|구성)하면.{0,24}(?:시스템\s*신뢰도|신뢰도|가용도|sil).{0,16}자동\s*(?:보장|만족|달성|입증))|"
        r"이중화(?:를)?\s*적용하면\s*공통원인고장.{0,12}(?:무시|걱정\s*없|발생하지\s*않)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_ccf_spof_limits = bool(
        re.search(r"ccf|공통원인고장|독립성\s*가정", full)
        and re.search(r"절체\s*스위치|보팅\s*로직|공통\s*전원|물리적?\s*분리|다양성|diversity|독립\s*(?:전원|배관|정비|교정)", full)
    )
    has_verification = bool(
        re.search(r"진단|diagnostic|proof[\s-]*test|기능\s*시험|정기\s*시험|고장\s*이력|피드백", full)
        and re.search(r"검증|보장(?:하|되)지\s*않|제한|한계|종합", full)
    )
    spans = _collect_spans(
        lines,
        re.compile(r"ccf|공통원인고장|독립성|절체\s*스위치|물리적?\s*분리|다양성|diversity|proof[\s-]*test|기능\s*시험|종합\s*검증"),
    )
    if has_ccf_spof_limits and has_verification:
        return "SATISFIED", spans
    if has_ccf_spof_limits or has_verification:
        return "PARTIAL", spans
    return "MISSING", []
