"""Bounded Korean and Unicode-table evidence policy for HAZOP-LOPA / overpressure SIS."""

from __future__ import annotations

import re
import unicodedata

HAZOP_LOPA_TOPIC_ID = "hazop_lopa_ipl_risk_reduction_sil_target_allocation"

_STATUS_RANK = {"MISSING": 0, "PARTIAL": 1, "SATISFIED": 2}
_SUPERSCRIPT_TRANS = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")

_SIL_EXP_RE = re.compile(r"10\^\s*-\s*[1-9]\b")
_SIS_OR_SIF_RE = re.compile(r"(?<![a-z])(?:sis|sif)(?![a-z])")
_SIL_RE = re.compile(r"(?<![a-z])sil(?![a-z])")


def _norm(value: str) -> str:
    converted = re.sub(
        r"10([⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+)",
        lambda m: "10^" + m.group(1).translate(_SUPERSCRIPT_TRANS),
        value,
    )
    converted = re.sub(r"10\^\{\s*(-\s*[1-9])\s*\}", r"10^\1", converted)
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", converted).casefold()).strip()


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


def _ordered_spans(
    lines: list[tuple[int, int, str]],
    *patterns: re.Pattern[str],
    limit: int = 4,
) -> list[dict[str, int]]:
    spans: list[dict[str, int]] = []
    seen: set[tuple[int, int]] = set()
    for pat in patterns:
        for start, end, norm in lines:
            if pat.search(norm) and (start, end) not in seen:
                seen.add((start, end))
                spans.append({"start": start, "end": end})
                if len(spans) >= limit:
                    return spans
    return spans


def _evaluate_candidate(
    anchor_id: str,
    answer_text: str,
) -> tuple[str, list[dict[str, int]]] | None:
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)
    if not full:
        return None

    if anchor_id == "hazop_lopa_sil_band_mapping":
        exponents = {re.sub(r"\s+", "", m.group(0)) for m in _SIL_EXP_RE.finditer(full)}
        if _SIL_RE.search(full) and len(exponents) >= 2:
            return "SATISFIED", _ordered_spans(lines, _SIL_EXP_RE, _SIL_RE)
        return None

    if anchor_id == "hazop_lopa_sif_allocation_boundary":
        sensor_pat = re.compile(r"센서|sensor|입력")
        logic_pat = re.compile(r"로직\s*솔버|logic\s*solver|논리|제어기")
        final_pat = re.compile(r"최종\s*(?:제어\s*)?요소|final\s*element|출력|밸브|액추에이터")
        integrity_pat = re.compile(r"safe\s*state|안전\s*상태|voting|1oo2|2oo3|hft|독립|분리")
        if (
            _SIS_OR_SIF_RE.search(full)
            and sensor_pat.search(full)
            and logic_pat.search(full)
            and final_pat.search(full)
            and integrity_pat.search(full)
        ):
            return "SATISFIED", _ordered_spans(lines, sensor_pat, logic_pat, final_pat, integrity_pat)
        return None

    if anchor_id == "hazop_lopa_srs_handoff":
        srs_pat = re.compile(r"(?<![a-z])srs(?![a-z])|안전\s*요구\s*명세")
        lifecycle_cues = (
            re.compile(r"proof\s*test|점검\s*주기|검사\s*주기|(?<![a-z])pst(?![a-z])"),
            re.compile(r"bypass|바이패스"),
            re.compile(r"safe\s*state|안전\s*상태"),
            re.compile(r"문서화|검증|validation|(?<![a-z])fat(?![a-z])|(?<![a-z])sat(?![a-z])"),
        )
        matched_cues = [pat for pat in lifecycle_cues if pat.search(full)]
        if (_SIS_OR_SIF_RE.search(full) or _SIL_RE.search(full)) and (
            srs_pat.search(full) or len(matched_cues) >= 2
        ):
            return "SATISFIED", _ordered_spans(lines, srs_pat, *matched_cues)
        return None

    if anchor_id == "hazop_lopa_pfdavg_rrf_relation":
        pfd_pat = re.compile(r"pfd(?:_?avg)?")
        rrf_pat = re.compile(r"rrf|역수|반비례|1\s*/\s*rrf")
        frmax_pat = re.compile(r"fr\.?\s*max.{0,16}pfd|pfd.{0,16}fd")
        high_freq = re.compile(r"고빈도.{0,28}pfh")
        low_freq = re.compile(r"저빈도.{0,28}pfd")
        if (
            (pfd_pat.search(full) and rrf_pat.search(full) and re.search(r"1\s*/\s*rrf|역수|반비례|목표", full))
            or frmax_pat.search(full)
            or (high_freq.search(full) and low_freq.search(full))
        ):
            return "SATISFIED", _ordered_spans(lines, frmax_pat, high_freq, low_freq, pfd_pat)
        return None

    if anchor_id == "hazop_lopa_required_rrf":
        rrf_pat = re.compile(r"rrf.{0,25}(?:잔여|허용|위험|감소)")
        rmax_pat = re.compile(r"r_?\{?max\}?.{0,24}fr\.?\s*max")
        alarp_pat = re.compile(r"(?<![a-z])alarp(?![a-z])")
        risk_target_pat = re.compile(r"위험.{0,18}(?:허용|합의|감소|수준)")
        if (
            rrf_pat.search(full)
            or rmax_pat.search(full)
            or (alarp_pat.search(full) and risk_target_pat.search(full) and _SIL_RE.search(full))
        ):
            return "SATISFIED", _ordered_spans(lines, rrf_pat, rmax_pat, alarp_pat)
        return None

    if anchor_id == "hazop_lopa_lopa_scenario_boundary":
        method_pat = re.compile(r"hazop|hazid|lopa")
        scope_pat = re.compile(r"과압|시나리오|risk\s*matrix|위험성\s*평가")
        detail_pat = re.compile(r"원인|피해\s*수준|심각도|결과|개시\s*사건")
        if method_pat.search(full) and scope_pat.search(full) and detail_pat.search(full):
            return "SATISFIED", _ordered_spans(lines, method_pat, scope_pat, detail_pat)
        return None

    if anchor_id == "hazop_lopa_ipl_definition":
        layer_pat = re.compile(r"(?<![a-z])ipl(?![a-z])|독립\s*보호\s*계층|기존\s*보호|(?<![a-z])bpcs(?![a-z])")
        indep_pat = re.compile(r"독립.{0,12}(?:보호|계층|설치|분리|시스템)")
        role_pat = re.compile(r"예방|완화|위험.{0,10}(?:감소|저감)|안전\s*상태|psv|경보")
        if layer_pat.search(full) and indep_pat.search(full) and role_pat.search(full):
            return "SATISFIED", _ordered_spans(lines, indep_pat, layer_pat, role_pat)
        return None

    if anchor_id == "hazop_lopa_residual_frequency_after_existing_ipls":
        res_pat = re.compile(r"잔여\s*(?:위험|빈도)|residual\s*frequency")
        existing_pat = re.compile(r"기존.{0,18}(?:보호|ipl|시스템).{0,25}(?:부족|불충분|추가|독립)")
        tol_pat = re.compile(r"허용|목표|alarp|위험\s*감소")
        if res_pat.search(full) or (existing_pat.search(full) and tol_pat.search(full)):
            return "SATISFIED", _ordered_spans(lines, res_pat, existing_pat)
        return None

    return None


def evaluate_hazop_lopa_sis_evidence(
    anchor_id: str,
    answer_text: str,
    base_status: str,
) -> tuple[str, list[dict[str, int]]] | None:
    """Only upgrade base_status on strong Korean/Unicode-table HAZOP-LOPA evidence."""
    if base_status in {"SATISFIED", "WRONG"}:
        return None
    candidate = _evaluate_candidate(anchor_id, answer_text)
    if candidate is None:
        return None
    new_status, spans = candidate
    if _STATUS_RANK.get(new_status, 0) <= _STATUS_RANK.get(base_status, 0):
        return None
    return new_status, spans
