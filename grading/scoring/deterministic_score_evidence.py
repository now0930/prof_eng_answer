"""Provider-free evidence for the non-fact technical-professional score axes."""

from __future__ import annotations

import os
import re
from typing import Any

from grading.scoring.answer_volume import estimate_ascii_answer_volume
from grading.scoring.judgment_guardrails import (
    is_bare_term_enumeration_clause,
    is_unsupported_sil_self_diagnosis_claim,
)


VERSION = "deterministic_score_evidence_v1"
MARKER = "DETERMINISTIC_SCORE_EVIDENCE_V1"
_HEADING = re.compile(r"^\s*(?:#{1,4}\s*|\d+[.)]\s*|[ⅠⅡⅢⅣⅤⅥ]+[.)]?\s*)")
_BULLET = re.compile(r"^\s*[-*•]\s*")
_LEGACY_JUDGMENT_RELATIONS = (
    (("현장", "운전", "공정", "설비", "plant", "field"), ("선정", "결정", "기준", "조건", "판단", "select")),
    (("검증", "시험", "측정", "test"), ("기준", "결과", "기록", "확인", "판정", "수용")),
    (("비용", "위험", "장점", "단점", "trade"), ("영향", "한계", "비교", "절충", "대안")),
    (("변경", "점검", "정비", "유지", "lifecycle"), ("검증", "시험", "확인", "관리", "기록")),
    (("=", "≈", "계산", "수식", "정량"), ("조건", "한계", "경계", "범위", "기준")),
)
_BOUND_DESIGN_CONSTRAINT_RELATIONS = (
    # Unit normalization and actuator/input saturation are distinct design
    # constraints. Credit only a requirement-owned span, even under the
    # historic full-answer evidence policy for older D/E cues.
    (("단위 정규화", "unit normalization", "per-unit normalization"), ("반복 조정", "재조정", "tuning")),
    (("포화 한계", "입력 포화", "actuator saturation", "input saturation"), ("반복 조정", "재조정", "tuning")),
)
_LINK_CUES = ("때문", "따라서", "반면", "그러므로", "인해", "하면", "연결")
_FULL_DEPTH_ASCII_UNITS = 1700
_HIGH_SCORE_INELIGIBLE_CEILING = 18.5
_TABLE_SEPARATOR_RE = re.compile(r"^\s*\|?(?:\s*:?-{2,}:?\s*\|)+\s*$")
_TABLE_MARKER_RE = re.compile(r"비교표|\[표\s*\d*\]|표\s*\d+\s*[.:]|\bTable\s*\d+", re.IGNORECASE)
_COMPARISON_LINE_RE = re.compile(r"^\s*(?:[-*•]|\d+[.)])\s*|\||\t|\bvs\.?\b|대비", re.IGNORECASE)
_DIAGRAM_BOX_RE = re.compile(r"[┌┐└┘├┤┬┴┼│]|─{2,}")
_DIAGRAM_FLOW_RE = re.compile(r"\[[^\]\n]{1,30}\]\s*(?:->|→|⇒)\s*\[[^\]\n]{1,30}\]")
_DIAGRAM_LABEL_RE = re.compile(
    r"블록도|구성도|계통도|파형도|등가회로도|흐름도|\[그림\s*\d*\]|그림\s*\d+\s*[.:]|\bFig\.?\s*\d+",
    re.IGNORECASE,
)
_QUANTITATIVE_PATTERNS = (
    re.compile(r"(?i)(?:THD(?:_[VI])?|TDD)\s*(?:[≤<≥>~:=]|약|이하|미만|이내)?\s*\d+(?:\.\d+)?\s*%"),
    re.compile(r"(?i)(?:dv/dt|di/dt)\s*(?:[≤<≥>~:=]|약)?\s*\d+(?:\.\d+)?"),
    re.compile(
        r"(?:투자비|비용|원가|효율|손실|감쇠|이격\s*거리|이격|거리|감소|저감|절감)"
        r".{0,18}\d+(?:\.\d+)?\s*(?:%|배|dB|mm|cm|km|m(?![A-Za-z])|원|만\s*원|억)"
    ),
    re.compile(
        r"\d+(?:\.\d+)?\s*(?:%|kHz|MHz|kV|mV|dBμV|dB|μs|us|ns|ms|mH|μH|μF|nF|pF|mm|cm|km|m(?![A-Za-z])|배|원|만\s*원|억)"
        r"\s*(?:이하|미만|이상|초과|이내|수준|감소|저감|절감|증가)"
    ),
    re.compile(
        r"(?:이하|미만|이상|초과|이내|제한|허용|기준|목표)\s*(?:[:=≤<≥>])?\s*"
        r"\d+(?:\.\d+)?\s*(?:%|kHz|MHz|kV|mV|dBμV|dB|μs|us|ns|ms|mm|cm|km|m(?![A-Za-z])|배)"
    ),
)


def _evaluate_depth_evidence(text: str) -> dict[str, Any]:
    """Detect structured table, diagram, and quantitative engineering evidence."""
    lines = text.splitlines()
    pipe_rows = sum(line.count("|") >= 2 for line in lines)
    has_table_sep = any(_TABLE_SEPARATOR_RE.match(line) for line in lines)
    has_table_marker = bool(_TABLE_MARKER_RE.search(text))
    comparison_lines = sum(bool(_COMPARISON_LINE_RE.search(line)) for line in lines)
    has_table = bool(pipe_rows >= 2 or has_table_sep or (has_table_marker and comparison_lines >= 2))

    has_diagram = bool(
        _DIAGRAM_BOX_RE.search(text)
        or _DIAGRAM_FLOW_RE.search(text)
        or _DIAGRAM_LABEL_RE.search(text)
    )

    has_quantitative_criteria = any(pattern.search(text) for pattern in _QUANTITATIVE_PATTERNS)

    items = (
        ("표/비교표", has_table),
        ("도식/블록도", has_diagram),
        ("정량 근거", has_quantitative_criteria),
    )
    present_items = [label for label, present in items if present]
    missing_items = [label for label, present in items if not present]
    return {
        "has_table": has_table,
        "has_diagram": has_diagram,
        "has_quantitative_criteria": has_quantitative_criteria,
        "evidence_count": len(present_items),
        "present_items": present_items,
        "missing_items": missing_items,
    }


def _tiered_high_score_eligibility(
    volume: dict[str, Any],
    depth_evidence: dict[str, Any],
) -> dict[str, Any]:
    ascii_count = int(volume["ascii_equivalent_count"])
    ev_count = int(depth_evidence["evidence_count"])
    if ascii_count >= _FULL_DEPTH_ASCII_UNITS:
        eligible = True
        tier = "full_depth"
        ceiling = _HIGH_SCORE_INELIGIBLE_CEILING
    elif ascii_count < 600:
        eligible = False
        tier = "short_under_1p"
        ceiling = _HIGH_SCORE_INELIGIBLE_CEILING
    elif ascii_count < 900:
        eligible = False
        if ev_count >= 2:
            tier, ceiling = "compact_1p_rich_evidence", 20.5
        elif ev_count == 1:
            tier, ceiling = "compact_1p_partial_evidence", 19.5
        else:
            tier, ceiling = "compact_1p_prose_only", _HIGH_SCORE_INELIGIBLE_CEILING
    else:
        eligible = False
        if ev_count >= 2:
            tier, ceiling = "compact_2p_rich_evidence", 21.5
        elif ev_count == 1:
            tier, ceiling = "compact_2p_partial_evidence", 20.5
        else:
            tier, ceiling = "compact_2p_prose_only", _HIGH_SCORE_INELIGIBLE_CEILING
    return {
        "eligible": eligible,
        "minimum_ascii_equivalent_count": _FULL_DEPTH_ASCII_UNITS,
        "ascii_equivalent_count": ascii_count,
        "page_equivalent": volume.get("page_equivalent"),
        "ceiling_when_ineligible": ceiling,
        "tier": tier,
        "depth_evidence": depth_evidence,
    }


def evaluate_score_evidence(
    answer_text: str,
    *,
    technical_evidence_texts: list[str] | None = None,
    keyword_explanation_evaluation: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Measure visible structure, engineering judgment and logical linkage."""
    text = str(answer_text or "")
    evidence_binding_requested = technical_evidence_texts is not None
    bound_evidence = list(dict.fromkeys(
        row.strip() for row in (technical_evidence_texts or []) if row.strip()
    ))
    # The legacy path scores the full answer whenever any positive span exists.
    # Strict binding remains a pilot until the reviewed calibration gate passes;
    # otherwise production authority would be switched to an unready policy.
    strict_binding = os.getenv("ESSAY_STRICT_EVIDENCE_BINDING") == "1"
    evidence_text = (
        "\n".join(bound_evidence) if strict_binding and evidence_binding_requested
        else text if (not evidence_binding_requested or bound_evidence) else ""
    )
    folded = evidence_text.casefold()
    lines = text.splitlines()
    heading_count = sum(bool(_HEADING.match(line)) for line in lines)
    bullet_count = sum(bool(_BULLET.match(line)) for line in lines)
    structure_score = 1.5 if text.strip() else 0.0
    if len([row for row in re.split(r"[.!?。]\s*|\n+", text) if row.strip()]) >= 2:
        structure_score += 0.5
    structure_score += 1.5 if heading_count >= 2 else 0.75 if heading_count == 1 else 0.0
    structure_score += 1.0 if bullet_count >= 3 else 0.5 if bullet_count else 0.0
    structure_score = min(3.0, structure_score)

    clauses = [row.strip().casefold() for row in re.split(r"[.!?。;\n]+", evidence_text) if row.strip()]
    bound_clauses = [
        row.strip().casefold()
        for row in re.split(r"[.!?。;\n]+", "\n".join(bound_evidence))
        if row.strip()
    ] if evidence_binding_requested else clauses
    judgment_groups = []
    for context_cues, decision_cues in _LEGACY_JUDGMENT_RELATIONS + _BOUND_DESIGN_CONSTRAINT_RELATIONS:
        candidate_clauses = (
            bound_clauses
            if (context_cues, decision_cues) in _BOUND_DESIGN_CONSTRAINT_RELATIONS
            else clauses
        )
        matched = [
            clause for clause in candidate_clauses
            if any(cue.casefold() in clause for cue in context_cues)
            and any(cue.casefold() in clause for cue in decision_cues)
            and not is_unsupported_sil_self_diagnosis_claim(clause)
            and not is_bare_term_enumeration_clause(clause)
        ]
        judgment_groups.append(matched)
    judgment_score = min(6.0, 1.25 * sum(bool(row) for row in judgment_groups))
    judgment_reason = (
        "현장 적용 방법, 적용 조건/한계, 오차 요인 또는 유지관리 판단 근거가 제시되지 않아 0점으로 평가함."
        if judgment_score == 0.0
        else f"기술적 판단 근거 {sum(bool(row) for row in judgment_groups)}개 영역이 확인됨."
    )
    linkage_matches = [
        clause for clause in clauses
        if any(cue in clause for cue in _LINK_CUES)
        and any(token in clause for pair in _LEGACY_JUDGMENT_RELATIONS for side in pair for token in side)
    ]
    # Recognize explicit conclusion-to-body principle -> compensation necessity linkage
    # (bounded to partial 1.0 credit unless additional field/reliability linkage exists).
    conclusion_cjc_linkage = [
        clause for clause in clauses
        if re.search(r"위해|므로|따라서|그러므로|때문에", clause)
        and re.search(r"냉접점\s*보상|기준\s*접점\s*보상|\bcjc\b", clause)
        and re.search(r"정확|측정|오차|원리|온도\s*차|필수|필요", clause)
    ]
    if not linkage_matches and conclusion_cjc_linkage:
        linkage_matches = conclusion_cjc_linkage[:1]
    linkage_score = min(2.0, 1.0 * len(linkage_matches))
    linkage_reason = (
        "측정 원리→보상 필요성→보상 방법→현장 적용 간 인과적 논리 연계 문장이 확인되지 않아 0점으로 평가함."
        if linkage_score == 0.0
        else "본론의 원리·오차와 보상 필요성 또는 현장 적용 간 논리적 연계가 부분적으로 확인됨."
        if linkage_score < 2.0
        else "원리·보상 필요성·현장 적용 간 논리적 연계가 충분히 확인됨."
    )
    kw_items = (
        list(keyword_explanation_evaluation.get('items') or [])
        if isinstance(keyword_explanation_evaluation, dict) else []
    )
    judgment_flat = [c for g in judgment_groups for c in g]
    explained = [r for r in kw_items if r.get('explanation_status') in {'PRINCIPLE', 'DEFINITION'}]
    def _in_clauses(item, target):
        terms = [str(x).casefold() for x in (*(item.get('matched_core_terms') or []), *(item.get('matched_keywords') or [])) if str(x).strip()]
        return bool(terms) and any(any(tm in cl for tm in terms) for cl in target)
    keyword_supporting_evidence = {
        'score_effect': 'none',
        'authority': 'supporting_evidence_only',
        'A_structure': {
            'mentioned_anchor_count': sum(r.get('mention_status') == 'MENTIONED' for r in kw_items),
            'implicit_concept_count': sum(r.get('mention_status') == 'IMPLICIT_CONCEPT' for r in kw_items),
        },
        'D_engineering_judgment': {'explained_anchor_in_judgment_count': sum(_in_clauses(r, judgment_flat) for r in explained)},
        'E_linkage': {'explained_anchor_in_linkage_count': sum(_in_clauses(r, linkage_matches) for r in explained)},
        'duplicate_penalty_guard': {
            'mention_only_anchor_ids': [str(r.get('requirement_id') or '') for r in kw_items if r.get('explanation_status') == 'MENTION_ONLY'],
            'rejected_explanation_anchor_ids': [str(r.get('requirement_id') or '') for r in kw_items if r.get('explanation_status') == 'REJECTED'],
            'ownership_rule': 'B_owns_mention_completeness_C_owns_explanation_accuracy',
        },
    }
    volume = estimate_ascii_answer_volume(text)
    depth_evidence = _evaluate_depth_evidence(text)
    return {
        "version": VERSION,
        "marker": MARKER,
        "engine": "deterministic",
        "provider_calls": 0,
        "evidence_binding_policy": "strict" if strict_binding else "legacy",
        "structure": {
            "score": structure_score, "max_score": 3.0,
            "heading_count": heading_count, "bullet_count": bullet_count,
        },
        "engineering_judgment": {
            "score": judgment_score, "max_score": 6.0,
            "matched_groups": judgment_groups,
            "reason": judgment_reason,
            "evidence_bound": evidence_binding_requested,
            "technical_evidence_span_count": len(bound_evidence),
        },
        "linkage": {
            "score": linkage_score, "max_score": 2.0,
            "matched_cues": linkage_matches,
            "reason": linkage_reason,
            "evidence_bound": evidence_binding_requested,
            "technical_evidence_span_count": len(bound_evidence),
        },
        "volume": volume,
        "depth_evidence": depth_evidence,
        "keyword_supporting_evidence": keyword_supporting_evidence,
        "high_score_eligibility": _tiered_high_score_eligibility(volume, depth_evidence),
    }
