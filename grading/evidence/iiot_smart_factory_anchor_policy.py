"""Bounded question scope and Korean evidence policy for IIoT Smart Factory overview."""

from __future__ import annotations

import re
import unicodedata

IIOT_SMART_FACTORY_TOPIC_ID = (
    "industrial_iot_smart_factory_edge_cloud_interoperability_digital_thread"
)

SMART_FACTORY_OVERVIEW_ANCHORS: frozenset[str] = frozenset({
    "iiot_smart_factory_scope",
    "iiot_layered_architecture_device_edge_platform_cloud",
    "iiot_ot_control_boundary",
    "iiot_data_contract_timestamp_quality_context",
    "iiot_security_zero_trust_least_privilege",
    "iiot_incremental_brownfield_migration",
    "iiot_value_use_case_kpi_architecture",
})

_STATUS_RANK = {"MISSING": 0, "PARTIAL": 1, "SATISFIED": 2}


def _norm(value: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", value).casefold()).strip()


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


def select_smart_factory_overview_scope(
    topic_id: str,
    question_text: str,
) -> set[str] | None:
    """Bind Korean smart-factory overview/instrumentation questions to core eligible anchors."""
    if topic_id != IIOT_SMART_FACTORY_TOPIC_ID:
        return None
    q_norm = _norm(question_text)
    if (
        re.search(r"스마트\s*팩토리|스마트\s*공장", q_norm)
        and re.search(r"구성\s*요소|개념", q_norm)
        and re.search(r"문제점|개선|적용|계측\s*제어|산업\s*계측", q_norm)
    ):
        return set(SMART_FACTORY_OVERVIEW_ANCHORS)
    return None


def _evaluate_candidate(
    anchor_id: str,
    answer_text: str,
) -> tuple[str, list[dict[str, int]]] | None:
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)
    if not full or len(full) < 40:
        return None

    if anchor_id == "iiot_smart_factory_scope":
        field_pat = re.compile(r"센서|계측기|제어기|설비\s*데이터|plc|dcs")
        connect_pat = re.compile(r"iiot|iot|네트워크|플랫폼|클라우드|디지털\s*트윈|인공지능|\bai\b")
        goal_pat = re.compile(r"실시간.{0,12}(?:파악|모니터링|가시화|연결)|품질|예지\s*보전|에너지|최적화|생산성")
        if field_pat.search(full) and connect_pat.search(full) and goal_pat.search(full):
            return "SATISFIED", _ordered_spans(lines, field_pat, connect_pat, goal_pat)
        return None

    if anchor_id == "iiot_layered_architecture_device_edge_platform_cloud":
        layer_field = re.compile(r"필드|하위|센서|계측기|구동기|plc|dcs|디바이스")
        layer_edge = re.compile(r"엣지|edge|게이트웨이|gateway|수집\s*계층|네트워크")
        layer_plat = re.compile(r"플랫폼|platform|클라우드|cloud|mes|erp|scada|애플리케이션")
        count = sum(1 for p in (layer_field, layer_edge, layer_plat) if p.search(full))
        if count == 3 and re.search(r"계층|구성\s*요소|아키텍처|architecture|연계|수집|처리", full):
            return "SATISFIED", _ordered_spans(lines, layer_field, layer_edge, layer_plat)
        return None

    if anchor_id == "iiot_ot_control_boundary":
        realtime_pat = re.compile(r"실시간\s*제어|결정성|결정론|인터락|interlock|안전\s*시스템|\bsis\b|\besd\b|plc|dcs")
        upper_pat = re.compile(r"클라우드|cloud|\bit\b|상위\s*시스템|플랫폼|분석|네트워크\s*지연|단절")
        preserve_pat = re.compile(
            r"분리|보존|독립|영향.{0,12}(?:받지|주지|없)|안전\s*제어|제어\s*영역|로컬|local|폐루프"
        )
        if realtime_pat.search(full) and upper_pat.search(full) and preserve_pat.search(full):
            return "SATISFIED", _ordered_spans(lines, realtime_pat, upper_pat, preserve_pat)
        return None

    if anchor_id == "iiot_data_contract_timestamp_quality_context":
        data_pat = re.compile(r"데이터\s*품질|측정\s*데이터|정확도|신뢰성|노이즈|검교정|교정")
        context_pat = re.compile(r"표준화|메타\s*데이터|타임\s*스탬프|timestamp|시간\s*동기화|동기화|단위|태그|컨텍스트|품질\s*코드")
        if data_pat.search(full) and context_pat.search(full):
            return "SATISFIED", _ordered_spans(lines, data_pat, context_pat)
        return None

    if anchor_id == "iiot_security_zero_trust_least_privilege":
        sec_pat = re.compile(r"보안|사이버|security|해킹|침해|랜섬|취약")
        ctrl_pat = re.compile(
            r"망\s*분리|dmz|방화벽|firewall|접근\s*통제|인증|권한|암호화|iec\s*62443|제로\s*트러스트|네트워크\s*분리"
        )
        if sec_pat.search(full) and ctrl_pat.search(full):
            return "SATISFIED", _ordered_spans(lines, sec_pat, ctrl_pat)
        return None

    if anchor_id == "iiot_incremental_brownfield_migration":
        legacy_pat = re.compile(r"기존\s*설비|노후|레거시|legacy|이종\s*(?:시스템|프로토콜|설비)|브라운필드|brownfield|다수\s*벤더")
        adapt_pat = re.compile(
            r"opc[\s-]*ua|게이트웨이|gateway|컨버터|어댑터|단계적|점진적|파일럿|pilot|poc|우선\s*적용"
        )
        if legacy_pat.search(full) and adapt_pat.search(full):
            return "SATISFIED", _ordered_spans(lines, legacy_pat, adapt_pat)
        return None

    if anchor_id == "iiot_value_use_case_kpi_architecture":
        value_pat = re.compile(r"kpi|roi|투자\s*(?:대비|회수)|가동률|다운타임|정지\s*감소|불량률|추적성|에너지\s*절감|예지\s*정비|예지\s*보전")
        align_pat = re.compile(r"목표|성과|우선\s*순위|가치|개선\s*방안|효과|검증|기대\s*효과|핵심\s*공정")
        if value_pat.search(full) and align_pat.search(full):
            return "SATISFIED", _ordered_spans(lines, value_pat, align_pat)
        return None

    return None


def evaluate_iiot_smart_factory_evidence(
    anchor_id: str,
    answer_text: str,
    base_status: str,
) -> tuple[str, list[dict[str, int]]] | None:
    """Only upgrade base_status on substantive Korean IIoT/smart-factory evidence."""
    if base_status in {"SATISFIED", "WRONG"}:
        return None
    candidate = _evaluate_candidate(anchor_id, answer_text)
    if candidate is None:
        return None
    new_status, spans = candidate
    if _STATUS_RANK.get(new_status, 0) <= _STATUS_RANK.get(base_status, 0):
        return None
    return new_status, spans
