"""Bounded deterministic relation policies for DCS/PLC Topic Pack (DCS-PLC-01..08).

Enforces:
- Source-grounded SATISFIED / PARTIAL / MISSING boundaries for dpl_01..dpl_08
- Explicit misconception/exaggeration detection (DPL-E001..DPL-E008) as WRONG
  with grounded source spans, while excluding quoted or corrected misconceptions.
"""

from __future__ import annotations

import re
import unicodedata

DCS_PLC_TOPIC_ID = "dcs_plc_process_automation_distributed_control"

_QUOTED_OR_NEGATED = re.compile(
    r'["“”「」『』]|(?:라고|라는)\s*(?:주장|가정|인용|오해|표현|단정)|'
    r"틀린\s*(?:주장|예|표현)|잘못된\s*(?:주장|예|표현)|오개념|"
    r"(?:금지|해서는\s*안|아니다|아니며|아니라|볼\s*수\s*없|보장(?:하|되)지\s*않|"
    r"불가능하다고.{0,12}(?:단정|평가|보지)|양분(?:하|해)지\s*않)"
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


_SHORT_HEADING_PAT = re.compile(
    r"^\s*(?:#{1,4}\s*|\d+[.)]\s*|[ⅠⅡⅢⅣⅤⅥ]+[.)]?\s*)[^.!?。]{1,35}$"
)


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


def evaluate_dpl_01_plc_dcs_definition_comparison(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """DCS-PLC-01: PLC/DCS definition & comparison; flags DPL-E001, DPL-E002, DPL-E006."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    # DPL-E001: PLC cannot do PID; DPL-E002: DCS cannot do sequence; DPL-E006: strict FA/PA only
    wrong_pat = re.compile(
        r"(?<![a-z])plc(?![a-z]).{0,22}(?<![a-z])pid(?![a-z]).{0,14}(?:불가능|할\s*수\s*없|못\s*한|불가)|"
        r"(?<![a-z])dcs(?![a-z]).{0,22}(?:시퀀스|sequence|논리\s*제어).{0,14}(?:불가능|할\s*수\s*없|못\s*한|불가)|"
        r"(?<![a-z])plc(?![a-z]).{0,12}(?<![a-z])fa(?![a-z]).{0,8}만.{0,20}(?<![a-z])dcs(?![a-z]).{0,12}(?<![a-z])pa(?![a-z]).{0,8}만"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_plc = bool(re.search(r"(?<![a-z])plc(?![a-z])|programmable\s*logic\s*controller", full))
    has_dcs = bool(re.search(r"(?<![a-z])dcs(?![a-z])|distributed\s*control\s*system", full))
    has_arch_diff = bool(
        re.search(r"이산\s*제어|시퀀스|기계\s*제어|범용\s*제어기", full)
        and re.search(r"연속\s*공정|분산\s*제어|다중\s*pid|통합\s*운전|아키텍처|분산\s*노드", full)
    )
    spans = _collect_spans(lines, re.compile(r"(?<![a-z])(?:plc|dcs)(?![a-z])|이산\s*제어|연속\s*공정|아키텍처"))

    if has_plc and has_dcs and has_arch_diff:
        return "SATISFIED", spans
    if has_plc and has_dcs:
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_dpl_02_plc_system_architecture(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """DCS-PLC-02: PLC components & relay replacement / reprogramming."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    has_plc = bool(re.search(r"\bplc\b|programmable\s*logic", full))
    comp_count = sum(
        bool(cond)
        for cond in (
            re.search(r"\bcpu\b|프로세서", full),
            re.search(r"input\s*module|output\s*module|입출력|\bi/o\b", full),
            re.search(r"memory|메모리|프로그램|programming\s*device|통신", full),
            re.search(r"릴레이\s*제어|재프로그래밍|하드와이어링|시퀀스|타이머|카운터|인터록|모터\s*기동", full),
        )
    )
    spans = _collect_spans(
        lines,
        re.compile(r"\bplc\b|릴레이|재프로그래밍|input\s*module|output\s*module|\bcpu\b|타이머|카운터"),
    )

    if has_plc and comp_count >= 3:
        return "SATISFIED", spans
    if has_plc and comp_count >= 1:
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_dpl_03_dcs_system_architecture(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """DCS-PLC-03: DCS components (Controller, I/O, Network, Operator/Engineering Workstation, Historian/Alarm)."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    has_dcs = bool(re.search(r"\bdcs\b|분산\s*제어\s*시스템", full))
    comp_count = sum(
        bool(cond)
        for cond in (
            re.search(r"controller|컨트롤러|제어기", full),
            re.search(r"\bi/o\b|입출력|현장\s*계기|field\s*instrument", full),
            re.search(r"control\s*network|제어\s*(?:네트워크|망)", full),
            re.search(r"operator\s*workstation|engineering\s*workstation|운전원\s*(?:스테이션|단말|워크스테이션)|엔지니어링\s*(?:스테이션|워크스테이션)|\bhmi\b", full),
            re.search(r"historian|히스토리안|알람|alarm|이력", full),
        )
    )
    spans = _collect_spans(
        lines,
        re.compile(r"operator\s*workstation|engineering\s*workstation|control\s*network|제어\s*네트워크|controller|historian|히스토리안"),
    )

    if has_dcs and comp_count >= 4:
        return "SATISFIED", spans
    if has_dcs and comp_count >= 2:
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_dpl_04_dcs_distributed_control_spof(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """DCS-PLC-04: Distributed control & SPOF mitigation; flags DPL-E007."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    # DPL-E007: distributed control means ONLY installing multiple controllers
    wrong_pat = re.compile(
        r"분산\s*제어는.{0,20}제어기를\s*여러\s*대\s*설치하는\s*것만을\s*의미"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_distributed = bool(
        re.search(
            r"분산\s*제어|제어\s*(?:기능|루프).{0,15}분산|"
            r"여러\s*제어\s*(?:노드|컴퓨터|제어기)|"
            r"다중\s*제어\s*컴퓨터|제어\s*컴퓨터\s*여러\s*대",
            full,
        )
    )
    has_spof_or_isolation = bool(
        re.search(
            r"단일\s*고장점|single\s*point\s*of\s*failure|\bspof\b|"
            r"(?:장애|고장)\s*(?:영향|파급).{0,10}(?:국소화|범위\s*(?:제한|축소)|격리|확산\s*(?:방지|제한))|"
            r"장애\s*격리|"
            r"(?:일부\s*(?:노드|제어기)|한\s*대가)\s*(?:장애|고장).{0,24}전체\s*(?:공정|플랜트)",
            full,
        )
    )
    spans = _collect_spans(
        lines,
        re.compile(
            r"단일\s*고장점|\bspof\b|(?:장애|고장)\s*(?:영향|파급|격리|국소화)|"
            r"분산\s*제어|제어\s*컴퓨터\s*여러\s*대|배선\s*거리"
        ),
    )

    if has_distributed and has_spof_or_isolation:
        return "SATISFIED", spans
    if has_distributed or has_spof_or_isolation:
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_dpl_05_dcs_redundancy_availability(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """DCS-PLC-05: Redundancy & availability; flags DPL-E003, DPL-E004, DPL-E008."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    # DPL-E003: all DCS default redundant; DPL-E004: redundancy alone guarantees Fail-safe;
    # DPL-E008: DCS guarantees zero process downtime
    wrong_pat = re.compile(
        r"모든\s*dcs는.{0,28}기본\s*이중화|"
        r"dcs\s*이중화만으로.{0,18}(?:fail[\s-]*safe|안전성).{0,12}(?:보장|확보)|"
        r"dcs를\s*사용하면.{0,18}(?:공정\s*중단|정지)(?:이|가)?\s*(?:절대\s*)?발생하지\s*않|"
        r"이중화만으로\s*무정지\s*운전이\s*(?:절대\s*)?보장"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_redundancy = bool(re.search(r"이중화|redundancy|주[·ㆍ/\s]*대기|예비\s*(?:하드웨어|장치|구성품|제어기)", full))
    has_failover_or_availability = bool(
        re.search(r"절체|failover|가용성|운전\s*연속성|연속\s*운전|상태\s*진단|고장\s*시\s*예비", full)
    )
    spans = _collect_spans(lines, re.compile(r"이중화|redundancy|절체|가용성|운전\s*연속성|예비\s*(?:제어기|장치)"))

    if has_redundancy and has_failover_or_availability:
        return "SATISFIED", spans
    if has_redundancy:
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_dpl_06_dcs_process_automation_rationale(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """DCS-PLC-06: Why DCS is widely used in continuous process automation."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    has_alarm_history = bool(re.search(r"알람|alarm|이력\s*(?:분석|관리)|시간\s*기록|historian", full))
    has_industry_or_rationale = bool(
        re.search(r"정유|석유화학|화학\s*플랜트|발전|제철|제지|공정\s*자동화|적용\s*(?:이유|배경)|널리\s*사용", full)
    )
    cues = [
        bool(re.search(r"연속\s*공정|정유|석유화학|화학\s*플랜트|발전|제철|제지", full)),
        bool(re.search(r"다중\s*(?:pid\s*)?루프|다수의\s*(?:pid|제어\s*루프|공정\s*변수)", full)),
        bool(re.search(r"통합\s*(?:감시|운전)|중앙\s*운전실", full)),
        has_alarm_history,
    ]
    spans = _collect_spans(
        lines,
        re.compile(r"연속\s*공정|다중\s*(?:pid\s*)?루프|중앙\s*운전실|통합\s*(?:감시|운전)|알람|이력\s*(?:분석|관리)"),
    )

    if sum(cues) >= 3 and (has_alarm_history or has_industry_or_rationale):
        return "SATISFIED", spans
    if sum(cues) >= 1:
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_dpl_07_plc_dcs_convergence_selection(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """DCS-PLC-07: PLC/DCS functional convergence, Fieldbus & holistic selection criteria."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    has_convergence = bool(
        re.search(
            r"기능\s*중첩|기능이?\s*(?:서로\s*)?겹치|경계.{0,12}(?:모호|중첩|융합)|연계.{0,10}통합|fieldbus|필드버스",
            full,
        )
    )
    has_selection = bool(
        re.search(r"선정\s*기준|공정\s*특성|생애주기\s*비용|\blcc\b|유지보수성|종합\s*고려|종합해\s*선택", full)
    )
    spans = _collect_spans(
        lines,
        re.compile(
            r"기능\s*중첩|기능이?\s*(?:서로\s*)?겹치|경계|fieldbus|필드버스|"
            r"선정\s*기준|공정\s*특성|생애주기|\blcc\b|유지보수|종합\s*고려|종합해\s*선택|연계"
        ),
    )

    if has_convergence and has_selection:
        return "SATISFIED", spans
    if has_convergence or has_selection:
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_dpl_08_dcs_sis_sil_boundary(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """DCS-PLC-08: BPCS(DCS) vs SIS/SIL boundary; flags DPL-E005."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    # DPL-E005: DCS itself guarantees or natively provides SIL
    wrong_pat = re.compile(
        r"(?<![a-z])dcs(?![a-z]).{0,15}(?:자체가|는)\s*(?<![a-z])sil(?![a-z]).{0,15}(?:기본\s*지원|보장|확보)|"
        r"(?<![a-z])dcs(?![a-z]).{0,18}(?:만으로|존재만으로).{0,15}(?:안전\s*기능|(?<![a-z])sil(?![a-z])).{0,10}(?:확보|보장)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_bpcs_sis = bool(
        re.search(r"(?<![a-z])sis(?![a-z])|safety\s*instrumented|(?:비상\s*)?안전\s*(?:정지\s*)?계장\s*시스템", full)
    )
    if not has_bpcs_sis:
        unqualified_sil_claim = _find_wrong_spans(
            lines,
            re.compile(
                r"(?<![a-z])dcs(?![a-z]).{0,40}(?<![a-z])sil(?![a-z])\s*(?:대응|확보|인증)\s*(?:장점|강점|유리)"
            ),
        )
        if unqualified_sil_claim:
            return "WRONG", unqualified_sil_claim
    has_distinction = bool(
        re.search(
            r"(?<![a-z])bpcs(?![a-z])|독립성|독립\s*(?:설계|된|적으로\s*분리)|안전\s*상태|역할\s*구분|"
            r"(?<![a-z])sil(?![a-z]).{0,18}(?:구분|별개|인증|위험\s*분석|설계)",
            full,
        )
    )
    spans = _collect_spans(
        lines,
        re.compile(
            r"(?<![a-z])(?:bpcs|sis|sil)(?![a-z])|(?:비상\s*)?안전\s*(?:정지\s*)?계장\s*시스템|독립성|독립적으로\s*분리|안전\s*상태"
        ),
    )

    if has_bpcs_sis and has_distinction:
        return "SATISFIED", spans
    if has_bpcs_sis or re.search(r"(?<![a-z])(?:sil|bpcs)(?![a-z])", full):
        return "PARTIAL", spans
    return "MISSING", []
