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
_FULL_DEPTH_ASCII_UNITS = 1800
_HIGH_SCORE_INELIGIBLE_CEILING = 18.5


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
        "keyword_supporting_evidence": keyword_supporting_evidence,
        "high_score_eligibility": {
            "eligible": volume["ascii_equivalent_count"] >= _FULL_DEPTH_ASCII_UNITS,
            "minimum_ascii_equivalent_count": _FULL_DEPTH_ASCII_UNITS,
            "ceiling_when_ineligible": _HIGH_SCORE_INELIGIBLE_CEILING,
        },
    }
