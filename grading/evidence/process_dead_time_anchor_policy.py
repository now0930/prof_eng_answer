"""Bounded deterministic relation policies for Process Control Dead Time Topic Pack (DT-01..07)."""

from __future__ import annotations

import re
import unicodedata

PROCESS_DEAD_TIME_TOPIC_ID = "process_control_dead_time_causes_impact_compensation"

_QUOTED_OR_NEGATED = re.compile(
    r'["“”「」『』\'`]|(?:라고|라는)\s*(?:주장|가정|인용|오해|표현|단정|오류|생각|말)|'
    r"틀린\s*(?:주장|예|표현|논리|생각)|잘못된\s*(?:주장|예|표현|논리|생각)|오개념|오해|혼동|"
    r"(?:금지|해서는\s*안|아니다|아니며|아니라|아니고|아니므로|않는다|않고|않으며|않아야|"
    r"볼\s*수\s*없|없앨\s*수\s*없|불가하|발생할\s*수\s*있|취약|민감|불안정해질\s*수)"
)

_SHORT_HEADING_PAT = re.compile(
    r"^\s*(?:#{1,4}\s*|\d+[.)]\s*|[ⅠⅡⅢⅣⅤⅥ]+[.)]?\s*)[^.!?。]{1,42}$"
)


def _norm(value: str) -> str:
    cleaned = re.sub(r"\\(?:tau|omega|theta|cdot|times)\b", " ", value)
    cleaned = re.sub(r"\$", "", cleaned)
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", cleaned).casefold()).strip()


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


def evaluate_dt_01_dead_time_definition_and_transfer_model(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """DT-01: Dead time definition vs time constant + e^(-Ls) phase lag; flags DT-E001/E002."""
    full = _norm(answer_text)
    wrong_pat = re.compile(
        r"e\^.{0,12}(?:위상\s*진상|phase\s*lead)|"
        r"(?:불감\s*시간|dead\s*time).{0,22}(?:위상\s*(?:여유|지연)|안정성).{0,16}(?:영향\s*(?:이|가)?\s*없|무관)|"
        r"(?:불감\s*시간|dead\s*time).{0,16}시정수.{0,12}(?:완전히\s*)?(?:동일|같다|구분\s*(?:불필요|없))"
    )
    has_def = bool(
        re.search(r"입력.{0,18}(?:출력|응답|최초|처음).{0,18}(?:시간|지연|소요)|순수\s*(?:시간\s*)?지연", full)
    )
    has_distinct_or_tf = bool(
        re.search(r"시정수|동적\s*응답\s*시간|time\s*constant", full)
        or re.search(r"e\^\s*[({-]?\s*-|전달\s*함수.{0,18}(?:위상\s*지연|크기)", full)
    )
    return _judge_anchor(
        answer_text,
        wrong_pat=wrong_pat,
        satisfied=has_def and has_distinct_or_tf,
        partial=has_def or bool(re.search(r"e\^\s*[({-]?\s*-|불감\s*시간|dead\s*time", full)),
        span_pat=re.compile(r"불감\s*시간|dead\s*time|시정수|동적\s*응답|e\^|위상\s*지연"),
    )


def evaluate_dt_02_dead_time_generation_sources_in_control_loop(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """DT-02: Four dead-time generation paths (process transport, sensor, controller, FCE)."""
    full = _norm(answer_text)
    has_proc = bool(re.search(r"수송\s*지연|물질\s*수송|d\s*/\s*v|배관\s*이동|혼합\s*지연|열전달", full))
    has_sensor = bool(re.search(r"센서|계측기|분석기|샘플링|신호\s*(?:변환|처리)\s*지연", full))
    has_ctrl = bool(re.search(r"제어기|(?<![a-z])(?:plc|dcs)(?![a-z])|스캔|연산\s*(?:주기|시간)|통신\s*지연", full))
    has_fce = bool(re.search(r"최종\s*제어\s*요소|(?<![a-z])fce(?![a-z])|구동기|밸브|정지\s*마찰|stiction|dead\s*band|불감대", full))
    count = sum(int(x) for x in (has_proc, has_sensor, has_ctrl, has_fce))
    return _judge_anchor(
        answer_text,
        wrong_pat=None,
        satisfied=count >= 3,
        partial=count >= 1,
        span_pat=re.compile(r"수송|d/v|센서|계측기|샘플링|제어기|plc|최종\s*제어\s*요소|fce|밸브|정지\s*마찰"),
    )


def evaluate_dt_03_stability_phase_lag_and_performance_degradation(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """DT-03: Phase/gain margin shrinkage, oscillation, tracking/regulation degradation, L/tau."""
    full = _norm(answer_text)
    has_margin = bool(re.search(r"위상\s*여유|이득\s*여유|phase\s*margin|gain\s*margin|위상\s*지연|진동|헌팅|불안정", full))
    has_perf = bool(
        re.search(r"추종|tracking|외란|regulation|정착\s*시간|오버\s*슈트|overshoot|제어\s*성능|l\s*/", full)
    )
    return _judge_anchor(
        answer_text,
        wrong_pat=None,
        satisfied=has_margin and has_perf,
        partial=has_margin or has_perf,
        span_pat=re.compile(r"위상\s*여유|이득\s*여유|phase\s*margin|tracking|regulation|오버\s*슈트|정착\s*시간|불안정"),
    )


def evaluate_dt_04_process_and_hardware_dead_time_reduction(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """DT-04: Process/hardware mitigation (sensor location, flow velocity, positioner, scan speed); flags DT-E005."""
    full = _norm(answer_text)
    wrong_pat = re.compile(
        r"(?:설비|하드웨어|배관|밸브).{0,16}(?:개선|변경)\s*없이.{0,16}소프트웨어\s*(?:설정)?만으로.{0,22}"
        r"수송\s*지연.{0,12}(?:0|없앨|없애|제거)"
    )
    hits = sum(
        int(bool(re.search(pat, full)))
        for pat in (
            r"(?:센서|계측기|검출단|측정점).{0,18}(?:위치|거리|근접|가까|단축|이설)",
            r"유속.{0,14}(?:증대|증가|높)|인라인|샘플링\s*(?:배관|주기).{0,10}(?:단축|감소|고속)",
            r"포지셔너|positioner|볼륨\s*부스터|스틱션|마찰\s*(?:저감|개선)",
            r"(?:plc|dcs|제어기|스캔|통신).{0,12}(?:주기|시간).{0,10}(?:단축|감소|고속)",
        )
    )
    return _judge_anchor(
        answer_text,
        wrong_pat=wrong_pat,
        satisfied=hits >= 2,
        partial=hits == 1,
        span_pat=re.compile(r"센서.{0,14}(?:위치|거리|근접)|유속|포지셔너|볼륨\s*부스터|스캔.{0,10}단축"),
    )


def evaluate_dt_05_smith_predictor_dead_time_compensation(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """DT-05: Smith Predictor dead-time cancellation + plant-model mismatch sensitivity; flags DT-E004."""
    full = _norm(answer_text)
    wrong_pat = re.compile(
        r"(?:스미스\s*예측기|smith\s*predictor).{0,32}(?:모델\s*불일치|model\s*mismatch).{0,24}"
        r"(?:오차|불안정|성능\s*저하).{0,14}(?:전혀\s*)?(?:없다|생기지\s*않|발생하지\s*않|면역)"
    )
    has_smith = bool(re.search(r"스미스\s*예측기|smith\s*predictor", full))
    has_mechanism = bool(re.search(r"내부\s*(?:공정\s*)?모델|특성\s*방정식|지연\s*(?:항|보상|소거|제거)|예측", full))
    has_mismatch = bool(re.search(r"모델\s*불일치|mismatch|모델\s*오차|민감|파라미터\s*변동", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=wrong_pat,
        satisfied=has_smith and has_mechanism and has_mismatch,
        partial=has_smith or (has_mechanism and has_mismatch),
        span_pat=re.compile(r"스미스\s*예측기|smith\s*predictor|모델\s*불일치|mismatch|특성\s*방정식"),
    )


def evaluate_dt_06_advanced_control_strategies_ff_cascade_mpc(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """DT-06: Feedforward, Cascade, MPC/IMC, and conservative PID gain detuning; flags DT-E003."""
    full = _norm(answer_text)
    wrong_pat = re.compile(
        r"(?:불감\s*시간|dead\s*time).{0,24}(?:pid|비례|미분).{0,14}이득.{0,14}(?:최대|무조건).{0,14}"
        r"(?:높이|올리|증가).{0,22}(?:지연\s*없이|항상\s*안정|완벽)"
    )
    hits = sum(
        int(bool(re.search(pat, full)))
        for pat in (
            r"피드\s*포워드|feedforward|외란.{0,12}선제|사전\s*보상",
            r"캐스케이드|cascade|종속\s*루프|내부\s*루프",
            r"(?<![a-z])(?:mpc|imc)(?![a-z])|모델\s*예측\s*제어|내부\s*모델\s*제어",
            r"이득\s*(?:감소|하향|낮|축소)|detuning|보수적.{0,10}(?:pi|pid|튜닝)|적분\s*시간",
        )
    )
    return _judge_anchor(
        answer_text,
        wrong_pat=wrong_pat,
        satisfied=hits >= 2,
        partial=hits == 1,
        span_pat=re.compile(r"피드\s*포워드|feedforward|캐스케이드|cascade|mpc|모델\s*예측\s*제어|이득\s*(?:감소|하향|축소)|detuning"),
    )


def evaluate_dt_07_field_verification_and_robustness_boundaries(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """DT-07: Load/flow-dependent variable dead time, gain scheduling, saturation/rate limits, field step test."""
    full = _norm(answer_text)
    hits = sum(
        int(bool(re.search(pat, full)))
        for pat in (
            r"유량.{0,16}(?:변동|변화).{0,16}(?:지연|불감\s*시간|d/v)|부하\s*변동|가변\s*(?:지연|불감\s*시간)|게인\s*스케줄링|gain\s*scheduling",
            r"포화|saturation|변화율\s*제한|rate\s*limit|강인성|최악\s*(?:지연|조건)",
            r"계단\s*(?:응답|시험)|외란\s*(?:응답|시험)|현장\s*(?:시험|검증|운전\s*점검)",
        )
    )
    return _judge_anchor(
        answer_text,
        wrong_pat=None,
        satisfied=hits >= 2,
        partial=hits == 1,
        span_pat=re.compile(r"유량|게인\s*스케줄링|포화|변화율|강인성|계단|외란|현장\s*(?:시험|검증)"),
    )
