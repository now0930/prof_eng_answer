"""Bounded deterministic relation policies for Bathtub Curve Topic Pack (BT-01..07)."""

from __future__ import annotations

import re
import unicodedata

BATHTUB_CURVE_TOPIC_ID = (
    "bathtub_curve_failure_rate_instrumentation_maintenance_strategy"
)

_QUOTED_OR_NEGATED = re.compile(
    r'["“”「」『』\'`]|(?:라고|라는)\s*(?:주장|가정|인용|오해|표현|단정|오류|생각|말)|'
    r"틀린\s*(?:주장|예|표현|논리|생각)|잘못된\s*(?:주장|예|표현|논리|생각)|오개념|오해|혼동|"
    r"(?:금지|해서는\s*안|아니다|아니며|아니라|아니고|아니므로|않는다|않고|않으며|않아야|"
    r"볼\s*수\s*없|한정(?:하|해)(?:지|서는)\s*않|적절하지\s*않|결정하지\s*않|피해야|"
    r"정할\s*수\s*없|대신하지\s*는?\s*않|동일하지\s*않|해결(?:하|할\s*수)\s*없|적합하지\s*않)"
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
    return (body_spans or heading_spans)[:limit]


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


def _judge_anchor(
    answer_text: str,
    *,
    wrong_pat: re.Pattern[str] | None,
    satisfied: bool,
    partial: bool,
    span_pat: re.Pattern[str],
) -> tuple[str, list[dict[str, int]]]:
    lines = _iter_line_spans(answer_text)
    if wrong_pat is not None:
        wrong_spans = _find_wrong_spans(lines, wrong_pat)
        if wrong_spans:
            return "WRONG", wrong_spans
    spans = _collect_spans(lines, span_pat)
    if satisfied:
        return "SATISFIED", spans
    if partial:
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_bt_01_bathtub_curve_three_regions_definition(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """BT-01: Three bathtub-curve regions and failure-rate trends; flags BT-E001."""
    full = _norm(answer_text)
    wrong_pat = re.compile(
        r"초기\s*(?:고장기?)?.{0,22}고장률.{0,14}(?:계속\s*)?(?:증가|상승)|"
        r"마모\s*(?:고장기?)?.{0,22}고장률.{0,14}(?:감소|하락|낮고\s*일정)"
    )
    has_early = bool(re.search(r"초기\s*(?:고장|결함|기)?", full) and re.search(r"높|감소|하락|줄어", full))
    has_random = bool(re.search(r"우발\s*(?:고장|기)?|중기|유효\s*수명", full) and re.search(r"일정|낮|완만", full))
    has_wear = bool(re.search(r"마모\s*(?:고장|기)?|말기|wear[\s-]*out", full) and re.search(r"증가|상승|높", full))
    has_curve = bool(re.search(r"욕조\s*곡선|bathtub", full) and re.search(r"고장률|신뢰성\s*모델|운전\s*시간", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=wrong_pat,
        satisfied=has_early and has_random and has_wear,
        partial=(has_early or has_random or has_wear) and (has_curve or (has_early + has_random + has_wear) >= 2),
        span_pat=re.compile(r"욕조\s*곡선|bathtub|초기\s*고장|우발\s*고장|마모\s*고장|고장률"),
    )


def evaluate_bt_02_early_failure_causes_and_burnin_commissioning(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """BT-02: Early failure covers manufacturing/wiring/commissioning + Burn-in/FAT/SAT/RCA; flags BT-E002."""
    full = _norm(answer_text)
    wrong_pat = re.compile(
        r"초기\s*고장.{0,24}(?:오직|단지|오로지)\s*설계\s*(?:결함|문제|오류)(?:뿐|만|에서\s*발생)|"
        r"초기\s*고장.{0,22}(?:설치|배선|시운전).{0,14}(?:무관|해당.{0,6}없)"
    )
    has_broad_causes = bool(re.search(r"제조|조립|설치|배선|초기\s*설정|시운전\s*과정", full))
    has_activities = bool(
        re.search(
            r"screening|스크리닝|burn[\s-]*in|번인|(?<![a-z])fat(?![a-z])|(?<![a-z])sat(?![a-z])|"
            r"시운전\s*점검|(?<![a-z])rca(?![a-z])|고장\s*원인\s*분석",
            full,
        )
    )
    has_early_support = bool(
        re.search(r"초기\s*(?:고장|결함)", full)
        and re.search(r"가속\s*(?:시험|노화)|피드백|이중화|예비품|시험|검출|제거", full)
    )
    return _judge_anchor(
        answer_text,
        wrong_pat=wrong_pat,
        satisfied=has_broad_causes and has_activities,
        partial=has_broad_causes or has_activities or has_early_support,
        span_pat=re.compile(r"초기\s*고장|설치|배선|시운전|screening|burn[\s-]*in|fat|sat|rca|가속|피드백"),
    )


def evaluate_bt_03_random_failure_characteristics_and_countermeasures(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """BT-03: Random failure unpredictability + functional tests/diagnostics/redundancy/conditional CBM; flags BT-E003."""
    full = _norm(answer_text)
    wrong_pat = re.compile(
        r"(?:모든|전체|모든\s*유형의)\s*우발\s*고장.{0,24}(?:cbm|상태\s*기반).{0,18}(?:해결|예방|방지|적용\s*가능)|"
        r"우발\s*고장기.{0,20}(?:모든|전체).{0,16}(?:cbm|상태\s*기반)\s*(?:만으로|일괄)"
    )
    has_random = bool(
        re.search(r"우발\s*(?:고장|기)?|random\s*failure", full)
        and re.search(r"무작위|예측.{0,12}(?:어렵|어려운|불가|곤란)|일정", full)
    )
    has_tests_diag = bool(
        re.search(r"기능\s*시험|proof\s*test|자체\s*진단|잠재\s*고장", full)
        and re.search(r"이중화|예비품|고장\s*후\s*교체|run[\s-]*to[\s-]*failure|상태\s*감시|cbm", full)
    )
    has_partial_cue = bool(
        re.search(r"우발\s*(?:고장|기)|중기", full)
        and re.search(r"고장률|무작위|기능\s*시험|자체\s*진단|이중화|예비품|작업자\s*실수|호환성", full)
    )
    return _judge_anchor(
        answer_text,
        wrong_pat=wrong_pat,
        satisfied=has_random and has_tests_diag,
        partial=has_random or has_tests_diag or has_partial_cue,
        span_pat=re.compile(r"우발\s*고장|무작위|기능\s*시험|자체\s*진단|run[\s-]*to[\s-]*failure|이중화|예비품"),
    )


def evaluate_bt_04_wearout_failure_tbm_cbm_and_renewal(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """BT-04: Wear-out degradation accumulation + TBM/CBM/renewal + spares/obsolescence; flags BT-E004."""
    full = _norm(answer_text)
    wrong_pat = re.compile(
        r"(?:수명|마모).{0,18}(?:관계|상관).{0,10}없.{0,18}(?:무작위|우발).{0,18}"
        r"(?:tbm|고정\s*주기\s*교체|일괄\s*교체).{0,12}(?:최선|가장\s*적합)"
    )
    has_wear = bool(
        re.search(r"마모\s*(?:고장|기)?|말기|wear[\s-]*out", full)
        and re.search(r"노후화|열화\s*누적|고장률.{0,10}(?:증가|상승)|설계\s*수명", full)
    )
    has_strategy = bool(
        re.search(r"(?<![a-z])tbm(?![a-z])|예방\s*교체|시간\s*기반", full)
        or re.search(r"(?<![a-z])cbm(?![a-z])|상태\s*기반\s*교체|상태\s*기반\s*보전", full)
        or re.search(r"수리|설비\s*갱신|설비\s*교체", full)
    )
    has_lifecycle_ctx = bool(
        re.search(r"교체\s*주기|운전\s*(?:환경|조건)|수명\s*자료|보증\s*수명|사용\s*빈도|단종|예비품", full)
    )
    return _judge_anchor(
        answer_text,
        wrong_pat=wrong_pat,
        satisfied=has_wear and has_strategy and has_lifecycle_ctx,
        partial=has_wear and (has_strategy or has_lifecycle_ctx),
        span_pat=re.compile(r"마모\s*고장|노후화|열화\s*누적|tbm|cbm|예방\s*교체|설비\s*갱신|단종"),
    )


def evaluate_bt_05_cbm_tbm_observability_and_life_prerequisites(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """BT-05: CBM observability/predictability + TBM age-failure relation prerequisites; flags BT-E005."""
    full = _norm(answer_text)
    wrong_pat = re.compile(
        r"(?:cbm|상태\s*기반).{0,45}설비\s*중요도\s*만(?:으로|에\s*따라)?.{0,18}(?:결정|선정|적용)|"
        r"설비\s*중요도\s*만(?:으로|에\s*따라)\s*(?:cbm|상태\s*기반).{0,18}(?:적용|결정)"
    )
    has_cbm_prereq = bool(
        re.search(r"(?<![a-z])cbm(?![a-z])|상태\s*기반|상태\s*감시", full)
        and re.search(r"상태.{0,10}측정|관측\s*가능", full)
        and re.search(r"열화.{0,12}(?:추적|예측)|고장.{0,10}(?:예측|판단)", full)
    )
    has_tbm_or_mode = bool(
        (
            re.search(r"(?<![a-z])tbm(?![a-z])|예방\s*교체", full)
            and re.search(r"수명.{0,12}고장률.{0,12}관계|교체\s*주기.{0,12}(?:설정|산정)", full)
        )
        or re.search(r"고장\s*모드.{0,14}(?:특성|따라|선정|결정)|기계적으로\s*연결하지\s*않", full)
    )
    return _judge_anchor(
        answer_text,
        wrong_pat=wrong_pat,
        satisfied=has_cbm_prereq and has_tbm_or_mode,
        partial=has_cbm_prereq or has_tbm_or_mode,
        span_pat=re.compile(r"상태.{0,10}측정|열화.{0,12}추적|관측\s*가능|수명.{0,10}고장률|고장\s*모드"),
    )


def evaluate_bt_06_holistic_strategy_selection_and_ccf_constraints(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """BT-06: Holistic criteria including criticality, safety/env/prod impact, cost/availability, CCF, and component-level selection."""
    full = _norm(answer_text)
    has_impact = bool(re.search(r"설비\s*중요도|안전.{0,10}환경|생산\s*영향|고장\s*영향", full))
    has_cost_avail = bool(re.search(r"비용|경제성|가용도|신뢰성", full))
    has_ccf_or_part = bool(
        re.search(r"공통\s*원인\s*고장|(?<![a-z])ccf(?![a-z])|부품\s*(?:및\s*고장\s*모드)?별|고장\s*모드별|투자\s*우선\s*순위", full)
    )
    score = sum(int(flag) for flag in (has_impact, has_cost_avail, has_ccf_or_part))
    return _judge_anchor(
        answer_text,
        wrong_pat=None,
        satisfied=score == 3,
        partial=score >= 2,
        span_pat=re.compile(r"중요도|안전|가용도|비용|공통\s*원인\s*고장|ccf|부품.{0,10}고장\s*모드"),
    )


def evaluate_bt_07_operational_support_spares_obsolescence_and_feedback(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """BT-07: Vendor collaboration, response time, replacement priority, spares/obsolescence, and standby operation."""
    full = _norm(answer_text)
    has_vendor = bool(re.search(r"(?:제조사|공급사).{0,14}(?:협업|피드백|지원|협조|개선)", full))
    has_response_prio = bool(re.search(r"대응\s*시간.{0,10}단축|교체\s*우선\s*순위|부품별\s*교체", full))
    has_spares_standby = bool(re.search(r"단종|예비품|standby|대기\s*운용", full))
    hits = sum(int(flag) for flag in (has_vendor, has_response_prio, has_spares_standby))
    return _judge_anchor(
        answer_text,
        wrong_pat=None,
        satisfied=hits >= 2,
        partial=hits == 1,
        span_pat=re.compile(r"제조사|공급사|대응\s*시간|교체\s*우선\s*순위|단종|예비품|standby"),
    )
