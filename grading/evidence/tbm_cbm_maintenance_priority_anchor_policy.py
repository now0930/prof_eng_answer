"""Bounded deterministic relation policies for TBM vs CBM Priority Topic Pack (TCBM-01..07).

Enforces:
- Source-grounded SATISFIED / PARTIAL / MISSING boundaries for tbm_cbm_01..tbm_cbm_07
- Explicit misconception detection (TCBM-E001..TCBM-E006) as WRONG with grounded
  source spans, while excluding quoted or negated misconceptions.
"""

from __future__ import annotations

import re
import unicodedata

TBM_CBM_PRIORITY_TOPIC_ID = (
    "preventive_tbm_condition_based_cbm_maintenance_priority_selection"
)

_QUOTED_OR_NEGATED = re.compile(
    r'["“”「」『』\'`]|(?:라고|라는)\s*(?:주장|가정|인용|오해|표현|단정|오류|생각|말)|'
    r"틀린\s*(?:주장|예|표현|논리|생각)|잘못된\s*(?:주장|예|표현|논리|생각)|오개념|오해|혼동|"
    r"(?:금지|해서는\s*안|아니다|아니며|아니라|아니고|아니므로|볼\s*수\s*없|볼\s*것이\s*아니|"
    r"단정(?:하|할\s*수)\s*(?:없|않|지\s*않)|동일하지\s*않|같지\s*않|"
    r"정할\s*수\s*없|고정(?:하|되|할\s*수)\s*(?:없|지\s*않|는\s*것이\s*아니)|"
    r"예방(?:하|할\s*수)\s*(?:없|지\s*않|는\s*것은\s*아니)|"
    r"적합하지\s*않|우월하지\s*않|저렴한\s*것은\s*아니|"
    r"생략(?:해|하)(?:도\s*된|서는\s*안)|없다고\s*(?:이해|생각|단정)(?:하면|해서는)\s*안)"
)

_SHORT_HEADING_PAT = re.compile(
    r"^\s*(?:#{1,4}\s*|\d+[.)]\s*|[ⅠⅡⅢⅣⅤⅥ]+[.)]?\s*)[^.!?。]{1,42}$"
)

_TBM_TOKEN = r"tbm|예방\s*보전|예방\s*정비|시간\s*기반\s*(?:보전|정비)|주기\s*(?:교체|보전|정비)"
_CBM_TOKEN = r"cbm|상태\s*기반\s*(?:보전|정비)|상태\s*감시\s*정비"
_CM_TOKEN = r"사후\s*보전|사후\s*정비|run[\s-]*to[\s-]*failure|\b(?:cm|rtf)\b"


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


def evaluate_tbm_cbm_01_tbm_cbm_definition_and_trigger_basis(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """TCBM-01: Compare TBM (time/cycle trigger) vs CBM (condition monitoring trigger) & PM/CM/PdM; flags TCBM-E001."""
    full = _norm(answer_text)

    wrong_pat = re.compile(
        rf"(?:{_TBM_TOKEN}).{{0,28}}(?:물리적?\s*상태|진동|온도|열화\s*징후).{{0,18}}(?:기준|기반|모니터링)|"
        rf"(?:{_CBM_TOKEN}).{{0,28}}(?:고정\s*시간|달력\s*주기|일정\s*경과\s*시간만).{{0,16}}(?:기준|기반|교체)|"
        rf"(?:{_CBM_TOKEN}).{{0,26}}(?:고장\s*(?:발생\s*)?후\s*(?:수리|복구)|{_CM_TOKEN})(?:와|과)?\s*(?:동일|같다|이다)"
    )

    has_tbm_basis = bool(
        re.search(_TBM_TOKEN, full)
        and re.search(
            r"시간\s*(?:기준|기반|경과)|운전\s*시간|사용\s*(?:시간|횟수|량)|일정\s*주기|정기\s*(?:교체|정비|복원)",
            full,
        )
    )
    has_cbm_basis = bool(
        re.search(_CBM_TOKEN, full)
        and re.search(
            r"상태\s*(?:기준|기반|모니터링|감시|평가)|물리적\s*상태|진동|온도|전류|윤활유|초음파",
            full,
        )
        and re.search(r"이상\s*징후|열화\s*징후|임계|기준치|조기\s*(?:인식|검출)|모니터링|감시", full)
    )
    has_mention = bool(
        re.search(_TBM_TOKEN, full) and re.search(_CBM_TOKEN, full)
    )

    return _judge_anchor(
        answer_text,
        wrong_pat=wrong_pat,
        satisfied=has_tbm_basis and has_cbm_basis,
        partial=has_tbm_basis or has_cbm_basis or has_mention,
        span_pat=re.compile(rf"{_TBM_TOKEN}|{_CBM_TOKEN}|시간\s*기준|상태\s*기준|모니터링|사후\s*보전|예지\s*보전"),
    )


def evaluate_tbm_cbm_02_failure_pattern_pf_interval_and_applicability(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """TCBM-02: Failure-pattern suitability (wear-out vs random) & P-F interval condition for CBM; flags TCBM-E003/E004."""
    full = _norm(answer_text)

    wrong_pat = re.compile(
        r"(?:열화\s*징후|p[\s-]*f\s*구간|상태\s*변화).{0,22}(?:전혀\s*)?없.{0,22}"
        r"(?:갑작스|급작|무작위|파단).{0,24}(?:cbm|상태\s*기반).{0,18}(?:사전\s*포착|예방|방지)\s*(?:가능|할\s*수\s*있)|"
        r"모든\s*무작위\s*고장.{0,20}(?:tbm|주기\s*교체).{0,12}(?:최선|가장\s*적합)"
    )

    has_tbm_pattern = bool(
        re.search(r"마모|노후|피로|연령\s*의존|wear[\s-]*out|고장률\s*증가|수명\s*분포|욕조\s*곡선|bath\s*tub", full)
        and re.search(r"무작위|random|일정\s*고장률|과잉\s*(?:정비|보전)|작업\s*유발\s*고장|적합|유효|한계", full)
    )
    has_cbm_pf = bool(
        re.search(r"p[\s-]*f\s*구간|pf\s*구간|잠재\s*고장.{0,12}기능\s*고장|열화\s*(?:가시성|진행|징후|추세)", full)
        and re.search(r"(?:점검|감시)\s*주기.{0,16}(?:짧|p[\s-]*f\s*/\s*2|이내|충분)|감지\s*가능|포착", full)
    )
    has_partial_pattern = bool(
        re.search(r"마모|무작위|p[\s-]*f\s*구간|열화\s*징후|수명\s*분포|mtbf|bath\s*tub|욕조", full)
    )

    return _judge_anchor(
        answer_text,
        wrong_pat=wrong_pat,
        satisfied=has_tbm_pattern and has_cbm_pf,
        partial=has_tbm_pattern or has_cbm_pf or has_partial_pattern,
        span_pat=re.compile(r"마모|무작위|p[\s-]*f|잠재\s*고장|열화|과잉\s*(?:정비|보전)|작업\s*유발|욕조|bath\s*tub"),
    )


def evaluate_tbm_cbm_03_cost_structure_tradeoff_and_risk_comparison(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """TCBM-03: Cost & risk trade-off (over-maintenance vs CAPEX/OPEX & LCC); flags TCBM-E002."""
    full = _norm(answer_text)

    wrong_pat = re.compile(
        rf"(?:모든\s*설비|조건과?\s*무관하게|어느\s*설비에나|무조건).{{0,26}}(?:{_CBM_TOKEN}).{{0,24}}"
        rf"(?:가장\s*저렴|총비용이\s*싸|항상\s*우월|최선)|"
        rf"(?:{_CBM_TOKEN}).{{0,24}}(?:초기\s*투자비|설비\s*중요도).{{0,18}}(?:무관하게|없이).{{0,18}}"
        rf"(?:항상|무조건).{{0,14}}(?:저렴|싸|우월|최선)"
    )

    has_tbm_cost_risk = bool(
        re.search(r"tbm|예방\s*보전|시간\s*기반", full)
        and re.search(
            r"초기\s*(?:투자|설치|센서).{0,14}(?:적|작|낮)|과잉\s*(?:교체|보전|정비)|"
            r"건전\s*부품|잔존\s*수명.{0,14}교체|수행\s*비용.{0,8}높|작업\s*유발",
            full,
        )
    )
    has_cbm_cost_tradeoff = bool(
        re.search(r"cbm|상태\s*기반", full)
        and re.search(r"불필요.{0,10}교체.{0,12}(?:줄|감소|절감)|다운타임\s*(?:절감|감소)|수행\s*비용.{0,8}낮", full)
        and re.search(
            r"센서|수집|진단\s*(?:시스템|인프라|알고리즘|모델)|분석\s*인력|초기\s*(?:투자|비용)|capex|생애\s*주기\s*비용|lcc|트레이드\s*오프|상충",
            full,
        )
    )
    has_partial_cost = bool(
        re.search(r"비용|과잉\s*(?:교체|보전)|불필요.{0,10}교체|초기\s*투자|lcc|생애\s*주기\s*비용", full)
    )

    return _judge_anchor(
        answer_text,
        wrong_pat=wrong_pat,
        satisfied=has_tbm_cost_risk and has_cbm_cost_tradeoff,
        partial=has_tbm_cost_risk or has_cbm_cost_tradeoff or has_partial_cost,
        span_pat=re.compile(r"비용|과잉|불필요.{0,10}교체|초기\s*투자|capex|lcc|생애\s*주기\s*비용|다운타임"),
    )


def evaluate_tbm_cbm_04_asset_criticality_and_consequence_first_screening(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """TCBM-04: Asset criticality & failure consequence screening before CM exclusion; flags TCBM-E005."""
    full = _norm(answer_text)

    wrong_pat = re.compile(
        r"(?:고장\s*영향|설비\s*중요도).{0,18}(?:무관하게|배제|고려하지\s*않).{0,26}"
        r"(?:설비\s*(?:가격|단가)|센서\s*수).{0,16}(?:만으로|기준).{0,16}(?:우선\s*순위|cbm)|"
        r"(?:설비\s*(?:가격|단가)|설치된\s*센서\s*(?:수|개수)|센서\s*수)\s*만으로.{0,18}"
        r"(?:보전\s*)?(?:우선\s*순위|cbm\s*적용).{0,14}(?:결정|선정)"
    )

    has_critical_consequence = bool(
        re.search(
            r"중요\s*설비|설비\s*중요도|criticality|핵심\s*설비",
            full,
        )
        and re.search(
            r"고장\s*(?:영향|결과)|안전|환경|plant\s*shutdown|플랜트\s*정지|공정\s*중단|"
            r"다운타임|생산\s*손실|리드\s*타임",
            full,
        )
    )
    has_non_critical_cm = bool(
        re.search(r"비중요|단순\s*설비|경미|영향이\s*작|고장\s*감수", full)
        and re.search(r"사후\s*(?:보전|조치)|run[\s-]*to[\s-]*failure|\bcm\b|미적용|온라인\s*조치|비용\s*최소화", full)
    )

    return _judge_anchor(
        answer_text,
        wrong_pat=wrong_pat,
        satisfied=has_critical_consequence and has_non_critical_cm,
        partial=has_critical_consequence or has_non_critical_cm,
        span_pat=re.compile(r"중요\s*설비|설비\s*중요도|고장\s*(?:영향|결과)|plant\s*shutdown|비중요|사후\s*(?:보전|조치)|run[\s-]*to[\s-]*failure"),
    )


def evaluate_tbm_cbm_05_measurability_degradation_predictability_decision_logic(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """TCBM-05: Branching within critical assets by measurability, degradation tracking & wear-out model; flags TCBM-E003/E004."""
    full = _norm(answer_text)

    # Catch both impossible-CBM and inverted R(t)/unknown-life -> TBM logic
    wrong_pat = re.compile(
        r"(?:신뢰도\s*[·/]?\s*수명\s*모델|수명\s*모델|신뢰도\s*모델|r\s*\(\s*t\s*\)).{0,24}"
        r"(?:알\s*수\s*없|모르|부재|적용이?\s*어렵).{0,24}(?:tbm|예방\s*보전|주기\s*교체).{0,16}(?:전환|적합|선정|적용)|"
        r"(?:열화\s*징후|p[\s-]*f\s*구간|상태\s*변화).{0,22}(?:전혀\s*)?없.{0,22}"
        r"(?:갑작스|급작|무작위|파단).{0,24}(?:cbm|상태\s*기반).{0,18}(?:사전\s*포착|예방|완벽)"
    )

    has_cbm_branch = bool(
        re.search(r"상태\s*(?:측정|감시)|열화\s*(?:추세|추적|예측)|p[\s-]*f\s*구간|진동.{0,12}온도", full)
        and re.search(r"가능|추적.{0,8}있|예측.{0,8}있", full)
        and re.search(r"cbm|상태\s*기반", full)
    )
    has_tbm_wearout_branch = bool(
        re.search(r"열화.{0,14}(?:어렵|불가|곤란|없|짧)|측정.{0,14}(?:어렵|불가)", full)
        and re.search(r"마모\s*수명|수명\s*모델|수명\s*분포|r\s*\(\s*t\s*\)|mtbf|와이블", full)
        and re.search(r"tbm|예방\s*보전|주기\s*(?:교체|정비)|선제적?\s*교체", full)
    )
    has_sudden_fallback = bool(
        re.search(r"급작|갑작|무작위|숨은\s*고장|hidden\s*failure", full)
        and re.search(r"이중화|재설계|proof\s*test|고장\s*탐지\s*시험|기능\s*시험|중복", full)
    )
    has_partial_branch = bool(
        re.search(r"예측\s*모델|열화\s*추적|상태\s*측정|r\s*\(\s*t\s*\)|mtbf", full)
        and re.search(r"cbm|tbm", full)
    )

    satisfied = has_cbm_branch and (has_tbm_wearout_branch or has_sudden_fallback)
    partial = has_cbm_branch or has_tbm_wearout_branch or has_sudden_fallback or has_partial_branch

    return _judge_anchor(
        answer_text,
        wrong_pat=wrong_pat,
        satisfied=satisfied,
        partial=partial,
        span_pat=re.compile(r"상태\s*(?:측정|감시)|열화\s*(?:추세|추적|예측)|마모\s*수명|r\s*\(\s*t\s*\)|mtbf|이중화|재설계|proof\s*test"),
    )


def evaluate_tbm_cbm_06_priority_selection_procedure_and_evaluation_matrix(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """TCBM-06: Stepwise priority selection procedure & evaluation matrix (criticality, measurability, spares/MTTR/LCC); flags TCBM-E005."""
    full = _norm(answer_text)

    wrong_pat = re.compile(
        r"(?:고장\s*영향|열화\s*추적).{0,24}(?:평가\s*)?없이.{0,20}(?:단일\s*단가|가격|센서\s*수)만으로.{0,18}(?:일괄\s*배정|결정)"
    )

    has_analysis_criteria = bool(
        re.search(r"중요도|고장\s*영향|다운타임|plant\s*shutdown", full)
        and re.search(r"열화\s*추적|상태\s*감시|고장\s*패턴|p[\s-]*f|수명\s*모델|r\s*\(\s*t\s*\)", full)
    )
    has_feasibility_matrix = bool(
        re.search(r"스페어|예비품|리드\s*타임|교체\s*시간|수리\s*시간|정비창|lcc|roi|생애\s*주기\s*비용|매트릭스|rcm|우선\s*순위\s*(?:선정|절차|매트릭스)", full)
        and re.search(r"cbm|tbm|사후\s*보전|전략\s*(?:배정|확정|선정)|단계", full)
    )
    has_partial_proc = bool(
        re.search(r"우선\s*순위\s*(?:선정|매트릭스)|스페어|교체\s*시간|다운타임\s*산정", full)
    )

    return _judge_anchor(
        answer_text,
        wrong_pat=wrong_pat,
        satisfied=has_analysis_criteria and has_feasibility_matrix,
        partial=has_analysis_criteria or has_feasibility_matrix or has_partial_proc,
        span_pat=re.compile(r"우선\s*순위|다운타임|스페어|예비품|교체\s*시간|정비창|매트릭스|rcm|lcc"),
    )


def evaluate_tbm_cbm_07_dynamic_feedback_monitoring_and_strategy_transition(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """TCBM-07: Post-implementation monitoring, feedback & dynamic strategy transition; flags TCBM-E006."""
    full = _norm(answer_text)

    wrong_pat = re.compile(
        r"(?:한\s*번|초기에?)\s*(?:정한|선정한|결정한)\s*(?:tbm|cbm|보전\s*(?:기법|전략)).{0,24}"
        r"(?:절대\s*변경하지\s*않|변경할\s*수\s*없|영구\s*고정)|"
        r"모든\s*설비는\s*(?:고장\s*후\s*수리|사후\s*보전|run[\s-]*to[\s-]*failure)만\s*(?:수행|적용)"
    )

    has_feedback_monitoring = bool(
        re.search(r"모니터링|피드백|정기\s*검토|pdca|알람\s*(?:적중|오경보)|실적", full)
        and re.search(r"수급|가격|r\s*\(\s*t\s*\)|정확도|조치\s*시간|기대\s*효과|비용|고장\s*이력", full)
    )
    has_dynamic_transition = bool(
        re.search(r"전환|수정|변경|재평가|조정|고정.{0,10}아니|고도화", full)
        and re.search(r"보전\s*(?:기법|방법|전략)|tbm.{0,12}cbm|가동률", full)
    )

    return _judge_anchor(
        answer_text,
        wrong_pat=wrong_pat,
        satisfied=has_feedback_monitoring and has_dynamic_transition,
        partial=has_feedback_monitoring or has_dynamic_transition,
        span_pat=re.compile(r"모니터링|피드백|pdca|보전\s*(?:기법|방법).{0,10}(?:변경|수정|전환)|가동률"),
    )
