"""Bounded deterministic relation policies for DP Transmitter Calibration Topic Pack (DPC-01..06)."""

from __future__ import annotations

import re
import unicodedata

DP_CALIBRATION_TOPIC_ID = "dp_transmitter_calibration_circuit_procedure"

_QUOTED_OR_NEGATED = re.compile(
    r'["“”「」『』\'`]|(?:라고|라는)\s*(?:주장|가정|인용|오해|표현|단정|오류|생각|말)|'
    r"틀린\s*(?:주장|예|표현|논리|생각)|잘못된\s*(?:주장|예|표현|논리|생각)|오개념|오해|혼동|"
    r"(?:금지|해서는\s*안|아니다|아니며|아니라|아니고|아니므로|않는다|않고|않으며|않아야|"
    r"볼\s*수\s*없|하면\s*안|연결하면\s*안)"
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


def evaluate_dpc_01_calibration_purpose_and_lrv_urv_output_mapping(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """DPC-01: Reference DP input vs LRV/URV and 4-20 mA output within permissible tolerance."""
    full = _norm(answer_text)
    has_ref = bool(re.search(r"기준\s*압력|기준\s*차압|표준\s*압력", full))
    has_out = bool(re.search(r"4\s*[~–-]\s*20\s*ma|4\s*[~–-]\s*20", full))
    has_bounds_tol = bool(
        re.search(r"(?<![a-z])lrv(?![a-z])|(?<![a-z])urv(?![a-z])|허용\s*오차|선형\s*대응|측정\s*범위", full)
    )
    return _judge_anchor(
        answer_text,
        wrong_pat=None,
        satisfied=has_ref and has_out and has_bounds_tol,
        partial=has_ref and has_out,
        span_pat=re.compile(r"기준\s*(?:압력|차압)|lrv|urv|4\s*[~–-]\s*20\s*ma|허용\s*오차"),
    )


def evaluate_dpc_02_calibration_loop_circuit_and_reference_equipment(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """DPC-02: DC 24V supply, 250 ohm HART load, precision mA meter in series, H/L port pressure; flags DPC-E002."""
    full = _norm(answer_text)
    wrong_pat = re.compile(
        r"전류계.{0,18}병렬.{0,12}(?:연결|결선)|"
        r"(?<![a-z])hart(?![a-z]).{0,22}(?:루프\s*)?(?:부하\s*)?저항.{0,14}(?:전혀\s*)?(?:불필요|필요\s*없)"
    )
    has_power = bool(re.search(r"24\s*v(?:dc)?|루프\s*전원|직류\s*전원", full))
    has_250 = bool(re.search(r"250\s*(?:ω|ohm|옴)", full))
    has_meter_series = bool(re.search(r"(?:전류계|멀티미터|정밀\s*전류).{0,18}직렬|직렬.{0,18}(?:전류계|멀티미터|연결|결선)", full))
    has_ports = bool(re.search(r"(?:h\s*포트|고압측|핸드\s*펌프|압력\s*교정기).{0,24}(?:l\s*포트|저압측|대기\s*개방|기준압|인가)", full))
    hits = sum(int(x) for x in (has_power, has_250, has_meter_series, has_ports))
    return _judge_anchor(
        answer_text,
        wrong_pat=wrong_pat,
        satisfied=hits >= 3 and has_250 and has_power,
        partial=hits >= 1,
        span_pat=re.compile(r"24\s*v|250\s*(?:ω|ohm|옴)|전류계|직렬|압력\s*교정기|핸드\s*펌프|h\s*포트|고압측"),
    )


def evaluate_dpc_03_pre_calibration_isolation_manifold_and_venting(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """DPC-03: Interlock bypass, 3/5-valve manifold isolation, vent/drain, impulse check; flags DPC-E004."""
    full = _norm(answer_text)
    wrong_pat = re.compile(
        r"(?:인터록\s*바이패스|매니폴드\s*격리|잔압\s*배출).{0,14}없이.{0,18}(?:포트|배관).{0,14}분리해도\s*(?:안전|무방)"
    )
    has_safety = bool(re.search(r"인터록.{0,10}바이패스|bypass|루프\s*바이패스|안전\s*조치|작업\s*허가", full))
    has_manifold = bool(re.search(r"매니폴드|manifold|(?<![a-z])equalizing(?![a-z])|균압\s*밸브|차단\s*밸브|block\s*밸브", full))
    has_vent = bool(re.search(r"vent|drain|잔압|배기|배수|응축수|기포|도압관.{0,14}(?:누설|막힘)", full))
    hits = sum(int(x) for x in (has_safety, has_manifold, has_vent))
    return _judge_anchor(
        answer_text,
        wrong_pat=wrong_pat,
        satisfied=hits == 3 or (has_manifold and (has_safety or has_vent) and hits >= 2),
        partial=hits >= 1,
        span_pat=re.compile(r"바이패스|매니폴드|equalizing|균압|vent|drain|잔압|도압관"),
    )


def evaluate_dpc_04_five_point_upscale_downscale_linearity_hysteresis(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """DPC-04: 5-point (0/25/50/75/100%) upscale/downscale testing; flags DPC-E003."""
    full = _norm(answer_text)
    wrong_pat = re.compile(
        r"상승\s*(?:\(\s*upscale\s*\))?\s*(?:방향\s*)?1회만.{0,22}히스테리시스.{0,16}(?:완전히\s*)?검증"
    )
    has_5pt = bool(re.search(r"5\s*점|5\s*point|0\s*%?.{0,8}25\s*%?.{0,8}50\s*%?.{0,8}75\s*%?.{0,8}100", full))
    has_up_down = bool(re.search(r"상승|upscale", full) and re.search(r"하강|downscale", full))
    has_metrics = bool(re.search(r"직선성|선형성|linearity|히스테리시스|hysteresis|반복성|영점\s*복귀", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=wrong_pat,
        satisfied=has_5pt and has_up_down and has_metrics,
        partial=has_5pt or has_up_down or has_metrics,
        span_pat=re.compile(r"5점|5\s*point|상승|하강|upscale|downscale|직선성|히스테리시스|반복성"),
    )


def evaluate_dpc_05_zero_span_trim_and_smart_transmitter_distinction(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """DPC-05: Zero (LRV offset) & Span (URV slope) iterative trim + Smart Sensor/Reranging/DA Trim; flags DPC-E001."""
    full = _norm(answer_text)
    wrong_pat = re.compile(
        r"zero.{0,16}(?:urv|상한\s*기울기).{0,20}span.{0,16}(?:lrv|하한\s*오프셋)|"
        r"zero\s*조정.{0,10}상한\s*기울기|span\s*조정.{0,10}하한\s*평행"
    )
    has_zero_span = bool(re.search(r"(?<![a-z])zero(?![a-z])|영점", full) and re.search(r"(?<![a-z])span(?![a-z])|스팬", full))
    has_lrv_urv_iter = bool(
        re.search(r"(?:lrv|하한|오프셋|평행\s*이동).{0,24}(?:urv|상한|기울기)|상호\s*간섭|반복\s*(?:조정|보정|확인)", full)
    )
    has_smart = bool(
        re.search(r"sensor\s*trim|센서\s*트림", full)
        and re.search(r"d\s*/\s*a\s*trim|출력\s*트림|rerang|레인지\s*(?:변경|재설정)", full)
    )
    return _judge_anchor(
        answer_text,
        wrong_pat=wrong_pat,
        satisfied=has_zero_span and (has_lrv_urv_iter or has_smart),
        partial=has_zero_span or has_smart,
        span_pat=re.compile(r"zero|span|영점|스팬|lrv|urv|sensor\s*trim|d/a\s*trim|rerang"),
    )


def evaluate_dpc_06_as_found_as_left_records_traceability_and_restoration(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """DPC-06: As-Found/As-Left logs, OOT, TUR traceability, manifold restoration & DCS check; flags DPC-E003."""
    full = _norm(answer_text)
    wrong_pat = re.compile(
        r"as[\s-]*found.{0,18}(?:기록.{0,8}필요\s*(?:가\s*)?없|생략)|"
        r"제어실.{0,12}지시\s*확인\s*없이\s*종료"
    )
    has_as = bool(re.search(r"as[\s-]*found", full) and re.search(r"as[\s-]*left", full))
    has_trace_oot = bool(re.search(r"소급성|traceab|(?<![a-z])tur(?![a-z])|불확도|(?<![a-z])oot(?![a-z])|허용\s*오차\s*이탈|영향\s*평가", full))
    has_restore = bool(re.search(r"복귀|복구", full) and re.search(r"제어실|(?<![a-z])(?:dcs|plc)(?![a-z])|지시값\s*일치|equalizing", full))
    hits = sum(int(x) for x in (has_as, has_trace_oot, has_restore))
    return _judge_anchor(
        answer_text,
        wrong_pat=wrong_pat,
        satisfied=hits >= 2 and has_as,
        partial=hits >= 1,
        span_pat=re.compile(r"as[\s-]*found|as[\s-]*left|소급성|tur|oot|복귀|제어실|dcs"),
    )
