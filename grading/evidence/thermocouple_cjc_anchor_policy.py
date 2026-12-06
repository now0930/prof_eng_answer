"""Bounded deterministic relation policies for Thermocouple CJC anchors (TC-01..TC-09).

Separates:
- SATISFIED: accurate explanation with required causal/engineering relation
- PARTIAL: valid concept/method mentioned or partially explained without full depth
- WRONG: explicit technical misconception (e.g., Seebeck generating current instead of EMF/voltage)
- MISSING: requirement absent from answer
- UNRESOLVED: OCR-unreadable formula or text span (handled via OCR uncertainty detector)
"""

from __future__ import annotations

import re
import unicodedata
from typing import Any

THERMOCOUPLE_CJC_TOPIC_ID = (
    "thermocouple_temperature_sensor_seebeck_reference_junction_compensation"
)

TC_CJC_REQUIREMENT_IDS: tuple[str, ...] = (
    "thermocouple_seebeck_effect_dissimilar_conductors",
    "thermocouple_hot_cold_junction_roles",
    "thermocouple_measures_temperature_difference",
    "thermocouple_cjc_necessity",
    "thermocouple_ice_point_compensation",
    "thermocouple_electronic_cjc_method",
    "thermocouple_reference_junction_compensation",
    "thermocouple_temperature_measurement_chain",
    "thermocouple_extension_compensating_wire_polarity",
)

TC_CJC_REQUIREMENT_META: dict[str, dict[str, str]] = {
    "thermocouple_seebeck_effect_dissimilar_conductors": {
        "code": "TC-01",
        "label": "Seebeck Effect",
        "missing_concept": "이종 금속 접점의 온도차에 의해 열기전력(EMF, 전압)이 발생하는 Seebeck 원리",
        "accurate_fact": "서로 다른 두 금속(이종 도체)으로 폐회로를 구성하고 두 접점에 온도차가 존재하면 열기전력(EMF, 전압)이 발생한다(전류가 직접 발생하는 것이 아니다).",
        "suggested_expression": "열전대는 이종 금속 접점 간 온도차에 의해 열기전력(EMF, 전압)이 발생하는 Seebeck Effect를 이용한다.",
        "field_application": "열전대 종류(K, J, T, S 등)별 Seebeck 계수가 다르므로 재료 조합과 출력 mV 특성을 확인한다.",
    },
    "thermocouple_hot_cold_junction_roles": {
        "code": "TC-02",
        "label": "Hot/Cold Junction 역할 구분",
        "missing_concept": "측정접점(Hot Junction)과 기준접점(Cold Junction)의 역할 구분",
        "accurate_fact": "측정접점(Hot Junction)은 공정 온도를 감지하고, 기준접점(Cold Junction)은 계측기 단자대 등에서 기준 온도를 형성한다.",
        "suggested_expression": "공정 온도를 감지하는 측정접점(Hot Junction)과 계측기 측 기준 온도를 제공하는 기준접점(Cold Junction)으로 구성된다.",
        "field_application": "기준접점은 실제 현장에서 트랜스미터 또는 PLC 입력 모듈의 단자대에 형성된다.",
    },
    "thermocouple_measures_temperature_difference": {
        "code": "TC-03",
        "label": "온도차 측정 원리",
        "missing_concept": "열전대가 절대온도 측정기가 아닌 두 접점 온도차 측정기(Differential Sensor)라는 원리",
        "accurate_fact": "열전대는 측정접점의 절대온도를 직접 출력하는 센서가 아니라 Hot Junction과 Cold Junction 간 온도차에 대응하는 열기전력을 출력한다.",
        "suggested_expression": "Thermocouple은 절대온도 측정기가 아니라 Hot Junction과 Cold Junction의 온도차에 반응하는 차동 온도센서(Differential Sensor)이다.",
        "field_application": "측정접점 절대온도를 얻으려면 기준접점 온도 정보와 열전대 종류별 표준 환산표/다항식이 필요하다.",
    },
    "thermocouple_cjc_necessity": {
        "code": "TC-04",
        "label": "CJC 필요성",
        "missing_concept": "기준접점 온도 변화에 따른 출력전압 변화 및 측정오차 발생 인과",
        "accurate_fact": "측정접점 온도가 일정하더라도 주위 온도 변화로 기준접점 온도가 변하면 열전대 출력전압이 변해 측정오차가 발생하므로 냉접점 보상이 필수적이다.",
        "suggested_expression": "Hot Junction 온도가 일정해도 Cold Junction 온도가 변하면 출력 열기전력이 변하여 측정오차가 발생하므로 냉접점 보상(CJC)이 필요하다.",
        "field_application": "현장 제어반·단자대 주위 온도는 계절·운전 조건에 따라 변하므로 실시간 CJC가 필수적이다.",
    },
    "thermocouple_ice_point_compensation": {
        "code": "TC-05",
        "label": "Ice Point 보상",
        "missing_concept": "얼음조(Ice Bath)를 이용한 0℃ 기준접점 유지 방식과 현장 한계",
        "accurate_fact": "Ice Point Compensation은 얼음조(Ice Bath)로 기준접점을 0℃로 유지하는 방식으로 교정·기준시험에는 정확하지만 산업 현장 적용과 유지관리가 곤란하다.",
        "suggested_expression": "Ice Point Compensation은 얼음조(Ice Bath)로 기준접점을 0℃로 유지하는 방식이며 기준 교정에 적합하나 산업 현장 적용은 곤란하다.",
        "field_application": "실험실 기준시험 및 교정 표준에 적용하고, 일반 공정 현장에서는 Electronic CJC를 적용한다.",
    },
    "thermocouple_electronic_cjc_method": {
        "code": "TC-06",
        "label": "Electronic CJC",
        "missing_concept": "Thermistor, RTD, 반도체 온도센서를 이용한 기준접점 온도 측정 및 전자적 자동 보상",
        "accurate_fact": "Electronic CJC는 Thermistor, RTD 또는 반도체 온도센서로 기준접점(단자대) 온도를 측정하고 이를 이용해 기준접점 영향을 자동 보상한다.",
        "suggested_expression": "Electronic CJC는 Thermistor, RTD, Semiconductor Temperature Sensor 등으로 기준접점 온도를 측정하여 자동으로 냉접점 보상을 수행한다.",
        "field_application": "산업 현장의 온도 트랜스미터 및 PLC/DCS 아날로그 입력 모듈에서 표준적으로 사용된다.",
    },
    "thermocouple_reference_junction_compensation": {
        "code": "TC-07",
        "label": "보상 전압(EMF 보상 계산)",
        "missing_concept": "기준접점 온도에 해당하는 보상 열기전력 계산 및 측정 열기전력 합성 수식",
        "accurate_fact": "측정된 기준접점 온도 Tc에 해당하는 보상 열기전력 E(Tc,0)을 산출하여 실제 측정 열기전력 E(Th,Tc)에 합산(E(Th,0)=E(Th,Tc)+E(Tc,0))한 뒤 온도로 환산한다.",
        "suggested_expression": "E(Th,0) = E(Th,Tc) + E(Tc,0) 관계식에 따라 기준접점 온도 Tc의 보상 열기전력 E(Tc,0)을 계산해 측정 열기전력 E(Th,Tc)과 합산하여 측정접점 온도를 산출한다.",
        "field_application": "트랜스미터 또는 PLC 입력 모듈 내부에서 열전대 종류별 표준표/다항식으로 E(Tc,0)을 환산·합산한다.",
    },
    "thermocouple_temperature_measurement_chain": {
        "code": "TC-08",
        "label": "현장 적용 구성",
        "missing_concept": "단자대 기준접점 온도 측정 및 트랜스미터/PLC 입력 모듈 기반 현장 측정 체인",
        "accurate_fact": "열전대 신호가 단자대를 거쳐 트랜스미터 또는 PLC/DCS 입력 모듈로 전달되고, 단자대에서 측정한 기준접점 온도로 보상 전압을 계산해 공정 온도를 산출한다.",
        "suggested_expression": "열전대 신호는 보상도선을 통해 단자대 및 트랜스미터(또는 PLC 입력 모듈)로 전달되며, 단자대에 내장된 CJC 센서가 기준접점 온도를 측정해 보상 전압을 반영한다.",
        "field_application": "단자대-트랜스미터/PLC 입력 모듈 구성과 4-20 mA 또는 디지털 신호 전송 체계를 함께 명시한다.",
    },
    "thermocouple_extension_compensating_wire_polarity": {
        "code": "TC-09",
        "label": "설치 및 유지관리 유의사항",
        "missing_concept": "연장도선/보상도선, 배선 극성, 단자대 등온성·온도구배 최소화, CJC 센서 정확도 관리",
        "accurate_fact": "열전대 종류에 맞는 연장도선/보상도선 사용, 배선 극성 준수, 단자대 등온성 유지(온도구배 최소화), CJC 센서 정확도 및 접속부 점검이 필요하다.",
        "suggested_expression": "열전대 종류에 맞는 연장도선·보상도선과 극성을 준수하고, 단자대 온도 균일성(등온 조건)과 CJC 센서 정확도를 주기적으로 점검한다.",
        "field_application": "접속부 온도구배, 극성 반전, 일반 동선 오배선, CJC 센서 오차에 대한 현장 점검 및 교정 절차를 수립한다.",
    },
}

_QUOTED_MISCONCEPTION = re.compile(
    r'["“”「」『』]|(?:라고|라는)\s*(?:주장|가정|인용|오해)|'
    r"틀린\s*(?:주장|예|표현)|잘못된\s*(?:주장|예|표현)|오개념|"
    r"(?:가|이)?\s*아니(?:라|며|다)"
)

_OCR_UNREADABLE_PAT = re.compile(
    r"(?:수식|식|문장|내용|항목|부분)?\s*(?:판독\s*불가|인식\s*불가|식별\s*불가|해독\s*불가)|"
    r"\[?\s*ocr\s*(?:오류|불확실|훼손|누락|판독\s*불가|인식\s*불가)\s*\]?|"
    r"\uFFFD{2,}|\?{3,}|□{2,}|■{2,}|"
    r"=\s*[^\n]{0,20}[\u3040-\u30ff]|"
    r"=\s*\(\s*\)\s*(?:\+\s*=|$)"
)

_OCR_FORMULA_CONTEXT_PAT = re.compile(
    r"수식|관계식|공식|보상\s*(?:전압|식|열기전력)|emf|e\s*\(|v\s*seebe?a?ck|열기전력|계산|합산|합성"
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
    spans: list[dict[str, int]] = []
    for start, end, _, norm in lines:
        if pattern.search(norm):
            spans.append({"start": start, "end": end})
            if len(spans) >= limit:
                break
    return spans


def select_thermocouple_cjc_scope(
    topic_id: str,
    question_text: str,
) -> set[str] | None:
    """Return granular TC-01..TC-09 scope for Thermocouple CJC principle/method questions."""
    if topic_id != THERMOCOUPLE_CJC_TOPIC_ID:
        return None
    norm = _norm(question_text)
    if not norm:
        return None
    has_tc = bool(re.search(r"thermo\s*couple|thormo\s*couple|열전대|\btc\b", norm))
    has_cjc = bool(
        re.search(r"냉\s*접점|기준\s*접점|cold\s*junction|reference\s*junction|\bcjc\b", norm)
    )
    has_comp = bool(re.search(r"보상|compensation|cjc", norm))
    has_comp_method = bool(re.search(r"보상\s*(?:방법|원리)|되는\s*보상", norm))
    # Do not hijack RTD-vs-TC comparison or pure wire/intermediate-law questions.
    is_comparison = bool(re.search(r"\brtd\b|비교", norm))
    is_law_only = bool(re.search(r"중간금속|중간온도", norm)) and not has_cjc
    is_wire_only = bool(re.search(r"연장\s*도선|보상\s*도선", norm)) and not has_cjc
    if (
        (has_tc and has_cjc and has_comp)
        or (has_tc and has_comp_method)
        or (has_cjc and has_comp and re.search(r"필요성|구현|방법|원리", norm))
    ) and not is_comparison and not is_law_only and not is_wire_only:
        return set(TC_CJC_REQUIREMENT_IDS)
    return None


def detect_ocr_unresolved_requirements(
    topic_id: str,
    answer_text: str,
    requirement_ids: list[str] | set[str],
) -> dict[str, list[dict[str, Any]]]:
    """Detect OCR-unreadable spans and map them to affected requirement IDs."""
    if topic_id != THERMOCOUPLE_CJC_TOPIC_ID:
        return {}
    req_set = set(requirement_ids)
    lines = _iter_line_spans(answer_text)
    flagged: dict[str, list[dict[str, Any]]] = {}
    for start, end, raw, norm in lines:
        if not _OCR_UNREADABLE_PAT.search(norm):
            continue
        # Ignore meta-disclaimers like "※ 위 원문은 OCR 결과를 기준으로..."
        if re.search(r"원본\s*이미지\s*확인\s*전까지|ocr\s*결과를\s*기준으로", norm):
            continue
        matched_reqs: list[str] = []
        if _OCR_FORMULA_CONTEXT_PAT.search(norm) and "thermocouple_reference_junction_compensation" in req_set:
            matched_reqs.append("thermocouple_reference_junction_compensation")
        if re.search(r"seebeck|제벡|이종", norm) and "thermocouple_seebeck_effect_dissimilar_conductors" in req_set:
            matched_reqs.append("thermocouple_seebeck_effect_dissimilar_conductors")
        if re.search(r"ice|얼음|0\s*°?c|0도", norm) and "thermocouple_ice_point_compensation" in req_set:
            matched_reqs.append("thermocouple_ice_point_compensation")
        if re.search(r"thermistor|rtd|반도체|electronic", norm) and "thermocouple_electronic_cjc_method" in req_set:
            matched_reqs.append("thermocouple_electronic_cjc_method")
        if not matched_reqs and "thermocouple_reference_junction_compensation" in req_set:
            matched_reqs.append("thermocouple_reference_junction_compensation")
        for req_id in matched_reqs:
            flagged.setdefault(req_id, []).append({
                "start": start,
                "end": end,
                "text": raw,
                "reason": "ocr_unreadable_span",
            })
    return flagged


def evaluate_tc_01_seebeck_effect(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """TC-01: Seebeck Effect — temperature difference produces EMF (voltage), not current."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    # Technical error: claiming Seebeck / temperature difference generates/converts to current (전류)
    # without clarifying EMF/voltage.
    wrong_pat = re.compile(
        r"(?:seebeck|seeback|제벡).{0,35}전류.{0,12}(?:발생|생성|유도|변환|흐른)|"
        r"온도\s*차(?:이)?(?:를|에\s*따라|로|에\s*의해).{0,20}전류(?:를|로|가)?\s*(?:발생|생성|유도|변환)"
    )
    wrong_spans = [
        {"start": s, "end": e}
        for s, e, raw, norm in lines
        if wrong_pat.search(norm)
        and not re.search(r"열기전력|기전력|\bemf\b|전압|voltage", norm)
        and not _QUOTED_MISCONCEPTION.search(raw)
    ]
    if wrong_spans:
        return "WRONG", wrong_spans

    has_seebeck = bool(re.search(r"seebeck|seeback|제벡|지벡", full))
    has_emf = bool(re.search(r"열기전력|기전력|\bemf\b|전압|voltage|전위차", full))
    has_dissimilar_or_tdiff = bool(
        re.search(r"이종\s*(?:금속|도체)|이기종|서로\s*다른\s*(?:두\s*)?(?:금속|도체)|접점|junction", full)
        or re.search(r"온도\s*차|temperature\s*diff|Δt|δt", full)
    )

    evidence_pat = re.compile(
        r"seebeck|seeback|제벡|열기전력|\bemf\b|voltage|이종\s*(?:금속|도체)|이기종|서로\s*다른.{0,8}(?:금속|도체)"
    )
    spans = _collect_spans(lines, evidence_pat)

    if has_seebeck and has_emf:
        return "SATISFIED", spans
    if has_emf and has_dissimilar_or_tdiff and re.search(r"이종\s*(?:금속|도체)|이기종|서로\s*다른.{0,8}(?:금속|도체)", full):
        return "SATISFIED", spans
    if has_seebeck or (has_emf and re.search(r"온도\s*차|접점|junction", full)):
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_tc_02_hot_cold_junction(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """TC-02: Hot Junction (측정접점) and Cold Junction (기준접점/냉접점) roles."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    has_hot = bool(re.search(r"hot\s*junction|측정\s*접점|온접점|감온\s*접점", full))
    has_cold = bool(re.search(r"cold\s*junction|reference\s*junction|기준\s*접점|냉\s*접점|cold\s*접점", full))
    has_generic_junction = bool(re.search(r"접점|junction|측정\s*지점", full))

    primary_pat = re.compile(
        r"hot\s*junction|cold\s*junction|reference\s*junction|측정\s*접점|기준\s*접점|냉\s*접점|cold\s*접점"
    )
    fallback_pat = re.compile(r"접점|junction|측정\s*지점")
    spans = _collect_spans(lines, primary_pat) or _collect_spans(lines, fallback_pat)

    if has_hot and has_cold:
        return "SATISFIED", spans
    if has_hot or has_cold or has_generic_junction:
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_tc_03_temperature_difference(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """TC-03: Thermocouple responds to temperature difference, not absolute temperature alone."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    wrong_pat = re.compile(
        r"(?:열전대|thermocouple).{0,30}절대\s*온도(?:에\s*비례|를\s*직접\s*(?:출력|측정)|만으로)"
    )
    wrong_spans = [
        {"start": s, "end": e}
        for s, e, raw, norm in lines
        if wrong_pat.search(norm) and not _QUOTED_MISCONCEPTION.search(raw)
    ]
    if wrong_spans:
        return "WRONG", wrong_spans

    has_diff_sensor = bool(
        re.search(
            r"온도\s*차\s*측정기|차동\s*(?:온도\s*)?센서|differential\s*sensor|"
            r"절대\s*온도\s*(?:측정기|센서)(?:가|이)?\s*아니|"
            r"측정\s*접점\s*온도만(?:의|으로).{0,14}(?:아니|결정되지\s*않)|"
            r"(?:두\s*접점|hot\s*junction.{0,20}cold\s*junction|측정\s*접점.{0,20}기준\s*접점).{0,24}온도\s*차.{0,20}(?:비례|대응|반응|함수|열기전력|출력)",
            full,
        )
    )
    has_tdiff_mention = bool(re.search(r"온도\s*차|temperature\s*diff|Δt|δt|e0?\(th", full))

    evidence_pat = re.compile(
        r"온도\s*차|differential\s*sensor|차동\s*(?:온도\s*)?센서|절대\s*온도|e0?\(th"
    )
    spans = _collect_spans(lines, evidence_pat)

    if has_diff_sensor:
        return "SATISFIED", spans
    if has_tdiff_mention:
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_tc_04_cjc_necessity(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """TC-04: CJC necessity — cold junction temperature variation shifts output voltage & causes error."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    wrong_pat = re.compile(
        r"(?:기준\s*접점|냉접점|cold\s*junction).{0,25}(?:영향.{0,10}없|무관|보상.{0,10}필요\s*없)"
    )
    wrong_spans = [
        {"start": s, "end": e}
        for s, e, raw, norm in lines
        if wrong_pat.search(norm) and not _QUOTED_MISCONCEPTION.search(raw)
    ]
    if wrong_spans:
        return "WRONG", wrong_spans

    has_cj_variation = bool(
        re.search(
            r"(?:기준\s*접점|냉\s*접점|cold\s*junction|reference\s*junction).{0,35}(?:온도.{0,15}(?:변하|변동|변화|달라)|변하|변동)",
            full,
        )
    )
    has_output_or_error = bool(
        re.search(r"출력\s*전압.{0,12}변|열기전력.{0,12}변|측정\s*오차|오차\s*발생|오차가\s*생|오차", full)
    )
    has_cjc_need = bool(
        re.search(
            r"(?:냉\s*접점\s*보상|냉점점\s*보상|기준\s*접점\s*보상|cold\s*junction\s*compensation|\bcjc\b).{0,20}(?:필요|필수|원리)|"
            r"냉\s*접점.{0,20}(?:상온|전압).{0,15}(?:인가|확인|보정|보상)|"
            r"보정\s*냉\s*[접점]{2}\s*보상",
            full,
        )
    )

    primary_pat = re.compile(
        r"(?:기준\s*접점|냉\s*접점|cold\s*junction|reference\s*junction).{0,35}(?:변하|변동|변화)|"
        r"측정\s*오차|오차\s*발생|"
        r"(?:냉\s*접점\s*보상|냉점점\s*보상|기준\s*접점\s*보상|cold\s*junction\s*compensation|\bcjc\b).{0,20}(?:필요|필수|원리)|"
        r"냉\s*접점.{0,20}(?:상온|전압).{0,15}(?:인가|확인|보정|보상)"
    )
    fallback_pat = re.compile(r"냉\s*접점\s*보상|냉점점\s*보상|기준\s*접점\s*보상|cold\s*junction\s*compensation|\bcjc\b")
    spans = _collect_spans(lines, primary_pat) or _collect_spans(lines, fallback_pat)

    if has_cj_variation and has_output_or_error:
        return "SATISFIED", spans
    if has_cjc_need or has_cj_variation:
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_tc_05_ice_point(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """TC-05: Ice Point Compensation (Ice Bath maintaining 0°C reference junction)."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    has_ice = bool(re.search(r"ice\s*point|ice\s*bath|\bice\b|얼음조|빙점|얼음", full))
    has_zero_c = bool(re.search(r"0\s*°?\s*c|0\s*℃|0도|영도|\bo\s*°\s*c", full))
    has_maintain = bool(re.search(r"유지|고정|일정|설정|잠열|기준\s*접점|보상", full))
    has_latent_stability = bool(re.search(r"잠열.{0,20}온도\s*변화.{0,10}적", full))

    evidence_pat = re.compile(r"ice\s*point|ice\s*bath|\bice\b|얼음조|빙점|얼음|잠열")
    spans = _collect_spans(lines, evidence_pat)

    if has_ice and ((has_zero_c and has_maintain) or has_latent_stability):
        return "SATISFIED", spans
    if has_ice or (has_zero_c and re.search(r"기준\s*접점|냉\s*접점|보상", full)):
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_tc_06_electronic_cjc(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """TC-06: Electronic CJC using reference junction temperature sensor (Thermistor/RTD/IC)."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    has_electronic = bool(re.search(r"electronic\s*cjc|전자적\s*(?:냉\s*접점\s*)?보상|자동\s*보상|하드웨어\s*보상|소프트웨어\s*보상", full))
    has_sensor = bool(
        re.search(
            r"thermistor|서미스터|\brtd\b|측온\s*저항체|semiconductor|반도체\s*(?:온도\s*)?센서|반포체|별도\s*(?:온도\s*)?센서|cjc\s*센서",
            full,
        )
    )
    has_cj_temp_measure = bool(
        re.search(
            r"(?:기준\s*접점|냉\s*접점|단자대|cold\s*junction|cold\s*접점|reference\s*junction).{0,25}온도.{0,12}측정|"
            r"온도를\s*(?:별도\s*)?센서로\s*측정",
            full,
        )
    )
    has_cjc_context = bool(re.search(r"냉\s*접점\s*보상|냉점점\s*보상|기준\s*접점\s*보상|\bcjc\b|보상|보정", full))

    primary_pat = re.compile(
        r"electronic\s*cjc|전자적.{0,10}보상|"
        r"(?:thermistor|서미스터|\brtd\b|반도체|반포체).{0,35}(?:냉\s*접점|기준\s*접점|보상|보정|\bcjc\b)|"
        r"(?:기준\s*접점|냉\s*접점|단자대).{0,20}온도.{0,10}측정|자동\s*보상"
    )
    fallback_pat = re.compile(r"thermistor|서미스터|semiconductor|반도체.{0,8}센서")
    spans = _collect_spans(lines, primary_pat) or _collect_spans(lines, fallback_pat)

    # Full SATISFIED: sensor + reference junction temperature measurement + CJC/electronic context
    if has_sensor and has_cj_temp_measure and (has_electronic or has_cjc_context):
        return "SATISFIED", spans
    # Partial: e.g., mentions Thermistor-based CJC without explaining reference junction temperature measurement
    if (has_sensor and has_cjc_context) or has_electronic or has_cj_temp_measure:
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_tc_07_compensation_emf(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """TC-07: Compensation EMF calculation and combination with measured EMF."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    wrong_pat = re.compile(
        r"(?:일정한|고정된)\s*전압을\s*(?:빼는|더하는)|"
        r"기준\s*접점\s*온도\s*측정만으로.{0,15}보상.{0,10}완료"
    )
    wrong_spans = [
        {"start": s, "end": e}
        for s, e, raw, norm in lines
        if wrong_pat.search(norm) and not _QUOTED_MISCONCEPTION.search(raw)
    ]
    if wrong_spans:
        return "WRONG", wrong_spans

    has_equation = bool(
        re.search(
            r"e\s*\(\s*t_?h\s*,\s*0\s*\)\s*=\s*e\s*\(\s*t_?h\s*,\s*t_?c\s*\)\s*\+\s*e\s*\(\s*t_?c\s*,\s*0\s*\)|"
            r"e\s*\(\s*t1\s*,\s*t3\s*\)\s*=\s*e\s*\(\s*t1\s*,\s*t2\s*\)\s*\+\s*e\s*\(\s*t2\s*,\s*t3\s*\)",
            full,
        )
    )
    has_comp_emf_calc = bool(
        re.search(
            r"(?:기준\s*접점|냉\s*접점|cold\s*접점|cold\s*junction|tc).{0,25}(?:열기전력|보상\s*전압|보상\s*열기전력|전압|\bemf\b).{0,18}(?:계산|산출|환산|구하|보정|보상|인가)",
            full,
        )
        or re.search(r"보상\s*(?:전압|열기전력).{0,18}(?:계산|산출|환산|더하|합산|합성|결합|보정)", full)
    )
    has_combine_or_convert = bool(
        re.search(
            r"(?:측정\s*(?:열기전력|전압|값)|e\s*\(\s*t_?h\s*,\s*t_?c\s*\)).{0,25}(?:합산|합성|결합|더하|반영|보정)|"
            r"(?:합산|합성|결합|보정).{0,25}(?:온도.{0,10}(?:환산|산출|변환)|표준\s*열기전력표|다항식)",
            full,
        )
    )
    has_cj_temp_and_comp_voltage = bool(
        re.search(r"(?:기준\s*접점|냉\s*접점).{0,15}온도.{0,12}측정", full)
        and re.search(r"보상\s*(?:전압|열기전력).{0,15}(?:계산|산출)", full)
    )

    evidence_pat = re.compile(
        r"e\s*\(\s*t_?h|보상\s*(?:전압|열기전력)|기준\s*접점\s*전압|cold\s*접점\s*온도의\s*전압|열기전력을\s*계산|합성|합산|결합"
    )
    spans = _collect_spans(lines, evidence_pat)

    if has_equation or (has_comp_emf_calc and has_combine_or_convert) or has_cj_temp_and_comp_voltage:
        return "SATISFIED", spans
    if has_comp_emf_calc or re.search(r"보상\s*(?:전압|열기전력)|기준\s*접점\s*전압|cold\s*접점.{0,15}전압", full):
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_tc_08_field_application(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """TC-08: Industrial field application (terminal block, transmitter, PLC/DCS input module)."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    has_terminal = bool(re.search(r"단자대|terminal\s*block|isothermal\s*block|등온\s*블록", full))
    has_device = bool(
        re.search(r"트랜스미터|transmitter|전송기|\bplc\b|\bdcs\b|입력\s*모듈|신호\s*처리기|\bdaq\b", full)
    )
    has_chain = bool(
        re.search(r"선형화|온도.{0,10}환산|4\s*[–-]\s*20\s*ma|지시값|보상\s*전압.{0,15}(?:계산|반영)", full)
    )

    evidence_pat = re.compile(
        r"단자대|terminal\s*block|트랜스미터|transmitter|전송기|\bplc\b|\bdcs\b|입력\s*모듈|신호\s*처리기|\bdaq\b"
    )
    spans = _collect_spans(lines, evidence_pat)

    if has_terminal and has_device:
        return "SATISFIED", spans
    if has_device and has_chain:
        return "SATISFIED", spans
    if has_terminal or has_device:
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_tc_09_installation_notes(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """TC-09: Installation & maintenance precautions (extension/compensating wire, polarity, isothermal block)."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    wrong_pat = re.compile(
        r"일반\s*동선.{0,20}(?:항상\s*동일|무방|문제\s*없)|"
        r"보상\s*도선.{0,20}저항이\s*낮은\s*전선|"
        r"극성.{0,15}(?:영향.{0,10}없|무관)"
    )
    wrong_spans = [
        {"start": s, "end": e}
        for s, e, raw, norm in lines
        if wrong_pat.search(norm) and not _QUOTED_MISCONCEPTION.search(raw)
    ]
    if wrong_spans:
        return "WRONG", wrong_spans

    cues = [
        bool(re.search(r"연장\s*도선|보상\s*도선|extension\s*wire|compensating\s*wire", full)),
        bool(re.search(r"극성|polarity", full)),
        bool(re.search(r"단자대\s*(?:온도\s*균일|등온)|등온\s*(?:조건|성|블록)|온도\s*구배", full)),
        bool(re.search(r"(?:기준\s*접점|cjc)\s*(?:온도\s*)?센서.{0,15}(?:정확도|위치|오차|교정)", full)),
    ]
    evidence_pat = re.compile(
        r"연장\s*도선|보상\s*도선|extension\s*wire|compensating\s*wire|"
        r"극성|polarity|등온|온도\s*구배|단자대\s*온도|cjc\s*센서.{0,12}정확도"
    )
    spans = _collect_spans(lines, evidence_pat)

    if sum(cues) >= 2:
        return "SATISFIED", spans
    if sum(cues) == 1:
        return "PARTIAL", spans
    return "MISSING", []


_TC_CJC_SUBREQUIREMENT_SPECS: tuple[tuple[str, str, Any], ...] = (
    (
        "thermocouple_hot_cold_junction_roles",
        "열전대 회로는 공정 온도를 감지하는 측정접점(Hot Junction)과 계측기 측 기준 온도를 형성하는 기준접점(Cold Junction, 냉접점)으로 구성되며, 두 접점의 역할을 명확히 구분해야 한다.",
        evaluate_tc_02_hot_cold_junction,
    ),
    (
        "thermocouple_cjc_necessity",
        "측정접점(Hot Junction) 온도가 일정하더라도 기준접점(Cold Junction) 온도가 주위 환경에 따라 변하면 열전대 출력전압이 변하여 측정오차가 발생하므로 냉접점 보상(CJC)이 필수적이다.",
        evaluate_tc_04_cjc_necessity,
    ),
    (
        "thermocouple_ice_point_compensation",
        "빙점 보상(Ice Point Compensation)은 얼음조(Ice Bath) 등을 사용하여 기준접점 온도를 0°C로 일정하게 유지하는 방식으로, 기준시험 및 교정에서 정확도가 높으나 산업 현장 적용과 유지관리가 곤란하다.",
        evaluate_tc_05_ice_point,
    ),
    (
        "thermocouple_electronic_cjc_method",
        "전자적 냉접점 보상(Electronic CJC)은 Thermistor, RTD 또는 반도체 온도센서 등 별도 온도센서로 기준접점(단자대) 온도를 측정하고 이를 이용해 기준접점 영향을 자동 보상하는 방식으로 산업 현장에서 표준적으로 적용된다.",
        evaluate_tc_06_electronic_cjc,
    ),
)


def evaluate_thermocouple_cjc_subrequirements(
    topic_id: str,
    question_text: str,
    answer_text: str,
    existing_requirement_ids: set[str],
) -> list[dict[str, Any]]:
    """Emit granular TC-02/04/05/06 sub-requirements derived from approved CJC anchors."""
    if select_thermocouple_cjc_scope(topic_id, question_text) is None:
        return []
    rows: list[dict[str, Any]] = []
    for req_id, statement, evaluator in _TC_CJC_SUBREQUIREMENT_SPECS:
        if req_id in existing_requirement_ids:
            continue
        status, spans = evaluator(answer_text)
        if status == "MISSING":
            spans = []
        span = spans[0] if spans else None
        rows.append({
            "owner_topic_id": topic_id,
            "requirement_id": req_id,
            "requirement_text": statement,
            "status": status,
            "evidence_mode": "bounded_thermocouple_cjc_relation",
            "importance": "must",
            "pass_required": False,
            "matched_terms": [],
            "matched_concept_tokens": [],
            "matched_identity_tokens": [],
            "concept_token_coverage": 1.0 if status == "SATISFIED" else 0.5 if status == "PARTIAL" else 0.0,
            "required_term_count": 0,
            "match_threshold": 0,
            "identity_term_matched": status != "MISSING",
            "source_span": span,
            "source_spans": spans,
            "evidence_text": (
                answer_text[span["start"]:span["end"]] if span is not None else ""
            ),
        })
    return rows
