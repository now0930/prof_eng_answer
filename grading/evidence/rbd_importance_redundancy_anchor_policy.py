"""Bounded deterministic relation policies for RBD, Importance Analysis & Redundancy Design Topic Pack (RIR-01..07).

Enforces:
- Source-grounded SATISFIED / PARTIAL / MISSING boundaries for rir_01..rir_07
- 4-level Evidence Depth separation (NONE / MENTION / EXPLAIN / APPLY / JUSTIFY)
  so bare term mentions never earn SATISFIED while genuine semantic/ASR/cross-section
  evidence is recalled as PARTIAL rather than dropped as MISSING
- Parent-child sub-evidence decomposition without duplicating scoring groups
- Explicit misconception detection (RIR-E001..RIR-E006, including 1oo2 vs 2oo3
  comparison errors) as WRONG with grounded source spans, while excluding
  quoted/negated misconceptions, RBD/FTA duality explanations, and pure
  series-system illustrative examples.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Any

from grading.evidence.asr_term_normalizer import (
    build_candidate_normalized_lines,
    extract_asr_normalization_candidates,
)
from grading.scoring.judgment_guardrails import is_bare_term_enumeration_clause

RBD_IMPORTANCE_REDUNDANCY_TOPIC_ID = (
    "reliability_block_diagram_importance_analysis_redundancy_design"
)

RIR_REQUIREMENT_META: dict[str, dict[str, str]] = {
    "rir_01_rbd_success_logic_and_construction_procedure": {
        "code": "RIR-01",
        "label": "RBD 성공 논리 및 작성 절차",
        "missing_concept": "RBD(성공 경로 논리 모델)의 본질과 작성 절차(경계·블록 분할·직/병렬/k-out-of-n 연결·신뢰도 계산 및 검증)",
        "accurate_fact": "RBD는 시스템 기능을 성공적으로 수행하는 성공 경로(Success Path)를 블록으로 연결하는 성공 논리 모델이며, 경계·성공 기준 정의 → 기능 블록 분할 → 직렬·병렬·k-out-of-n 연결 → 독립성·CCF·수리 가정 기반 계산 및 검증 순으로 작성한다.",
        "suggested_expression": "RBD는 시스템 경계와 성공 기준을 정의한 뒤 기능 블록을 직렬·병렬·k-out-of-n 성공 경로로 연결하고 독립성·CCF·수리 가정을 반영해 신뢰도를 계산·검증한다.",
        "field_application": "물리 배선도·계통도와 혼동하지 않고, 기능 요구조건과 운전 조건(성공 기준)을 명시한 뒤 모델을 구성한다.",
    },
    "rir_02_rbd_vs_fta_fmea_role_and_direction": {
        "code": "RIR-02",
        "label": "RBD·FTA·FMEA·중요도 분석 역할 및 방향 구분",
        "missing_concept": "FMEA(귀납·Bottom-Up)·FTA(연역·Top-Down 실패 논리)·RBD(성공 논리)·부품 중요도 분석(개선 우선순위)의 출발 질문과 논리 방향 구분",
        "accurate_fact": "FMEA는 '무엇이 고장날 수 있는가?'의 귀납적 분석, FTA는 '왜 실패하는가?'의 연역적(Top Event + AND/OR 게이트) 실패 논리, RBD는 '어떻게 성공하는가?'의 성공 논리, 중요도 분석은 '어떤 부품을 우선 개선할 것인가?'의 정량 평가다.",
        "suggested_expression": "RBD는 성공 경로를 표현하는 성공 논리이고 FTA는 Top Event의 다수 원인 조합을 전개하는 연역적 실패 논리이며 FMEA는 귀납적 Bottom-Up 분석으로 출발 질문과 관점이 다르다.",
        "field_application": "설계 단계에서는 FMEA로 고장 형태를 도출하고 FTA/RBD로 조합·성공 경로를 모델링하며 중요도 분석으로 개선 대상을 도출한다.",
    },
    "rir_03_function_mode_cause_effect_separation": {
        "code": "RIR-03",
        "label": "기능·신호형식·고장형태·원인·영향 계층 분리",
        "missing_concept": "기능(Function), 신호 형식(4–20 mA), 고장 형태(Failure Mode), 원인(Cause), 국부 영향(Local Effect), 시스템 영향(System Effect)의 계층 구분",
        "accurate_fact": "기능은 측정·전송이고 4–20 mA는 신호 형식이며, 출력 고정·편향·드리프트는 고장 형태, 도압관 막힘 등은 원인, 오지시는 국부 영향, 공정 정지/트립은 시스템 영향이다.",
        "suggested_expression": "기능(압력 측정·전송)과 신호 형식(4–20 mA)을 분리하고 고장 형태(출력 고정·드리프트), 원인(도압관 막힘 등), 국부 영향(오지시), 시스템 영향(설비 트립)을 계층별로 구분한다.",
        "field_application": "계측 루프 FMEA 작성 시 원인·고장형태·국부/시스템 영향을 한 문장에 섞지 않고 도압관 막힘 방향은 공정 조건에 따라 판단한다.",
    },
    "rir_04_component_importance_measures_and_metrics": {
        "code": "RIR-04",
        "label": "부품 중요도 분석 개념·정량 지표 및 구조 해석",
        "missing_concept": "부품 고장이 시스템 신뢰도에 미치는 영향(중요도 개념)과 정량 지표(Birnbaum·Criticality·Fussell-Vesely·RAW/RRW), Cut Set·민감도 및 직렬/복합 RBD 해석",
        "accurate_fact": "Birnbaum, Criticality, Fussell-Vesely, RAW/RRW 및 최소절단집합(Cut Set)·민감도 분석으로 부품이 시스템 신뢰도에 미치는 기여도와 민감도를 평가하며, 병렬·복합 구조에서는 단순 최저 신뢰도 부품보다 직렬 단일고장점(SPOF)의 중요도가 더 클 수 있다.",
        "suggested_expression": "Birnbaum·Criticality·Fussell-Vesely·RAW/RRW 지표와 최소절단집합(Cut Set) 분석을 통해 직렬 SPOF와 중복 경로 부품의 시스템 신뢰도 민감도·기여도를 정량 평가한다.",
        "field_application": "단순 직렬계에서는 최저 신뢰도 부품이 우선 취약점이 되지만 복합 RBD에서는 구조와 Cut Set 기여도를 함께 계산한다.",
    },
    "rir_05_improvement_priority_holistic_criteria": {
        "code": "RIR-05",
        "label": "개선 우선순위의 종합 공학적 판단 기준",
        "missing_concept": "고장 영향 심각도, 시스템 구조(SPOF), 정량 중요도 지표, CCF 취약성, 개선 가능성·비용·운전/정비 조건을 결합한 종합 우선순위 기준",
        "accurate_fact": "개선 우선순위는 단일 부품의 신뢰도 수치 하나가 아니라 RBD 구조·고장 영향 심각도·정량 중요도 지표·CCF 취약성·비용·개선 가능성 및 운전/유지보수 조건을 종합 비교해 결정한다.",
        "suggested_expression": "개선 우선순위는 부품 신뢰도 수치뿐 아니라 RBD 구조(SPOF), 고장 영향 심각도, 중요도 지표, CCF 취약성, 비용과 정비·운전 조건을 종합 평가해 결정한다.",
        "field_application": "저신뢰도 부품이라도 중복되어 영향이 작거나 교체 비용·정비 제약이 크면 직렬 SPOF나 고위험 설비부터 우선 개선한다.",
    },
    "rir_06_evidence_based_redundancy_and_voting_selection": {
        "code": "RIR-06",
        "label": "근거 기반 중복설계 대상·구조 및 Voting 선정",
        "missing_concept": "중요도 분석 결과와 중복 대상 선정의 연결(왜→무엇을→어떻게) 및 능동/대기/k-out-of-n(1oo2·2oo2·2oo3)의 안전성 대 가용성(불필요 트립) 상충 비교",
        "accurate_fact": "중요도 분석으로 취약 구성품·SPOF를 입증한 뒤 중복 대상을 선정하고, 기능 성공·실패 기준과 운전 요구(안전측 Fail-Safe 대 불필요 트립 허용도·비용)에 맞춰 능동 병렬/대기/1oo2·2oo2·2oo3 Voting을 선정한다(어느 방식이 항상 최선이 아님).",
        "suggested_expression": "중요도 분석 결과 시스템 신뢰도 영향이 큰 취약 부품을 중복 대상으로 선정하고, 1oo2(안전성 유리·오동작 트립 증가)·2oo2(가용성 유리·위험고장 취약)·2oo3(균형·비용 증가)의 상충관계를 운전 요구에 맞춰 선정한다.",
        "field_application": "안전계장(SIS)이나 공정 운전 요구에 따라 위험고장(Dangerous Failure)과 안전고장(Safe/Spurious Trip) 허용도를 정량 비교해 Voting을 결정한다.",
    },
    "rir_07_redundancy_limits_ccf_and_verification_boundary": {
        "code": "RIR-07",
        "label": "중복설계 한계(CCF·SPOF) 저감 및 시험·정비 검증",
        "missing_concept": "독립성 가정의 한계(CCF·절체/보팅부 SPOF), 물리적 분리·다양성 저감 대책 및 진단·정기 기능시험(Proof Test)·정비 검증 경계",
        "accurate_fact": "중복설계 효과는 공통원인고장(CCF)과 절체 스위치·보팅 로직 SPOF로 제한되므로 전원·신호 경로 분리 및 다양성(Diversity)으로 CCF를 저감하고 진단 커버리지·정기 시험(Proof Test)·정비 및 이력 피드백으로 효과를 검증해야 한다.",
        "suggested_expression": "중복설계는 공통원인고장(CCF)과 절체부 SPOF로 효과가 제한되므로 전원·신호 물리적 분리와 다양성을 적용하고 정기 기능시험(Proof Test)·진단·정비 조건을 통해 중복 효과를 검증한다.",
        "field_application": "중복 구성품(제어기·센서·구동기 등)의 전원·배선·공통 유틸리티를 분리하고 시험·정비 주기를 반영해 목표 신뢰도 달성 여부를 검증한다.",
    },
    "rir_08_question_alignment": {
        "code": "RIR-08",
        "label": "문제 직접 대응도 (Question Alignment)",
        "missing_concept": "출제 문항 핵심 요구사항(중요도 분석 필요성·결과 활용·개선방안) 중심의 답안 전개 및 주변 일반 지식 과잉 서술 억제",
        "accurate_fact": "답안은 문항이 직접 묻는 핵심 요구(부품 중요도 분석의 필요성·정량 방법, 결과 기반 우선순위 판단, 근거 기반 신뢰도 개선방안)에 집중해야 하며, 묻지 않은 일반 이론 나열 비중이 과도하면 문제 대응도가 낮아진다.",
        "suggested_expression": "부품 중요도 분석의 목적·정량 지표와 그 결과를 활용한 중요부품(Weak Link) 선정 및 중복설계·고신뢰도 부품 적용·예방보전 논리를 답안 핵심 비중으로 배치하고, 주변 일반론 과잉 서술을 피한다.",
        "field_application": "문항의 핵심 동사·요구 축(필요성, 결과 활용, 개선 방안)별로 목차를 직결시켜 지식 나열형 답안을 방지한다.",
    },
    "rir_09_analysis_to_action_linkage": {
        "code": "RIR-09",
        "label": "분석→의사결정→개선 연결 (Analysis-to-Action Linkage)",
        "missing_concept": "부품 중요도 분석을 통해 중요부품(Weak Link)을 선정하고, 선정된 중요부품에 대해 중복설계·고신뢰도 부품 적용·예방보전 등 개선방안을 논리적으로 연결하는 전개(특정 설비 예시를 임의로 가정할 필요는 없음)",
        "accurate_fact": "부품 중요도 분석을 통하여 시스템 신뢰도에 큰 영향을 미치는 중요부품(Weak Link)을 선정하고, 선정된 중요부품에 대하여 중복설계(적정 Voting)·고신뢰도 부품 적용·예방보전 및 CCF 저감 대책을 논리적으로 연결해 수행해야 한다.",
        "suggested_expression": "부품 중요도 분석(Birnbaum·Criticality·FV·Cut Set 등)을 통하여 시스템 신뢰도에 큰 영향을 미치는 중요부품(Weak Link)을 선정하고, 고장 영향·비용·운전 조건 기준에 따라 선정된 중요부품에 대하여 중복설계, 고신뢰도 부품 적용, 예방보전 등을 수행한다.",
        "field_application": "특정 기기 예시를 강제하지 않고도 '중요도 분석 → 중요부품(Weak Link) 선정 → 대상별 개선방안(중복설계·고신뢰도 부품·예방보전)' 연결 논리가 드러나도록 작성한다.",
    },
}

_QUOTED_OR_NEGATED = re.compile(
    r'["“”「」『』\'`]|(?:라고|라는)\s*(?:주장|가정|인용|오해|표현|단정|오류|생각)|'
    r"틀린\s*(?:주장|예|표현)|잘못된\s*(?:주장|예|표현)|오개념|오해|혼동|"
    r"(?:금지|해서는\s*안|아니다|아니며|아니라|아니고|볼\s*수\s*없|볼\s*것이\s*아니|"
    r"단정(?:하|할\s*수)\s*(?:없|않|지\s*않)|동일하지\s*않|같지\s*않|취급하지\s*않|취급해서는\s*안|"
    r"보장(?:하|되)(?:지\s*않|는\s*것은\s*아니)|보장할\s*수\s*없|입증(?:하|되)(?:지\s*않|는\s*것은\s*아니)|"
    r"결정(?:하|되)(?:지\s*않|는\s*것은\s*아니)|최선(?:이|은)\s*아니|항상\s*최선(?:이|은)\s*아니|"
    r"우수하(?:다|다고)\s*(?:단정|볼\s*수)\s*(?:없|않)|"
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

_EXPLANATORY_PREDICATE_PAT = re.compile(
    r"유지(?:되|하)|동작(?:하|되)|수행(?:하면|하|되)|발생(?:하|되)|"
    r"미치(?:는|며|고|어)|영향(?:을|이)\s*(?:미치|주|크)|"
    r"설명|의미(?:하|한)|나타내|표현(?:하|한)|구분(?:하|되)|비교(?:해|하|하여)|"
    r"증가(?:하|되)|감소(?:하|되)|저하(?:되|하)|향상(?:되|하)|제한(?:되|하)|"
    r"방지(?:하|되)|저감(?:하|되)|선정(?:했|하|되)|결정(?:했|하|되)|검증(?:했|하|되)|"
    r"계산(?:하|되)|산정(?:하|되)|분리(?:하|해|되)|기여(?:하|도)|민감(?:하|도)|"
    r"일치(?:하면|시)|작동(?:하|되)|트립(?:되|하|이\s*(?:증가|감소|발생))|차단(?:하|되)|"
    r"때문|이므로|로\s*인해|경우에|이다|한다|된다|않는다|않고|않으며|있으며|있다|"
    r"\b(?:maintains?|operates?|fails?|causes?|reduces?|increases?|prevents?|separates?|verifies?|selects?)\b",
    re.IGNORECASE,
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


def _is_bare_listing_or_heading(raw_line: str) -> bool:
    stripped = raw_line.strip()
    if not stripped:
        return True
    if _SHORT_HEADING_PAT.match(raw_line):
        return True
    if is_bare_term_enumeration_clause(raw_line):
        return True
    norm = _norm(stripped)
    if len(norm) <= 36 and not _EXPLANATORY_PREDICATE_PAT.search(norm):
        return True
    return False


def _has_explanatory_line(
    lines: list[tuple[int, int, str, str, list[dict[str, Any]]]],
    pattern: re.Pattern[str],
) -> bool:
    for _, _, raw, norm, _ in lines:
        if not pattern.search(norm):
            continue
        if _is_bare_listing_or_heading(raw):
            continue
        if _EXPLANATORY_PREDICATE_PAT.search(norm):
            return True
    return False


def _collect_spans(
    lines: list[tuple[int, int, str, str, list[dict[str, Any]]]],
    pattern: re.Pattern[str],
    *,
    limit: int = 5,
) -> list[dict[str, int]]:
    body_spans: list[dict[str, int]] = []
    heading_spans: list[dict[str, int]] = []
    for start, end, raw, norm, _ in lines:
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
    lines: list[tuple[int, int, str, str, list[dict[str, Any]]]],
    pattern: re.Pattern[str],
    *,
    extra_guard: re.Pattern[str] | None = None,
) -> list[dict[str, int]]:
    hits: list[dict[str, int]] = []
    for s, e, raw, norm, _ in lines:
        if not pattern.search(norm):
            continue
        if _QUOTED_OR_NEGATED.search(raw) or _QUOTED_OR_NEGATED.search(norm):
            continue
        if extra_guard is not None and (extra_guard.search(raw) or extra_guard.search(norm)):
            continue
        hits.append({"start": s, "end": e})
    return hits


def _collect_detected_terms(
    full_norm: str,
    term_specs: list[tuple[str, re.Pattern[str]]],
) -> list[str]:
    found: list[str] = []
    for label, pat in term_specs:
        if pat.search(full_norm) and label not in found:
            found.append(label)
    return found


def _asr_candidates_for_spans(
    spans: list[dict[str, int]],
    audit: dict[str, Any],
) -> list[dict[str, Any]]:
    accepted = [c for c in audit.get("candidates", []) if c.get("decision") == "accepted"]
    if not spans or not accepted:
        return []
    matched: list[dict[str, Any]] = []
    seen_spans: set[tuple[int, int]] = set()
    for cand in accepted:
        cs = int(cand["source_span"]["start"])
        ce = int(cand["source_span"]["end"])
        if any(not (ce <= sp["start"] or cs >= sp["end"]) for sp in spans):
            key = (cs, ce)
            if key not in seen_spans:
                seen_spans.add(key)
                matched.append(cand)
    return matched


def _apply_asr_only_mention_cap(
    status: str,
    evidence_level: str,
    spans: list[dict[str, int]],
    lines: list[tuple[int, int, str, str, list[dict[str, Any]]]],
    used_cands: list[dict[str, Any]],
    notes: list[str],
) -> tuple[str, str]:
    """Ensure medium-confidence ASR candidates alone never confirm SATISFIED."""
    if not used_cands or status == "WRONG":
        return status, evidence_level
    capped_cands = [
        c for c in used_cands if c.get("max_evidence_level_alone") == "MENTION"
    ]
    if not capped_cands:
        return status, evidence_level
    span_ranges = {(sp["start"], sp["end"]) for sp in spans}
    non_asr_explanatory = False
    for start, end, raw, _, line_cands in lines:
        if (start, end) not in span_ranges:
            continue
        has_capped = any(c.get("max_evidence_level_alone") == "MENTION" for c in line_cands)
        if not has_capped and not _is_bare_listing_or_heading(raw):
            non_asr_explanatory = True
            break
    if not non_asr_explanatory and evidence_level in {"EXPLAIN", "APPLY", "JUSTIFY"}:
        notes.append("중신뢰도 음성인식 후보 단독 근거이므로 MENTION/PARTIAL 상한 유지")
        return "PARTIAL", "MENTION"
    if not non_asr_explanatory and status == "SATISFIED":
        notes.append("음성인식 후보만으로 SATISFIED 판정 금지(PARTIAL 유지)")
        return "PARTIAL", "MENTION"
    return status, evidence_level


def _build_detail(
    *,
    status: str,
    spans: list[dict[str, int]],
    evidence_level: str,
    concept_detected: bool,
    technical_correctness: str,
    detected_terms: list[str],
    sub_evidence: list[dict[str, Any]],
    asr_candidates_used: list[dict[str, Any]],
    notes: list[str],
) -> dict[str, Any]:
    return {
        "status": status,
        "spans": spans if status != "MISSING" else [],
        "evidence_level": evidence_level,
        "concept_detected": concept_detected,
        "technical_correctness": technical_correctness,
        "detected_terms": detected_terms,
        "sub_evidence": sub_evidence,
        "asr_candidates_used": asr_candidates_used,
        "evidence_recall_notes": notes,
    }


def _eval_rir_01_detail(
    answer_text: str,
    lines: list[tuple[int, int, str, str, list[dict[str, Any]]]],
    full: str,
    audit: dict[str, Any],
) -> dict[str, Any]:
    wrong_pat = re.compile(
        r"(?:rbd|신뢰성\s*블록도).{0,40}(?:실패\s*경로|고장\s*경로)(?:를|을)?\s*(?:전개|표현)하는\s*(?:실패\s*논리|고장\s*논리|도식|그림|모델)|"
        r"(?:rbd|신뢰성\s*블록도).{0,60}(?:단순\s*)?(?:물리적?\s*)?(?:배선도|계통도|회로도)(?:와|과)?\s*(?:동일|같다|이다)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat, extra_guard=_DUALITY_EXCEPTION)

    has_rbd_term = bool(re.search(r"rbd|신뢰성\s*블록도|reliability\s*block\s*diagram", full))
    has_series_and_parallel = bool(
        re.search(r"직렬", full) and re.search(r"병렬", full)
    )
    has_rbd_success = bool(
        has_rbd_term and re.search(r"성공\s*(?:경로|논리|기능)|success\s*path", full)
    )
    has_boundary = bool(re.search(r"경계|요구\s*기능|성공.{0,8}기준|운전\s*조건|평가\s*대상", full))
    has_block_split = bool(re.search(r"블록\s*(?:분할|구성|정의)|기능\s*블록", full))
    has_topology = bool(re.search(r"직렬|병렬|k[\s-]*out[\s-]*of[\s-]*n|r_s|r_p|∏|\bprod\b", full))
    has_calc_verify = bool(re.search(r"독립|신뢰도\s*(?:계산|산정)|수리|ccf|검증", full))
    has_procedure = has_boundary and has_block_split and has_topology and has_calc_verify

    has_rbd_success_explained = _has_explanatory_line(
        lines,
        re.compile(r"(?:rbd|신뢰성\s*블록도|reliability\s*block\s*diagram).{0,60}(?:성공\s*(?:경로|논리|기능)|success\s*path)|(?:성공\s*(?:경로|논리|기능)|success\s*path).{0,60}(?:rbd|신뢰성\s*블록도)"),
    )
    has_structure_success_explained = _has_explanatory_line(
        lines,
        re.compile(
            r"(?:두\s*경로|병렬|중복).{0,24}(?:중\s*하나|하나가|모두).{0,24}(?:기능|성공|유지|동작)|"
            r"(?:직렬|모든\s*(?:구성품|블록)).{0,24}(?:정상|기능|동작|성공)(?:해야|하여야|시)"
        ),
    )

    span_pat = re.compile(
        r"rbd|신뢰성\s*블록도|성공\s*경로|성공\s*논리|블록\s*분할|직렬|병렬|k[\s-]*out[\s-]*of[\s-]*n|기능.{0,12}유지"
    )
    spans = wrong_spans or _collect_spans(lines, span_pat)
    detected_terms = _collect_detected_terms(
        full,
        [
            ("RBD/신뢰성 블록도", re.compile(r"rbd|신뢰성\s*블록도|reliability\s*block\s*diagram")),
            ("성공 경로/성공 논리", re.compile(r"성공\s*(?:경로|논리|기능)|success\s*path")),
            ("직렬·병렬 구조", re.compile(r"직렬|병렬")),
            ("기능 블록 분할", re.compile(r"블록\s*(?:분할|구성|정의)|기능\s*블록")),
            ("계산·검증", re.compile(r"신뢰도\s*(?:계산|산정)|검증|독립성")),
        ],
    )
    used_cands = _asr_candidates_for_spans(spans, audit)
    notes: list[str] = []
    if used_cands:
        notes.append("음성인식/표기 변형 후보를 통해 원문 손상 없이 RBD 용어를 탐지함")

    sub_evidence = [
        {
            "id": "rbd_definition_and_boundary",
            "label": "기능·평가 대상 및 시스템 경계 정의",
            "detected": bool(has_rbd_success or has_boundary),
            "level": "EXPLAIN" if has_rbd_success_explained else ("MENTION" if (has_rbd_term or has_boundary) else "NONE"),
            "spans": _collect_spans(lines, re.compile(r"rbd|신뢰성\s*블록도|경계|요구\s*기능|성공.{0,8}기준|평가\s*대상"), limit=2),
        },
        {
            "id": "rbd_block_topology",
            "label": "구성품 블록 분할 및 직렬·병렬·k-out-of-n 연결",
            "detected": bool(has_block_split or has_series_and_parallel or has_structure_success_explained),
            "level": "APPLY" if (has_block_split and has_topology) else ("EXPLAIN" if has_structure_success_explained else ("MENTION" if has_topology else "NONE")),
            "spans": _collect_spans(lines, re.compile(r"블록\s*(?:분할|구성|정의)|기능\s*블록|직렬|병렬|k[\s-]*out[\s-]*of[\s-]*n"), limit=2),
        },
        {
            "id": "rbd_data_calc_verify",
            "label": "신뢰도 데이터 적용·계산 및 모델 검증",
            "detected": bool(has_calc_verify),
            "level": "JUSTIFY" if (has_procedure and has_calc_verify) else ("MENTION" if has_calc_verify else "NONE"),
            "spans": _collect_spans(lines, re.compile(r"독립|신뢰도\s*(?:계산|산정)|수리|검증"), limit=2),
        },
    ]

    if wrong_spans:
        return _build_detail(
            status="WRONG",
            spans=wrong_spans,
            evidence_level="EXPLAIN",
            concept_detected=True,
            technical_correctness="INCORRECT",
            detected_terms=detected_terms or ["RBD 논리 오류"],
            sub_evidence=sub_evidence,
            asr_candidates_used=used_cands,
            notes=notes,
        )

    if has_rbd_success and has_procedure:
        status, level = "SATISFIED", "JUSTIFY"
        correctness = "CORRECT"
    elif has_rbd_success or (has_rbd_term and re.search(r"직렬|병렬|성공|작성\s*절차|블록", full)):
        status = "PARTIAL"
        if has_boundary and (has_block_split or has_topology) and _has_explanatory_line(lines, span_pat):
            level = "APPLY"
            correctness = "CORRECT"
        elif has_rbd_success_explained or has_structure_success_explained:
            level = "EXPLAIN"
            correctness = "CORRECT"
        else:
            level = "MENTION"
            correctness = "UNVERIFIED"
    elif has_series_and_parallel:
        status = "PARTIAL"
        level = "EXPLAIN" if has_structure_success_explained else "MENTION"
        correctness = "CORRECT" if level == "EXPLAIN" else "UNVERIFIED"
        notes.append("직렬·병렬 구조 표현을 RIR-01 부분 근거로 회수(성공 논리·절차 설명 미흡으로 PARTIAL)")
    else:
        return _build_detail(
            status="MISSING",
            spans=[],
            evidence_level="NONE",
            concept_detected=False,
            technical_correctness="NOT_APPLICABLE",
            detected_terms=[],
            sub_evidence=sub_evidence,
            asr_candidates_used=[],
            notes=notes,
        )

    status, level = _apply_asr_only_mention_cap(status, level, spans, lines, used_cands, notes)
    return _build_detail(
        status=status,
        spans=spans,
        evidence_level=level,
        concept_detected=True,
        technical_correctness=correctness,
        detected_terms=detected_terms,
        sub_evidence=sub_evidence,
        asr_candidates_used=used_cands,
        notes=notes,
    )


def _eval_rir_02_detail(
    answer_text: str,
    lines: list[tuple[int, int, str, str, list[dict[str, Any]]]],
    full: str,
    audit: dict[str, Any],
) -> dict[str, Any]:
    wrong_pat = re.compile(
        r"(?:rbd|신뢰성\s*블록도).{0,18}(?:와|과)\s*(?:fta|결함수).{0,22}(?:완전히\s*)?(?:동일|같은\s*그림|같은\s*기법|차이가\s*없)|"
        r"fmea.{0,28}(?:연역적|top[\s-]*down|하향식|하향\s*전개)|"
        r"fmea.{0,24}(?:단순\s*)?원인만\s*(?:찾|나열)(?:는|하는)\s*(?:기법|절차|분석)|"
        r"fta.{0,28}(?:귀납적|bottom[\s-]*up|상향식|상향\s*전개)|"
        r"fta.{0,30}(?:하나의\s*원인만\s*표현|단일\s*원인만\s*표현|복합\s*원인.{0,16}(?:표현|나타낼)\s*수\s*없)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat, extra_guard=_DUALITY_EXCEPTION)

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
    has_fta_or_fmea_mention = bool(re.search(r"\bfta\b|결함수|\bfmea\b", full))
    has_partial_contrast = bool(
        re.search(r"rbd|신뢰성\s*블록도", full)
        and re.search(r"fta|fmea", full)
        and re.search(r"성공|실패|고장\s*형태|방향|질문|귀납적|연역적", full)
    )
    has_role_explained = _has_explanatory_line(
        lines,
        re.compile(r"(?:fta|결함수|fmea).{0,40}(?:성공|실패|귀납적|연역적|top\s*event|고장\s*형태|고장\s*원인|조합|차이|구분)"),
    )

    span_pat = re.compile(r"fmea|fta|결함수|rbd|성공\s*논리|실패\s*논리|귀납적|연역적|top\s*event|출발\s*질문|우선순위")
    spans = wrong_spans or _collect_spans(lines, span_pat)
    detected_terms = _collect_detected_terms(
        full,
        [
            ("FTA/결함수", re.compile(r"\bfta\b|결함수")),
            ("FMEA", re.compile(r"\bfmea\b")),
            ("성공 논리 vs 실패 논리", re.compile(r"성공\s*(?:경로|논리)|실패\s*(?:경로|논리)")),
            ("귀납적 vs 연역적", re.compile(r"귀납적|연역적|bottom[\s-]*up|top[\s-]*down")),
        ],
    )
    used_cands = _asr_candidates_for_spans(spans, audit)
    notes: list[str] = []

    sub_evidence = [
        {
            "id": "rbd_fta_contrast",
            "label": "RBD(성공 논리) vs FTA(연역적 실패 논리) 구분",
            "detected": bool(has_rbd_fta_contrast or re.search(r"\bfta\b|결함수", full)),
            "level": "JUSTIFY" if has_rbd_fta_contrast else ("EXPLAIN" if has_role_explained else ("MENTION" if re.search(r"\bfta\b|결함수", full) else "NONE")),
            "spans": _collect_spans(lines, re.compile(r"fta|결함수|성공\s*논리|실패\s*논리|top\s*event"), limit=2),
        },
        {
            "id": "fmea_importance_role",
            "label": "FMEA(귀납적) 및 중요도 분석 출발 질문 구분",
            "detected": bool(has_fmea_and_importance_role or re.search(r"\bfmea\b", full)),
            "level": "APPLY" if has_fmea_and_importance_role else ("MENTION" if re.search(r"\bfmea\b", full) else "NONE"),
            "spans": _collect_spans(lines, re.compile(r"fmea|귀납적|bottom[\s-]*up|출발\s*질문"), limit=2),
        },
    ]

    if wrong_spans:
        return _build_detail(
            status="WRONG",
            spans=wrong_spans,
            evidence_level="EXPLAIN",
            concept_detected=True,
            technical_correctness="INCORRECT",
            detected_terms=detected_terms or ["기법 방향 오류"],
            sub_evidence=sub_evidence,
            asr_candidates_used=used_cands,
            notes=notes,
        )

    if has_rbd_fta_contrast and has_fmea_and_importance_role:
        status, level, correctness = "SATISFIED", "JUSTIFY", "CORRECT"
    elif has_rbd_fta_contrast:
        status, level, correctness = "PARTIAL", "EXPLAIN", "CORRECT"
    elif has_partial_contrast and has_role_explained:
        status, level, correctness = "PARTIAL", "EXPLAIN", "CORRECT"
    elif has_partial_contrast or has_fta_or_fmea_mention:
        status, level, correctness = "PARTIAL", "MENTION", "UNVERIFIED"
        if has_fta_or_fmea_mention and not has_partial_contrast:
            notes.append("관련 기법(FTA/FMEA) 언급은 확인되었으나 출발 질문·논리 방향 비교가 누락되어 PARTIAL(MENTION)")
    else:
        return _build_detail(
            status="MISSING",
            spans=[],
            evidence_level="NONE",
            concept_detected=False,
            technical_correctness="NOT_APPLICABLE",
            detected_terms=[],
            sub_evidence=sub_evidence,
            asr_candidates_used=[],
            notes=notes,
        )

    status, level = _apply_asr_only_mention_cap(status, level, spans, lines, used_cands, notes)
    return _build_detail(
        status=status,
        spans=spans,
        evidence_level=level,
        concept_detected=True,
        technical_correctness=correctness,
        detected_terms=detected_terms,
        sub_evidence=sub_evidence,
        asr_candidates_used=used_cands,
        notes=notes,
    )


def _eval_rir_03_detail(
    answer_text: str,
    lines: list[tuple[int, int, str, str, list[dict[str, Any]]]],
    full: str,
    audit: dict[str, Any],
) -> dict[str, Any]:
    wrong_pat = re.compile(
        r"4\s*[~–-]\s*20\s*ma.{0,18}(?:신호\s*형식|신호\s*범위)이?\s*아니라\s*(?:계측\s*)?기능\s*(?:자체|그\s*자체|이다|이며)|"
        r"4\s*[~–-]\s*20\s*ma\s*(?:출력\s*)?자체가\s*(?:계측기의\s*|계측\s*)?기능(?:이다|이며|이고|임)|"
        r"(?:도압관|impulse\s*line).{0,20}막(?:힘|히면|힐\s*때).{0,22}(?:무조건|항상|반드시).{0,20}(?:output\s*high|압력\s*고지시|최대\s*출력|상한)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)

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
    # Count distinct FMEA hierarchy facets without matching generic safety failure modes (위험/안전 고장).
    hierarchy_hits = sum([
        bool(re.search(r"4\s*[~–-]\s*20\s*ma|신호\s*형식|신호\s*범위", full)),
        bool(re.search(r"고장\s*형태|failure\s*mode|출력\s*고정|편향|드리프트", full)),
        bool(re.search(r"고장\s*원인|failure\s*cause|도압관|impulse\s*line", full)),
        bool(re.search(r"국부\s*영향|local\s*effect|압력\s*(?:고|오)지시", full)),
        bool(re.search(r"시스템\s*영향|system\s*effect|compressor\s*trip", full)),
    ])

    span_pat = re.compile(r"4\s*[~–-]\s*20\s*ma|신호\s*형식|고장\s*형태|failure\s*mode|국부\s*영향|시스템\s*영향|도압관|impulse\s*line")
    spans = wrong_spans or _collect_spans(lines, span_pat)
    detected_terms = _collect_detected_terms(
        full,
        [
            ("4-20 mA 신호 형식", re.compile(r"4\s*[~–-]\s*20\s*ma|신호\s*형식|신호\s*범위")),
            ("고장 형태(Failure Mode)", re.compile(r"고장\s*형태|failure\s*mode|출력\s*고정|편향|드리프트")),
            ("도압관/원인", re.compile(r"고장\s*원인|failure\s*cause|도압관|impulse\s*line")),
            ("국부·시스템 영향", re.compile(r"국부\s*영향|local\s*effect|시스템\s*영향|system\s*effect")),
        ],
    )
    used_cands = _asr_candidates_for_spans(spans, audit)
    notes: list[str] = []

    sub_evidence = [
        {
            "id": "function_signal_mode",
            "label": "기능·신호 형식(4–20 mA)·고장 형태 분리",
            "detected": bool(has_func_signal_mode or hierarchy_hits >= 2),
            "level": "EXPLAIN" if has_func_signal_mode else ("MENTION" if hierarchy_hits >= 2 else "NONE"),
            "spans": _collect_spans(lines, re.compile(r"4\s*[~–-]\s*20\s*ma|신호\s*형식|고장\s*형태|failure\s*mode"), limit=2),
        },
        {
            "id": "cause_local_system_effect",
            "label": "고장 원인·국부 영향·시스템 영향 분리",
            "detected": bool(has_cause_and_effects),
            "level": "APPLY" if has_cause_and_effects else "NONE",
            "spans": _collect_spans(lines, re.compile(r"도압관|impulse\s*line|국부\s*영향|시스템\s*영향"), limit=2),
        },
    ]

    if wrong_spans:
        return _build_detail(
            status="WRONG",
            spans=wrong_spans,
            evidence_level="EXPLAIN",
            concept_detected=True,
            technical_correctness="INCORRECT",
            detected_terms=detected_terms or ["계장 계층 오류"],
            sub_evidence=sub_evidence,
            asr_candidates_used=used_cands,
            notes=notes,
        )

    if has_func_signal_mode and has_cause_and_effects:
        status, level, correctness = "SATISFIED", "JUSTIFY", "CORRECT"
    elif has_func_signal_mode or has_cause_and_effects:
        status = "PARTIAL"
        level = "EXPLAIN" if _has_explanatory_line(lines, span_pat) else "MENTION"
        correctness = "CORRECT" if level == "EXPLAIN" else "UNVERIFIED"
    elif hierarchy_hits >= 2:
        status, level, correctness = "PARTIAL", "MENTION", "UNVERIFIED"
    else:
        return _build_detail(
            status="MISSING",
            spans=[],
            evidence_level="NONE",
            concept_detected=False,
            technical_correctness="NOT_APPLICABLE",
            detected_terms=[],
            sub_evidence=sub_evidence,
            asr_candidates_used=[],
            notes=notes,
        )

    return _build_detail(
        status=status,
        spans=spans,
        evidence_level=level,
        concept_detected=True,
        technical_correctness=correctness,
        detected_terms=detected_terms,
        sub_evidence=sub_evidence,
        asr_candidates_used=used_cands,
        notes=notes,
    )


def _eval_rir_04_detail(
    answer_text: str,
    lines: list[tuple[int, int, str, str, list[dict[str, Any]]]],
    full: str,
    audit: dict[str, Any],
) -> dict[str, Any]:
    wrong_pat = re.compile(
        r"(?:모든|어떠한|전체)\s*(?:시스템|rbd)?\s*구조(?:에서|와\s*무관하게).{0,28}(?:개별\s*)?신뢰도가\s*가장\s*낮은\s*부품이\s*(?:항상|무조건)\s*(?:가장\s*중요|최우선)|"
        r"rbd\s*구조(?:와|나).{0,16}무관하게.{0,22}신뢰도\s*수치만(?:으로)?\s*(?:중요도|개선\s*우선순위)(?:가|를)\s*(?:결정|확정)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat, extra_guard=_SERIES_ONLY_EXAMPLE)

    has_metric_names = bool(
        re.search(
            r"birnbaum|번바움|i_b|∂r_s/∂r_i|criticality|크리티컬리티|i_cr|"
            r"fussell[\s-]*vesely|퍼셀[\s-]*베젤리|i_fv|\braw\b|\brrw\b|"
            r"최소\s*절단\s*집합|minimal\s*cut\s*set|cut\s*set|민감도\s*분석",
            full,
        )
    )
    has_measures = bool(
        re.search(r"중요도\s*(?:분석|지표|평가)|importance", full)
        and re.search(
            r"birnbaum|번바움|i_b|∂r_s/∂r_i|criticality|크리티컬리티|i_cr|"
            r"fussell[\s-]*vesely|퍼셀[\s-]*베젤리|i_fv|\braw\b|\brrw\b",
            full,
        )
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
    has_importance_concept_explained = _has_explanatory_line(
        lines,
        re.compile(
            r"(?:부품|구성품|요소)\s*(?:고장|신뢰도).{0,32}시스템\s*신뢰도.{0,24}(?:영향|민감|기여|변화)|"
            r"(?:중요도\s*(?:분석|지표|평가)|importance).{0,32}(?:민감도|기여도|영향|정량)|"
            r"시스템.{0,12}(?:weak\s*link|취약(?:점|부품)).{0,16}(?:찾|선정|도출)|"
            r"시스템.{0,12}신뢰도를\s*결정하는\s*부품"
        ),
    ) or bool(
        re.search(r"중요도\s*분석", full)
        and re.search(r"weak\s*link.{0,16}(?:찾|선정|위함)|신뢰도를\s*결정하는\s*부품", full)
    )
    has_importance_applied = _has_explanatory_line(
        lines,
        re.compile(
            r"(?:중요도\s*분석|birnbaum|criticality|fussell[\s-]*vesely|cut\s*set|단일\s*고장점|spof).{0,36}(?:취약|선정|도출|적용|중복)"
        ),
    )
    has_importance_mention = bool(
        has_metric_names
        or re.search(
            r"부품\s*(?:신뢰도\s*)?중요도|중요도\s*(?:분석|지표|평가)|importance|"
            r"저신뢰도\s*부품|신뢰도(?:가|는)\s*(?:가장\s*)?낮은\s*부품|취약\s*(?:부품|구성품)|weak\s*link",
            full,
        )
    )

    span_pat = re.compile(
        r"birnbaum|criticality|fussell[\s-]*vesely|\braw\b|\brrw\b|cut\s*set|최소\s*절단\s*집합|민감도|중요도|단일\s*고장점|spof|저신뢰도\s*부품|신뢰도.{0,10}낮은\s*부품|weak\s*link"
    )
    spans = wrong_spans or _collect_spans(lines, span_pat)
    detected_terms = _collect_detected_terms(
        full,
        [
            ("중요도 분석", re.compile(r"부품\s*(?:신뢰도\s*)?중요도|중요도\s*(?:분석|지표|평가)|importance")),
            ("Weak Link/취약 부품", re.compile(r"weak\s*link|저신뢰도\s*부품|단일\s*고장점|spof")),
            ("Birnbaum/Criticality/FV/RAW/RRW", re.compile(r"birnbaum|criticality|fussell[\s-]*vesely|\braw\b|\brrw\b")),
            ("Cut Set/민감도", re.compile(r"cut\s*set|최소\s*절단\s*집합|민감도")),
        ],
    )
    used_cands = _asr_candidates_for_spans(spans, audit)
    notes: list[str] = []

    sub_evidence = [
        {
            "id": "importance_concept",
            "label": "중요도 분석 개념 (부품 고장이 시스템 신뢰도에 미치는 영향)",
            "detected": bool(has_importance_concept_explained or re.search(r"저신뢰도\s*부품|중요도", full)),
            "level": "EXPLAIN" if has_importance_concept_explained else ("MENTION" if re.search(r"저신뢰도\s*부품|중요도", full) else "NONE"),
            "spans": _collect_spans(lines, re.compile(r"저신뢰도\s*부품|중요도|시스템\s*신뢰도.{0,18}영향"), limit=2),
        },
        {
            "id": "importance_methods",
            "label": "중요도 분석 방법 (정량 지표·Cut Set·민감도 분석)",
            "detected": bool(has_measures or has_metric_names),
            "level": "JUSTIFY" if (has_measures and has_structure_nuance) else ("EXPLAIN" if has_measures else ("MENTION" if has_metric_names else "NONE")),
            "spans": _collect_spans(lines, re.compile(r"birnbaum|criticality|fussell[\s-]*vesely|\braw\b|\brrw\b|cut\s*set|민감도"), limit=2),
        },
    ]

    if wrong_spans:
        return _build_detail(
            status="WRONG",
            spans=wrong_spans,
            evidence_level="EXPLAIN",
            concept_detected=True,
            technical_correctness="INCORRECT",
            detected_terms=detected_terms or ["중요도 해석 오류"],
            sub_evidence=sub_evidence,
            asr_candidates_used=used_cands,
            notes=notes,
        )

    if has_measures and has_structure_nuance:
        status, level, correctness = "SATISFIED", "JUSTIFY", "CORRECT"
    elif has_measures or (re.search(r"중요도", full) and re.search(r"신뢰도.{0,18}(?:영향|민감|기여|우선|plc)", full)):
        status = "PARTIAL"
        if has_importance_applied:
            level, correctness = "APPLY", "CORRECT"
        elif has_importance_concept_explained or _has_explanatory_line(lines, span_pat):
            level, correctness = "EXPLAIN", "CORRECT"
        else:
            level, correctness = "MENTION", "UNVERIFIED"
    elif has_importance_concept_explained:
        status, level, correctness = "PARTIAL", "EXPLAIN", "CORRECT"
    elif has_importance_mention:
        status, level, correctness = "PARTIAL", "MENTION", "UNVERIFIED"
        notes.append("저신뢰도 부품 또는 중요도 관련 표현을 탐지했으나 정량 지표·구조 해석이 부족하여 PARTIAL(MENTION)")
    else:
        return _build_detail(
            status="MISSING",
            spans=[],
            evidence_level="NONE",
            concept_detected=False,
            technical_correctness="NOT_APPLICABLE",
            detected_terms=[],
            sub_evidence=sub_evidence,
            asr_candidates_used=[],
            notes=notes,
        )

    status, level = _apply_asr_only_mention_cap(status, level, spans, lines, used_cands, notes)
    return _build_detail(
        status=status,
        spans=spans,
        evidence_level=level,
        concept_detected=True,
        technical_correctness=correctness,
        detected_terms=detected_terms,
        sub_evidence=sub_evidence,
        asr_candidates_used=used_cands,
        notes=notes,
    )


def _eval_rir_05_detail(
    answer_text: str,
    lines: list[tuple[int, int, str, str, list[dict[str, Any]]]],
    full: str,
    audit: dict[str, Any],
) -> dict[str, Any]:
    wrong_pat = re.compile(
        r"(?:고장\s*영향|ccf|비용|구조)(?:을|를)?\s*고려하지\s*않고.{0,22}신뢰도\s*(?:수치)?만(?:으로)?\s*(?:개선\s*)?우선순위를\s*(?:확정|결정)|"
        r"단순\s*신뢰도\s*수치\s*하나만(?:으로)?\s*(?:개선\s*)?우선순위가\s*(?:무조건|항상)\s*확정"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat, extra_guard=_SERIES_ONLY_EXAMPLE)

    has_priority = bool(
        re.search(r"개선\s*우선순위|우선\s*(?:개선|검토)|우선순위", full)
        and re.search(r"고장\s*영향|심각도|안전|설비\s*정지", full)
        and re.search(r"비용|경제성|개선\s*가능|정비|공간|유지보수", full)
        and re.search(r"ccf|공통원인고장|중요도\s*지표|시스템\s*구성|rbd", full)
    )
    has_priority_partial = bool(
        re.search(r"우선순위|우선\s*(?:개선|검토)", full)
        and re.search(r"영향|비용|ccf|구조|중요도|운전\s*조건|개선\s*가능", full)
    )
    has_cost_backup_cue = bool(
        re.search(
            r"(?:비용|예산|경제성).{0,40}(?:백업|예비|중복|이중화|개선|신뢰도|부품|정비|운전)|"
            r"(?:백업|예비|중복|개선|신뢰도|신뢰도\s*높은\s*부품).{0,40}(?:비용|예산|경제성)",
            full,
        )
    )
    has_priority_explained = _has_explanatory_line(
        lines,
        re.compile(r"(?:우선순위|우선\s*개선|우선\s*검토).{0,40}(?:고장\s*영향|심각도|비용|예산|운전\s*조건|개선\s*가능|구조|ccf)"),
    )

    span_pat = re.compile(r"우선순위|우선\s*(?:개선|검토)|고장\s*영향|심각도|비용|예산|백업(?:\s*부품|\s*필요)?|유지보수|운전\s*조건")
    spans = wrong_spans or _collect_spans(lines, span_pat)
    detected_terms = _collect_detected_terms(
        full,
        [
            ("개선 우선순위", re.compile(r"개선\s*우선순위|우선순위|우선\s*(?:개선|검토)")),
            ("고장 영향/심각도", re.compile(r"고장\s*영향|심각도")),
            ("비용·예산/백업·정비 제약", re.compile(r"비용|예산|경제성|백업(?:\s*부품|\s*필요)?|유지보수")),
        ],
    )
    used_cands = _asr_candidates_for_spans(spans, audit)
    notes: list[str] = []

    sub_evidence = [
        {
            "id": "priority_failure_impact_structure",
            "label": "고장 영향·시스템 구조 기반 우선순위",
            "detected": bool(re.search(r"우선순위|우선\s*(?:개선|검토)", full) and re.search(r"고장\s*영향|심각도|구조|rbd", full)),
            "level": "APPLY" if has_priority else ("EXPLAIN" if has_priority_explained else ("MENTION" if re.search(r"우선순위", full) else "NONE")),
            "spans": _collect_spans(lines, re.compile(r"우선순위|고장\s*영향|심각도"), limit=2),
        },
        {
            "id": "priority_feasibility_cost_ops",
            "label": "개선 가능성·비용 및 운전 조건 반영",
            "detected": bool(re.search(r"비용|경제성|개선\s*가능|운전\s*조건|백업\s*부품", full)),
            "level": "APPLY" if has_priority else ("MENTION" if has_cost_backup_cue else "NONE"),
            "spans": _collect_spans(lines, re.compile(r"비용|경제성|개선\s*가능|운전\s*조건|백업\s*부품"), limit=2),
        },
    ]

    if wrong_spans:
        return _build_detail(
            status="WRONG",
            spans=wrong_spans,
            evidence_level="EXPLAIN",
            concept_detected=True,
            technical_correctness="INCORRECT",
            detected_terms=detected_terms or ["우선순위 기준 오류"],
            sub_evidence=sub_evidence,
            asr_candidates_used=used_cands,
            notes=notes,
        )

    if has_priority:
        status, level, correctness = "SATISFIED", "JUSTIFY", "CORRECT"
    elif has_priority_partial:
        status = "PARTIAL"
        level = "EXPLAIN" if has_priority_explained else "MENTION"
        correctness = "CORRECT" if level == "EXPLAIN" else "UNVERIFIED"
    elif has_cost_backup_cue or re.search(r"개선\s*우선순위|우선순위", full):
        status, level, correctness = "PARTIAL", "MENTION", "UNVERIFIED"
        if has_cost_backup_cue:
            notes.append("비용·백업 부품 제약 언급을 RIR-05 부분 근거로 회수(종합 우선순위 판단 미흡으로 PARTIAL)")
    else:
        return _build_detail(
            status="MISSING",
            spans=[],
            evidence_level="NONE",
            concept_detected=False,
            technical_correctness="NOT_APPLICABLE",
            detected_terms=[],
            sub_evidence=sub_evidence,
            asr_candidates_used=[],
            notes=notes,
        )

    status, level = _apply_asr_only_mention_cap(status, level, spans, lines, used_cands, notes)
    return _build_detail(
        status=status,
        spans=spans,
        evidence_level=level,
        concept_detected=True,
        technical_correctness=correctness,
        detected_terms=detected_terms,
        sub_evidence=sub_evidence,
        asr_candidates_used=used_cands,
        notes=notes,
    )


def _eval_rir_06_detail(
    answer_text: str,
    lines: list[tuple[int, int, str, str, list[dict[str, Any]]]],
    full: str,
    audit: dict[str, Any],
) -> dict[str, Any]:
    wrong_pat = re.compile(
        r"(?:1oo2|2oo2|2oo3).{0,20}(?:구조|방식)?(?:가|는|은)\s*(?:(?:조건과\s*무관하게|모든\s*경우(?:에)?|언제나|항상|무조건)\s*)+(?:더\s*)?(?:최선|최적|우수|유리)|"
        r"(?:1oo2.{0,16}2oo3보다|2oo3.{0,16}1oo2보다).{0,20}(?:모든\s*경우(?:에)?|조건과\s*무관하게|언제나|항상|무조건)\s*(?:더\s*)?(?:우수|최선|최적|유리)|"
        r"1oo2.{0,22}2oo2보다.{0,18}(?:불필요\s*트립|오동작\s*트립|spurious\s*trip)(?:이|을|를)?\s*(?:더\s*적|줄이|감소)|"
        r"2oo2.{0,22}1oo2보다.{0,18}(?:안전성|안전측|위험고장\s*억제)(?:이|가)?\s*(?:더\s*높|더\s*우수|유리)|"
        r"1oo2.{0,22}2oo3보다.{0,22}(?:불필요(?:한)?\s*트립|오동작\s*트립|spurious\s*trip)(?:이|을|를)?\s*(?:더\s*적|적고|줄이|감소|낮)|"
        r"1oo2.{0,22}2oo3보다.{0,18}가용성(?:이|은|을)?\s*(?:더\s*높|우수|유리)|"
        r"2oo3.{0,22}1oo2보다.{0,22}(?:불필요(?:한)?\s*트립|오동작\s*트립|spurious\s*trip)(?:이|을|를)?\s*(?:더\s*많|증가|높)|"
        r"2oo3.{0,22}1oo2보다.{0,18}가용성(?:이|은|을)?\s*(?:더\s*낮|불리|떨어)|"
        r"2oo3.{0,22}1oo2보다.{0,22}(?:비용(?:이|은)?\s*(?:더\s*적|저렴|낮)|(?:구성|구조)(?:이|가)?\s*(?:더\s*단순|간단))|"
        r"1oo2.{0,20}(?:2개\s*모두|두\s*개\s*모두|둘\s*다)\s*(?:동작|일치|작동)(?:해야|하여야)\s*(?:동작|트립|성공)|"
        r"2oo3.{0,20}(?:1개만|하나만|단일\s*채널만)\s*(?:동작|작동)(?:해도|하면)\s*(?:트립|성공)|"
        r"2oo3.{0,20}(?:3개\s*모두|세\s*개\s*모두)\s*(?:동작|일치|작동)(?:해야|하여야)\s*(?:트립|성공)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)

    has_rationale_flow = bool(
        re.search(r"중복\s*설계|이중화|voting|보팅", full)
        and re.search(r"근거|중요도\s*분석|중요\s*부품|weak\s*link|취약|단일\s*고장|spof", full)
        and re.search(r"능동\s*병렬|대기\s*중복|standby|1oo2|2oo2|2oo3|k[\s-]*out[\s-]*of[\s-]*n", full)
    )
    has_tradeoff = bool(
        re.search(r"안전성|fail[\s-]*safe|안전측|위험\s*고장", full)
        and re.search(r"가용성|spurious\s*trip|불필요(?:한)?\s*트립|오동작\s*트립", full)
        and re.search(r"상충|trade[\s-]*off|균형|허용도|선정|비교", full)
    )
    has_redundancy_mention = bool(
        re.search(
            r"중복\s*설계|이중화|삼중화|redundancy|voting|보팅|"
            r"1oo2|2oo2|2oo3|1oo3|k[\s-]*out[\s-]*of[\s-]*n|능동\s*병렬|대기\s*중복|standby",
            full,
        )
    )
    has_general_pe_target_apply = bool(
        re.search(
            r"(?:부품\s*)?중요도\s*분석.{0,80}(?:중요\s*부품|취약\s*(?:부품|구성품|요소)|weak\s*link|단일\s*고장점|spof).{0,24}(?:선정|도출|식별)",
            full,
        )
        and re.search(
            r"(?:선정(?:된)?\s*(?:중요\s*부품|취약\s*부품|weak\s*link|대상)|해당\s*(?:중요\s*부품|부품|구성품)).{0,55}"
            r"(?:중복\s*설계|이중화|고신뢰도\s*부품|예방\s*보전|redundancy|voting)",
            full,
        )
    )
    has_target_selection_apply = (
        _has_explanatory_line(
            lines,
            re.compile(
                r"(?:시스템\s*신뢰도|중요도\s*분석|취약|단일\s*고장|spof|영향이\s*크).{0,36}(?:중복|이중화|삼중화|voting|1oo2|2oo3).{0,18}(?:선정|적용|도입|결정)"
            ),
        )
        or has_general_pe_target_apply
    )
    has_structure_explained = _has_explanatory_line(
        lines,
        re.compile(
            r"(?:두\s*경로|병렬|1oo2|2oo2|2oo3|voting|보팅|중복\s*설계|이중화|standby|대기\s*중복).{0,42}"
            r"(?:기능(?:이|을)?\s*유지|안전성|가용성|위험\s*고장|불필요(?:한)?\s*트립|오동작|상충|trade[\s-]*off|일치하면|수행하면|동작하며|비교)"
        ),
    )

    span_pat = re.compile(
        r"중복\s*설계|이중화|삼중화|redundancy|근거|능동\s*병렬|대기\s*중복|standby|1oo2|2oo2|2oo3|1oo3|k[\s-]*out[\s-]*of[\s-]*n|voting|보팅|상충|trade[\s-]*off|spurious\s*trip|불필요.{0,4}트립|위험\s*고장|안전\s*고장|중복\s*대상"
    )
    spans = wrong_spans or _collect_spans(lines, span_pat)
    detected_terms = _collect_detected_terms(
        full,
        [
            ("중복설계/Redundancy", re.compile(r"중복\s*설계|이중화|삼중화|redundancy")),
            ("Voting/k-out-of-n", re.compile(r"voting|보팅|k[\s-]*out[\s-]*of[\s-]*n")),
            ("1oo2/2oo2/2oo3", re.compile(r"1oo2|2oo2|2oo3|1oo3")),
            ("위험/안전 고장·트레이드오프", re.compile(r"위험\s*고장|안전\s*고장|가용성|spurious\s*trip|불필요.{0,4}트립")),
        ],
    )
    used_cands = _asr_candidates_for_spans(spans, audit)
    notes: list[str] = []
    if used_cands:
        notes.append("음성인식/표기 변형 후보를 원문 구간과 함께 RIR-06 근거로 활용(단독 SATISFIED 제한)")

    sub_evidence = [
        {
            "id": "redundancy_target_selection",
            "label": "중복설계 대상 선정 (중요도 분석 결과와 개선 필요성 연결)",
            "detected": bool(has_target_selection_apply or has_rationale_flow),
            "level": "APPLY" if (has_target_selection_apply or has_rationale_flow) else "NONE",
            "spans": _collect_spans(lines, re.compile(r"중복\s*대상|중요도\s*분석.{0,28}중복|영향이\s*크.{0,24}중복|단일\s*고장|spof|중요\s*부품.{0,16}선정|선정(?:된)?\s*중요\s*부품"), limit=2),
        },
        {
            "id": "redundancy_architecture_selection",
            "label": "중복 구조 선정 (직렬 취약점·병렬·Voting·성공 조건)",
            "detected": bool(has_redundancy_mention),
            "level": "JUSTIFY" if (has_rationale_flow and has_tradeoff) else ("EXPLAIN" if has_structure_explained else ("MENTION" if has_redundancy_mention else "NONE")),
            "spans": _collect_spans(lines, re.compile(r"1oo2|2oo2|2oo3|k[\s-]*out[\s-]*of[\s-]*n|voting|보팅|redundancy|중복\s*설계"), limit=2),
        },
    ]

    if wrong_spans:
        return _build_detail(
            status="WRONG",
            spans=wrong_spans,
            evidence_level="EXPLAIN",
            concept_detected=True,
            technical_correctness="INCORRECT",
            detected_terms=detected_terms or ["Voting 비교 오류"],
            sub_evidence=sub_evidence,
            asr_candidates_used=used_cands,
            notes=notes,
        )

    if has_rationale_flow and has_tradeoff:
        status, level, correctness = "SATISFIED", "JUSTIFY", "CORRECT"
    elif has_rationale_flow or has_tradeoff:
        status = "PARTIAL"
        level = "APPLY" if (has_target_selection_apply or has_rationale_flow) else "EXPLAIN"
        correctness = "CORRECT"
    elif has_target_selection_apply:
        status, level, correctness = "PARTIAL", "APPLY", "CORRECT"
    elif has_structure_explained:
        status, level, correctness = "PARTIAL", "EXPLAIN", "CORRECT"
    elif has_redundancy_mention:
        status, level, correctness = "PARTIAL", "MENTION", "UNVERIFIED"
        notes.append("Voting/Redundancy 용어는 탐지되었으나 구조 동작·상충·적용 근거가 부족하여 PARTIAL(MENTION)")
    else:
        return _build_detail(
            status="MISSING",
            spans=[],
            evidence_level="NONE",
            concept_detected=False,
            technical_correctness="NOT_APPLICABLE",
            detected_terms=[],
            sub_evidence=sub_evidence,
            asr_candidates_used=[],
            notes=notes,
        )

    status, level = _apply_asr_only_mention_cap(status, level, spans, lines, used_cands, notes)
    return _build_detail(
        status=status,
        spans=spans,
        evidence_level=level,
        concept_detected=True,
        technical_correctness=correctness,
        detected_terms=detected_terms,
        sub_evidence=sub_evidence,
        asr_candidates_used=used_cands,
        notes=notes,
    )


def _eval_rir_07_detail(
    answer_text: str,
    lines: list[tuple[int, int, str, str, list[dict[str, Any]]]],
    full: str,
    audit: dict[str, Any],
) -> dict[str, Any]:
    wrong_pat = re.compile(
        r"(?:중복\s*설계|이중화|voting|보팅|1oo2|2oo3).{0,32}"
        r"(?:만으로.{0,24}(?:시스템\s*신뢰도|신뢰도|가용도|sil).{0,16}(?:자동\s*)?(?:보장|만족|달성|입증)|"
        r"(?:적용|구성)하면.{0,24}(?:시스템\s*신뢰도|신뢰도|가용도|sil).{0,16}자동\s*(?:보장|만족|달성|입증))|"
        r"이중화(?:를)?\s*적용하면\s*공통원인고장.{0,12}(?:무시|걱정\s*없|발생하지\s*않)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)

    has_ccf_spof_limits = bool(
        re.search(r"ccf|공통원인고장|독립성\s*가정|같은\s*원인", full)
        and re.search(
            r"절체\s*스위치|보팅\s*로직|공통\s*전원.{0,14}(?:분리|제거|회피)|"
            r"물리적?\s*분리|다양성|diversity|독립\s*(?:전원|배관|정비|교정)|전원.{0,8}신호.{0,8}분리|"
            r"전원\s*이중화|ring\s*bus|다양한\s*물리\s*법칙",
            full,
        )
    )
    has_verification = bool(
        re.search(r"진단|diagnostic|self\s*diagnos|proof[\s-]*test|\bpst\b|숨겨진\s*고장|기능\s*시험|정기\s*시험|시험.{0,6}정비|고장\s*이력|피드백", full)
        and re.search(r"검증|보장(?:하|되)지\s*않|제한|한계|종합", full)
    )
    has_ccf_or_verify_mention = bool(
        re.search(
            r"\bccf\b|공통원인고장|독립성|절체\s*스위치|다양성|diversity|proof[\s-]*test|\bpst\b|기능\s*시험|진단\s*커버리지|self\s*diagnos",
            full,
        )
    )
    has_ccf_explained = _has_explanatory_line(
        lines,
        re.compile(
            r"(?:ccf|공통원인고장|공통\s*원인).{0,32}(?:동시\s*고장|동시에\s*고장|독립성|한계|제한|저하|발생)|"
            r"동시\s*고장.{0,24}(?:ccf|공통원인고장)"
        ),
    )
    has_mitigation_or_test_applied = _has_explanatory_line(
        lines,
        re.compile(
            r"(?:전원|신호|배관|경로|물리적?).{0,14}분리|"
            r"(?:다양성|diversity).{0,16}(?:적용|확보|저감)|"
            r"(?:정기\s*(?:기능\s*)?시험|proof[\s-]*test|\bpst\b|진단|self\s*diagnos).{0,20}(?:검증|수행|적용|유지|시행|필요)|"
            r"(?:전원\s*이중화|ring\s*bus|다양한\s*물리\s*법칙)"
        ),
    )
    has_ccf_test_justified = _has_explanatory_line(
        lines,
        re.compile(
            r"(?:ccf|공통원인고장).{0,36}(?:시험|정비|proof[\s-]*test|진단).{0,24}(?:효과|신뢰도|한계).{0,12}검증"
        ),
    )

    span_pat = re.compile(
        r"\bccf\b|공통원인고장|공통\s*원인|독립성|절체\s*스위치|물리적?\s*분리|전원.{0,8}신호.{0,8}분리|전원\s*이중화|ring\s*bus|다양한\s*물리\s*법칙|다양성|diversity|proof[\s-]*test|\bpst\b|self\s*diagnos|숨겨진\s*고장|기능\s*시험|종합\s*검증|효과.{0,6}검증"
    )
    spans = wrong_spans or _collect_spans(lines, span_pat)
    detected_terms = _collect_detected_terms(
        full,
        [
            ("CCF/공통원인고장", re.compile(r"\bccf\b|공통원인고장|공통\s*원인|같은\s*원인")),
            ("독립성/분리/다양성", re.compile(r"독립성|물리적?\s*분리|전원.{0,8}신호.{0,8}분리|전원\s*이중화|ring\s*bus|다양한\s*물리\s*법칙|다양성|diversity")),
            ("절체/보팅 SPOF", re.compile(r"절체\s*스위치|보팅\s*로직")),
            ("진단·시험·정비 검증", re.compile(r"proof[\s-]*test|\bpst\b|self\s*diagnos|숨겨진\s*고장|기능\s*시험|정기\s*시험|진단|시험.{0,6}정비|검증")),
        ],
    )
    used_cands = _asr_candidates_for_spans(spans, audit)
    notes: list[str] = []

    sub_evidence = [
        {
            "id": "redundancy_ccf_independence",
            "label": "CCF·독립성 한계 및 분리·다양성 대책",
            "detected": bool(has_ccf_spof_limits or re.search(r"\bccf\b|공통원인고장|독립성", full)),
            "level": "APPLY" if (has_ccf_spof_limits or has_mitigation_or_test_applied) else ("EXPLAIN" if has_ccf_explained else ("MENTION" if re.search(r"\bccf\b|공통원인고장|독립성", full) else "NONE")),
            "spans": _collect_spans(lines, re.compile(r"\bccf\b|공통원인고장|독립성|분리|다양성"), limit=2),
        },
        {
            "id": "redundancy_test_maintenance_verify",
            "label": "시험·정비·진단 기반 중복 효과 검증",
            "detected": bool(has_verification or has_ccf_test_justified or re.search(r"proof[\s-]*test|기능\s*시험|시험.{0,6}정비", full)),
            "level": "JUSTIFY" if ((has_ccf_spof_limits and has_verification) or has_ccf_test_justified) else ("APPLY" if has_verification else "NONE"),
            "spans": _collect_spans(lines, re.compile(r"proof[\s-]*test|기능\s*시험|시험.{0,6}정비|진단|검증"), limit=2),
        },
    ]

    if wrong_spans:
        return _build_detail(
            status="WRONG",
            spans=wrong_spans,
            evidence_level="EXPLAIN",
            concept_detected=True,
            technical_correctness="INCORRECT",
            detected_terms=detected_terms or ["중복 한계 무시 오류"],
            sub_evidence=sub_evidence,
            asr_candidates_used=used_cands,
            notes=notes,
        )

    if (has_ccf_spof_limits and has_verification) or has_ccf_test_justified:
        status, level, correctness = "SATISFIED", "JUSTIFY", "CORRECT"
    elif has_ccf_spof_limits or has_verification:
        status = "PARTIAL"
        level = "APPLY" if (has_mitigation_or_test_applied or has_ccf_spof_limits or has_verification) else "EXPLAIN"
        correctness = "CORRECT"
    elif has_mitigation_or_test_applied:
        status, level, correctness = "PARTIAL", "APPLY", "CORRECT"
    elif has_ccf_explained:
        status, level, correctness = "PARTIAL", "EXPLAIN", "CORRECT"
    elif has_ccf_or_verify_mention:
        status, level, correctness = "PARTIAL", "MENTION", "UNVERIFIED"
        notes.append("CCF 등 관련 용어가 확인되었으나 분리·다양성·시험 검증 근거가 부족하여 PARTIAL(MENTION)")
    else:
        return _build_detail(
            status="MISSING",
            spans=[],
            evidence_level="NONE",
            concept_detected=False,
            technical_correctness="NOT_APPLICABLE",
            detected_terms=[],
            sub_evidence=sub_evidence,
            asr_candidates_used=[],
            notes=notes,
        )

    status, level = _apply_asr_only_mention_cap(status, level, spans, lines, used_cands, notes)
    return _build_detail(
        status=status,
        spans=spans,
        evidence_level=level,
        concept_detected=True,
        technical_correctness=correctness,
        detected_terms=detected_terms,
        sub_evidence=sub_evidence,
        asr_candidates_used=used_cands,
        notes=notes,
    )


_DETAIL_EVALUATORS = {
    "rir_01_rbd_success_logic_and_construction_procedure": _eval_rir_01_detail,
    "rir_02_rbd_vs_fta_fmea_role_and_direction": _eval_rir_02_detail,
    "rir_03_function_mode_cause_effect_separation": _eval_rir_03_detail,
    "rir_04_component_importance_measures_and_metrics": _eval_rir_04_detail,
    "rir_05_improvement_priority_holistic_criteria": _eval_rir_05_detail,
    "rir_06_evidence_based_redundancy_and_voting_selection": _eval_rir_06_detail,
    "rir_07_redundancy_limits_ccf_and_verification_boundary": _eval_rir_07_detail,
}


def evaluate_rir_anchor_detailed(
    anchor_id: str,
    answer_text: str,
    *,
    asr_audit: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Evaluate one RIR anchor with 4-level depth, sub-evidence, and ASR audit."""
    evaluator = _DETAIL_EVALUATORS.get(anchor_id)
    if evaluator is None:
        raise KeyError(f"Unknown RIR anchor_id: {anchor_id}")
    audit = asr_audit or extract_asr_normalization_candidates(
        answer_text,
        topic_id=RBD_IMPORTANCE_REDUNDANCY_TOPIC_ID,
    )
    lines = build_candidate_normalized_lines(answer_text, audit)
    full = " ".join(norm for _, _, _, norm, _ in lines)
    return evaluator(answer_text, lines, full, audit)


def evaluate_rir_01_rbd_success_logic_and_construction_procedure(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """RIR-01: RBD is a success-logic diagram and follows boundary -> block -> topology -> calc/verify; flags RIR-E001."""
    detail = evaluate_rir_anchor_detailed(
        "rir_01_rbd_success_logic_and_construction_procedure", answer_text,
    )
    return detail["status"], detail["spans"]


def evaluate_rir_02_rbd_vs_fta_fmea_role_and_direction(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """RIR-02: Distinguish starting questions & directions of FMEA, FTA, RBD, Importance; flags RIR-E001/RIR-E002."""
    detail = evaluate_rir_anchor_detailed(
        "rir_02_rbd_vs_fta_fmea_role_and_direction", answer_text,
    )
    return detail["status"], detail["spans"]


def evaluate_rir_03_function_mode_cause_effect_separation(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """RIR-03: Separate Function, Signal format (4-20 mA), Failure Mode, Cause, Local/System Effect; flags RIR-E003."""
    detail = evaluate_rir_anchor_detailed(
        "rir_03_function_mode_cause_effect_separation", answer_text,
    )
    return detail["status"], detail["spans"]


def evaluate_rir_04_component_importance_measures_and_metrics(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """RIR-04: Quantitative importance measures (Birnbaum, Criticality, FV, RAW/RRW) & series vs complex RBD; flags RIR-E004."""
    detail = evaluate_rir_anchor_detailed(
        "rir_04_component_importance_measures_and_metrics", answer_text,
    )
    return detail["status"], detail["spans"]


def evaluate_rir_05_improvement_priority_holistic_criteria(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """RIR-05: Holistic improvement priority (RBD structure, impact severity, importance metrics, CCF, cost); flags RIR-E004."""
    detail = evaluate_rir_anchor_detailed(
        "rir_05_improvement_priority_holistic_criteria", answer_text,
    )
    return detail["status"], detail["spans"]


def evaluate_rir_06_evidence_based_redundancy_and_voting_selection(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """RIR-06: Why -> What -> How redundancy rationale & active/standby/voting safety-vs-availability tradeoffs; flags RIR-E005."""
    detail = evaluate_rir_anchor_detailed(
        "rir_06_evidence_based_redundancy_and_voting_selection", answer_text,
    )
    return detail["status"], detail["spans"]


def evaluate_rir_07_redundancy_limits_ccf_and_verification_boundary(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """RIR-07: Independence assumption limits (CCF, switch/voter SPOF) & diagnostic/proof-test verification boundary; flags RIR-E006."""
    detail = evaluate_rir_anchor_detailed(
        "rir_07_redundancy_limits_ccf_and_verification_boundary", answer_text,
    )
    return detail["status"], detail["spans"]


_UNASKED_FMEA_FTA_EXCLUSIONS: tuple[str, ...] = (
    "rir_01_rbd_success_logic_and_construction_procedure",
    "rir_02_rbd_vs_fta_fmea_role_and_direction",
    "rir_03_function_mode_cause_effect_separation",
)
_FOCUSED_IMPORTANCE_IMPROVEMENT_ANCHORS: frozenset[str] = frozenset({
    "rir_04_component_importance_measures_and_metrics",
    "rir_05_improvement_priority_holistic_criteria",
    "rir_06_evidence_based_redundancy_and_voting_selection",
    "rir_07_redundancy_limits_ccf_and_verification_boundary",
})


def select_rbd_importance_redundancy_scope(
    topic_id: str,
    question_text: str,
) -> tuple[set[str], dict[str, Any]] | None:
    """Exclude unrequested RBD/FMEA/FTA anchors when the question asks only for importance analysis & improvement."""
    if topic_id != RBD_IMPORTANCE_REDUNDANCY_TOPIC_ID:
        return None
    norm = _norm(question_text)
    if not norm:
        return None
    asks_importance = bool(
        re.search(r"부품\s*(?:신뢰도\s*)?중요도|구성품\s*중요도|중요도\s*분석|component\s*importance", norm)
    )
    asks_improvement = bool(
        re.search(r"신뢰도\s*개선|개선\s*방안|중복\s*설계|중복설계|결과.{0,12}활용|향상", norm)
    )
    asks_rbd_explicit = bool(
        re.search(r"\brbd\b|신뢰성\s*블[록럭]도|reliability\s*block\s*diagram", norm)
    )
    asks_fmea_fta_or_hierarchy = bool(
        re.search(
            r"\bfmea\b|\bfta\b|결함수|역할|차이|비교|고장\s*형태|고장\s*원인|국부\s*영향|시스템\s*영향|4\s*[~–-]\s*20\s*ma",
            norm,
        )
    )
    if asks_importance and asks_improvement and not asks_rbd_explicit and not asks_fmea_fta_or_hierarchy:
        return set(_FOCUSED_IMPORTANCE_IMPROVEMENT_ANCHORS), {
            "mode": "explicit_question_contract",
            "reason": "rbd_importance_improvement_focused_scope",
            "selected_anchor_count": len(_FOCUSED_IMPORTANCE_IMPROVEMENT_ANCHORS),
            "excluded_unrequested_anchors": list(_UNASKED_FMEA_FTA_EXCLUSIONS),
            "bonus_only_anchors": list(_UNASKED_FMEA_FTA_EXCLUSIONS),
        }
    return None


_PERIPHERAL_OFF_PROMPT_PAT = re.compile(
    r"bathtub|bath\s*tub|욕조\s*곡선|초기\s*(?:고장|진중)|노후.{0,12}교체|"
    r"\bcbm\b|\btbm\b|상태\s*기반\s*정비|시간\s*기반\s*정비|"
    r"self\s*diagnos|자가\s*진단|통신이\s*되는|maker\s*제공|경험적\s*획득|"
    r"\bpst\b|숨겨진\s*고장"
)
_CORE_VERIFICATION_BRIDGE_PAT = re.compile(
    r"\bccf\b|공통원인고장|중복\s*효과|독립성|효과.{0,8}검증|신뢰도.{0,8}검증"
)


def evaluate_rir_08_question_alignment(
    question_text: str,
    answer_text: str,
    *,
    asr_audit: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """RIR-08: Measure direct question alignment vs. peripheral knowledge-centric drift."""
    audit = asr_audit or extract_asr_normalization_candidates(
        answer_text,
        topic_id=RBD_IMPORTANCE_REDUNDANCY_TOPIC_ID,
    )
    lines = build_candidate_normalized_lines(answer_text, audit)
    full = " ".join(norm for _, _, _, norm, _ in lines)
    q_norm = _norm(question_text)

    asks_rbd = bool(re.search(r"\brbd\b|신뢰성\s*블[록럭]도", q_norm))
    demand_specs: list[tuple[str, str, re.Pattern[str], re.Pattern[str]]] = [
        (
            "importance_analysis",
            "부품 중요도 분석",
            re.compile(r"중요도"),
            re.compile(r"부품.{0,8}중요도|중요도\s*(?:분석|지표|평가)|birnbaum|criticality|fussell[\s-]*vesely|\braw\b|\brrw\b|cut\s*set|weak\s*link"),
        ),
        (
            "necessity_purpose",
            "중요도 분석 필요성·목적",
            re.compile(r"필요성|목적|이유"),
            re.compile(r"필요성|목적|찾기\s*위함|경제적|정량적|취약.{0,12}(?:식별|도출|찾)|단일\s*고장점|spof"),
        ),
        (
            "result_utilization_priority",
            "분석 결과 활용·우선순위 결정",
            re.compile(r"결과.{0,12}활용|선정|우선순위"),
            re.compile(
                r"우선순위|분석\s*결과|결과.{0,12}(?:활용|기반)|"
                r"중요도.{0,24}(?:기반|따라|근거).{0,24}(?:선정|우선|중복)|직렬\s*단일고장점|"
                r"중요\s*부품.{0,16}선정|선정(?:된)?\s*(?:중요\s*부품|취약\s*부품|weak\s*link)|"
                r"고신뢰도\s*부품\s*적용|예방\s*보전"
            ),
        ),
        (
            "improvement_redundancy",
            "신뢰도 개선·중복설계 적용방안",
            re.compile(r"개선\s*방안|신뢰도\s*개선|중복\s*설계|중복설계|향상"),
            re.compile(r"개선\s*방안|신뢰도\s*(?:개선|향상)|중복\s*설계|고신뢰도\s*부품|예방\s*보전|redundancy|voting|1oo2|2oo3|k[\s-]*out[\s-]*of[\s-]*n|ccf"),
        ),
        (
            "rbd_procedure",
            "RBD 작성 절차",
            re.compile(r"\brbd\b|신뢰성\s*블[록럭]도"),
            re.compile(r"rbd|신뢰성\s*블록도|성공\s*경로|블록\s*분할|직렬|병렬"),
        ),
    ]

    active_demands = [spec for spec in demand_specs if spec[2].search(q_norm)]
    if not active_demands:
        active_demands = demand_specs[:4]

    covered_demands: list[str] = []
    missing_demands: list[str] = []
    for key, _, _, answer_pat in active_demands:
        if answer_pat.search(full):
            covered_demands.append(key)
        else:
            missing_demands.append(key)

    demand_coverage_ratio = len(covered_demands) / len(active_demands) if active_demands else 0.0

    core_chars = 0
    peripheral_chars = 0
    supporting_chars = 0
    total_chars = 0
    core_spans: list[dict[str, int]] = []
    peripheral_topics: list[str] = []

    peripheral_labels = [
        ("욕조 곡선(Bathtub)", re.compile(r"bathtub|bath\s*tub|욕조\s*곡선|노후.{0,12}교체")),
        ("CBM/TBM 정비", re.compile(r"\bcbm\b|\btbm\b")),
        ("PST/Proof Test(CCF 미연결)", re.compile(r"\bpst\b|proof\s*test|숨겨진\s*고장")),
        ("자가진단/통신 일반론", re.compile(r"self\s*diagnos|통신이\s*되는")),
        ("메이커·경험 데이터 일반론", re.compile(r"maker\s*제공|경험적\s*획득")),
    ]

    for start, end, raw, norm, _ in lines:
        if _SHORT_HEADING_PAT.match(raw):
            continue
        length = len(norm)
        if length < 4:
            continue
        total_chars += length
        is_peripheral_cue = bool(_PERIPHERAL_OFF_PROMPT_PAT.search(norm)) and not (
            _CORE_VERIFICATION_BRIDGE_PAT.search(norm)
        )
        # Pure RBD structure formulas when the question did not ask for RBD construction
        is_unasked_rbd_theory = (
            not asks_rbd
            and bool(re.search(r"rbd|구조함수|series|parallel|직렬|병렬", norm))
            and not bool(re.search(r"중요도|weak\s*link|우선순위|중복|voting|1oo2|2oo3|spof", norm))
        )
        is_core = any(spec[3].search(norm) for spec in active_demands) and not is_peripheral_cue and not is_unasked_rbd_theory
        if is_peripheral_cue or is_unasked_rbd_theory:
            peripheral_chars += length
            for plabel, ppat in peripheral_labels:
                if ppat.search(norm) and plabel not in peripheral_topics:
                    peripheral_topics.append(plabel)
            if is_unasked_rbd_theory and "미요구 RBD 일반 수식·구조" not in peripheral_topics:
                peripheral_topics.append("미요구 RBD 일반 수식·구조")
        elif is_core:
            core_chars += length
            if len(core_spans) < 5:
                core_spans.append({"start": start, "end": end})
        else:
            supporting_chars += length

    core_volume_ratio = round(core_chars / total_chars, 4) if total_chars else 0.0
    peripheral_volume_ratio = round(peripheral_chars / total_chars, 4) if total_chars else 0.0
    supporting_volume_ratio = round(supporting_chars / total_chars, 4) if total_chars else 0.0
    knowledge_centric_drift = bool(
        total_chars > 0 and (peripheral_volume_ratio > 0.30 or core_volume_ratio < 0.40)
    )

    if demand_coverage_ratio >= 0.75 and core_volume_ratio >= 0.50 and peripheral_volume_ratio <= 0.30:
        status, level, correctness = "SATISFIED", "JUSTIFY", "CORRECT"
    elif demand_coverage_ratio >= 0.75 and core_volume_ratio >= 0.35 and not knowledge_centric_drift:
        status, level, correctness = "PARTIAL", "APPLY", "CORRECT"
    elif demand_coverage_ratio >= 0.50 and core_volume_ratio >= 0.25 and peripheral_volume_ratio <= 0.35:
        status, level, correctness = "PARTIAL", "EXPLAIN", "CORRECT"
    elif demand_coverage_ratio >= 0.25 or core_volume_ratio >= 0.15:
        status, level, correctness = "PARTIAL", "MENTION", "UNVERIFIED"
    else:
        status, level, correctness = "MISSING", "NONE", "NOT_APPLICABLE"

    notes: list[str] = []
    if knowledge_centric_drift:
        notes.append(
            f"문제 직접 요구 비중({core_volume_ratio:.0%}) 대비 주변 일반 지식 비중({peripheral_volume_ratio:.0%})이 높아 지식 나열형 편향 검출"
        )
    if missing_demands:
        notes.append("미충족 문항 요구 축: " + ", ".join(missing_demands))

    sub_evidence = [
        {
            "id": "question_demand_coverage",
            "label": "문제 요구사항 대응률",
            "detected": bool(covered_demands),
            "level": level,
            "spans": core_spans[:2],
        },
        {
            "id": "core_vs_peripheral_balance",
            "label": "핵심어 중심 분량 비율(주변 지식 과잉 억제)",
            "detected": not knowledge_centric_drift,
            "level": "JUSTIFY" if not knowledge_centric_drift else "MENTION",
            "spans": core_spans[:2],
        },
    ]

    return {
        **_build_detail(
            status=status,
            spans=core_spans,
            evidence_level=level,
            concept_detected=status != "MISSING",
            technical_correctness=correctness,
            detected_terms=covered_demands,
            sub_evidence=sub_evidence,
            asr_candidates_used=_asr_candidates_for_spans(core_spans, audit),
            notes=notes,
        ),
        "alignment_metrics": {
            "demand_coverage_ratio": round(demand_coverage_ratio, 4),
            "core_volume_ratio": core_volume_ratio,
            "peripheral_volume_ratio": peripheral_volume_ratio,
            "supporting_volume_ratio": supporting_volume_ratio,
            "covered_demands": covered_demands,
            "missing_demands": missing_demands,
            "peripheral_topics_detected": peripheral_topics,
            "knowledge_centric_drift": knowledge_centric_drift,
        },
    }


def evaluate_rir_09_analysis_to_action_linkage(
    answer_text: str,
    *,
    asr_audit: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """RIR-09: Evaluate causal chain from importance analysis -> decision rationale -> improvement action."""
    audit = asr_audit or extract_asr_normalization_candidates(
        answer_text,
        topic_id=RBD_IMPORTANCE_REDUNDANCY_TOPIC_ID,
    )
    lines = build_candidate_normalized_lines(answer_text, audit)
    full = " ".join(norm for _, _, _, norm, _ in lines)

    analysis_stage = bool(
        re.search(r"중요도|신뢰도", full)
        and re.search(
            r"birnbaum|번바움|criticality|크리티컬리티|fussell[\s-]*vesely|퍼셀[\s-]*베젤리|\braw\b|\brrw\b|"
            r"cut\s*set|최소\s*절단\s*집합|민감도|단일\s*고장점|spof",
            full,
        )
    )
    analysis_qualitative_only = bool(not analysis_stage and re.search(r"weak\s*link|취약", full))

    decision_stage = _has_explanatory_line(
        lines,
        re.compile(
            r"(?:고장\s*영향|심각도|비용|경제성|안전성|가용성|spurious\s*trip|불필요(?:한)?\s*트립|상충|trade[\s-]*off).{0,36}"
            r"(?:우선순위|선정|결정|비교|근거|기준)|"
            r"(?:우선순위|선정|결정|비교|근거|기준).{0,36}"
            r"(?:고장\s*영향|심각도|비용|경제성|안전성|가용성|spurious\s*trip|불필요(?:한)?\s*트립|상충|trade[\s-]*off)"
        ),
    )
    action_stage = bool(
        re.search(
            r"중복\s*설계|이중화|삼중화|redundancy|1oo2|2oo2|2oo3|voting|보팅|"
            r"물리적?\s*분리|다양성|전원\s*이중화|고신뢰도\s*부품|예방\s*보전|정비\s*강화",
            full,
        )
    )
    general_pe_chain = bool(
        re.search(
            r"(?:부품\s*)?중요도\s*분석.{0,80}(?:중요\s*부품|취약\s*(?:부품|구성품|요소)|weak\s*link|단일\s*고장점|spof).{0,24}(?:선정|도출|식별)",
            full,
        )
        and re.search(
            r"(?:선정(?:된)?\s*(?:중요\s*부품|취약\s*부품|weak\s*link|대상)|해당\s*(?:중요\s*부품|부품|구성품)|중요\s*부품.{0,16}(?:대하여|대상)).{0,55}"
            r"(?:중복\s*설계|이중화|고신뢰도\s*부품|예방\s*보전|redundancy|voting)",
            full,
        )
    )
    explicit_chain_link = (
        _has_explanatory_line(
            lines,
            re.compile(
                r"(?:중요도\s*분석|birnbaum|criticality|fussell[\s-]*vesely|cut\s*set|단일\s*고장점|spof|시스템\s*신뢰도.{0,12}영향이\s*크).{0,48}"
                r"(?:선정|결정|우선|따라서|이므로|근거).{0,36}"
                r"(?:중복|이중화|삼중화|voting|보팅|1oo2|2oo3|개선|분리|고신뢰도\s*부품|예방\s*보전)"
            ),
        )
        or general_pe_chain
    )

    span_pat = re.compile(
        r"(?:중요도\s*분석|birnbaum|criticality|fussell[\s-]*vesely|단일\s*고장점|spof).{0,48}(?:선정|중요\s*부품|weak\s*link|중복|이중화|voting|1oo2|2oo3)|"
        r"선정(?:된)?\s*(?:중요\s*부품|취약\s*부품|weak\s*link)|"
        r"우선순위.{0,24}(?:선정|결정|비교)|"
        r"(?:1oo2|2oo2|2oo3).{0,24}(?:상충|trade[\s-]*off|선정)"
    )
    spans = _collect_spans(lines, span_pat)
    notes: list[str] = []

    if analysis_stage and decision_stage and action_stage and explicit_chain_link:
        status, level, correctness = "SATISFIED", "JUSTIFY", "CORRECT"
    elif (analysis_stage or explicit_chain_link) and action_stage:
        status, level, correctness = "PARTIAL", "APPLY", "CORRECT"
        if not decision_stage:
            notes.append("중요도 분석과 중복 개선이 연결되었으나 다기준 의사결정(비용·영향·트레이드오프) 근거 보완 필요")
    elif decision_stage and action_stage:
        status, level, correctness = "PARTIAL", "EXPLAIN", "CORRECT"
        notes.append("의사결정 기준과 개선방안은 제시되었으나 정량 중요도 분석 결과와의 직접 연결이 부족함")
    elif analysis_stage and decision_stage:
        status, level, correctness = "PARTIAL", "MENTION", "UNVERIFIED"
    else:
        status, level, correctness = "MISSING", "NONE", "NOT_APPLICABLE"
        if action_stage and analysis_qualitative_only:
            notes.append("Weak Link 언급과 중복설계/CCF 수단은 나열되었으나 정량 중요도 분석→의사결정 근거→개선방안 연결고리가 누락됨")

    sub_evidence = [
        {
            "id": "linkage_analysis_stage",
            "label": "1단계: 정량·구조 부품 중요도 분석 결과",
            "detected": analysis_stage,
            "level": "APPLY" if analysis_stage else ("MENTION" if analysis_qualitative_only else "NONE"),
            "spans": _collect_spans(lines, re.compile(r"birnbaum|criticality|fussell|cut\s*set|spof|weak\s*link"), limit=1),
        },
        {
            "id": "linkage_decision_stage",
            "label": "2단계: 우선순위·Voting 선정 의사결정 근거",
            "detected": decision_stage,
            "level": "EXPLAIN" if decision_stage else "NONE",
            "spans": _collect_spans(lines, re.compile(r"우선순위|상충|trade[\s-]*off|선정\s*근거"), limit=1),
        },
        {
            "id": "linkage_action_stage",
            "label": "3단계: 대상별 개선·중복설계 적용 연결",
            "detected": action_stage and (explicit_chain_link or decision_stage),
            "level": "JUSTIFY" if explicit_chain_link else ("MENTION" if action_stage else "NONE"),
            "spans": _collect_spans(lines, re.compile(r"중복\s*대상|1oo2|2oo3|전원\s*이중화"), limit=1),
        },
    ]

    detected_terms = [
        label for label, flag in (
            ("정량·구조 분석", analysis_stage),
            ("의사결정 근거", decision_stage),
            ("개선·중복 수단", action_stage),
            ("분석→개선 인과 연결", explicit_chain_link),
        )
        if flag
    ]

    return {
        **_build_detail(
            status=status,
            spans=spans,
            evidence_level=level,
            concept_detected=status != "MISSING",
            technical_correctness=correctness,
            detected_terms=detected_terms,
            sub_evidence=sub_evidence,
            asr_candidates_used=_asr_candidates_for_spans(spans, audit),
            notes=notes,
        ),
        "linkage_stages": {
            "analysis_stage": analysis_stage,
            "analysis_qualitative_only": analysis_qualitative_only,
            "decision_stage": decision_stage,
            "action_stage": action_stage,
            "explicit_chain_link": explicit_chain_link,
        },
    }


def evaluate_rbd_importance_subrequirements(
    topic_id: str,
    question_text: str,
    answer_text: str,
    existing_requirement_ids: set[str],
    *,
    asr_audit: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Emit scoped RIR-08 (question alignment) and RIR-09 (analysis-to-action linkage) rows."""
    if select_rbd_importance_redundancy_scope(topic_id, question_text) is None:
        return []
    audit = asr_audit or extract_asr_normalization_candidates(
        answer_text,
        topic_id=RBD_IMPORTANCE_REDUNDANCY_TOPIC_ID,
    )
    rows: list[dict[str, Any]] = []
    specs = (
        ("rir_08_question_alignment", evaluate_rir_08_question_alignment(question_text, answer_text, asr_audit=audit)),
        ("rir_09_analysis_to_action_linkage", evaluate_rir_09_analysis_to_action_linkage(answer_text, asr_audit=audit)),
    )
    for req_id, detail in specs:
        if req_id in existing_requirement_ids:
            continue
        meta = RIR_REQUIREMENT_META[req_id]
        spans = detail["spans"]
        span = spans[0] if spans else None
        status = detail["status"]
        row: dict[str, Any] = {
            "owner_topic_id": topic_id,
            "requirement_id": req_id,
            "requirement_text": meta["accurate_fact"],
            "status": status,
            "evidence_mode": "bounded_rbd_importance_redundancy_relation",
            "importance": "important",
            "pass_required": False,
            "matched_terms": detail["detected_terms"],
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
            "evidence_level": detail["evidence_level"],
            "concept_detected": detail["concept_detected"],
            "technical_correctness": detail["technical_correctness"],
            "detected_terms": detail["detected_terms"],
            "sub_evidence": detail["sub_evidence"],
            "asr_candidates_used": detail["asr_candidates_used"],
            "evidence_recall_notes": detail["evidence_recall_notes"],
        }
        if "alignment_metrics" in detail:
            row["alignment_metrics"] = detail["alignment_metrics"]
        if "linkage_stages" in detail:
            row["linkage_stages"] = detail["linkage_stages"]
        rows.append(row)
    return rows


_PRECISION_FINDING_SPECS: tuple[tuple[str, str, re.Pattern[str], re.Pattern[str] | None, str], ...] = (
    (
        "structure_function_reliability_confusion",
        "Reliability / 구조함수 혼동",
        re.compile(
            r"구조\s*함수.{0,28}(?:고장(?:날|할|의)?\s*확률|실패\s*확률|성공\s*확률|확률(?:을|이|의)?\s*함수)|"
            r"(?:고장(?:날|할)?\s*확률|실패\s*확률).{0,20}구조\s*함수"
        ),
        None,
        "구조함수(φ(x))는 구성품 상태(0/1)를 시스템 정상/고장 상태로 나타내는 이진 논리 함수이며, 시스템 고장확률(F_s) 또는 신뢰도(R_s) 자체와 구분해야 합니다.",
    ),
    (
        "series_failure_rate_direction_confusion",
        "직렬계 고장률-신뢰도 방향 혼동",
        re.compile(r"고장(?:률|율)이\s*(?:가장\s*)?낮은\s*부품이\s*시스템.{0,18}신뢰도를\s*결정"),
        re.compile(r"병렬|parallel"),
        "직렬 구조에서 시스템 신뢰도를 제한·결정하는 취약 부품은 고장률이 낮은 부품이 아니라 고장률이 가장 높은(신뢰도가 가장 낮은) 부품입니다.",
    ),
)


def detect_rbd_technical_precision_findings(
    answer_text: str,
    *,
    asr_audit: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Detect non-fatal technical precision issues such as structure-function vs reliability confusion."""
    audit = asr_audit or extract_asr_normalization_candidates(
        answer_text,
        topic_id=RBD_IMPORTANCE_REDUNDANCY_TOPIC_ID,
    )
    lines = build_candidate_normalized_lines(answer_text, audit)
    findings: list[dict[str, Any]] = []
    for code, label, pattern, exclude_line_pat, message in _PRECISION_FINDING_SPECS:
        for start, end, raw, norm, _ in lines:
            if not pattern.search(norm):
                continue
            if _QUOTED_OR_NEGATED.search(raw) or _QUOTED_OR_NEGATED.search(norm):
                continue
            if exclude_line_pat is not None and exclude_line_pat.search(norm):
                continue
            findings.append({
                "code": code,
                "label": label,
                "severity": "caution",
                "score_effect": "none",
                "source_span": {"start": start, "end": end},
                "evidence_text": answer_text[start:end],
                "message": message,
            })
            break
    return findings
