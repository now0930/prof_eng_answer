"""Deterministic keyword mention vs. explanation evaluator (diagnostic-only).

Reuses existing Topic Pack fact_anchor fields (`core_terms`, `keywords`,
`statement`, `accepted_explanations`, `rejected_explanations`) without
modifying scoring weights or requirement verdicts.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Any, Iterable

VERSION = "keyword_explanation_evaluator_v1"
MARKER = "KEYWORD_EXPLANATION_EVALUATOR_V1"

_STOP_TOKENS = {
    "그리고", "그러나", "대한", "또는", "따라", "위한", "으로", "에서", "한다",
    "설명", "정의", "적용", "확인", "포함", "구분", "평가", "검증", "필요",
    "경우", "통해", "기반", "관련", "사용", "가지", "모든", "된다",
    "the", "and", "for", "with", "from", "that", "this", "into", "shall",
    "are", "was", "were", "have", "has", "only", "more", "than",
}

_KO_SUFFIX_RE = re.compile(
    r"(?:에서는|에서의|으로는|으로도|로만|으로|에서|에게|부터|까지|처럼|보다|"
    r"하고|하며|하여|한다|된다|이다|하는|되는|있는|없는|시키는|시킨다|시키고|"
    r"은|는|이|가|을|를|의|에|로|와|과|도|만)$"
)

# Require an actual explanatory predicate or causal/relational connective,
# not bare noun listings (e.g. "V-Model, 좌측 개발, 대응관계").
_EXPLANATORY_PREDICATE_RE = re.compile(
    r"(?:한다|된다|이다|시킨다|시키며|시키고|하며|하여|하고|하는\s*(?:모델|방식|구조|기법|절차|장치|원리)|"
    r"이기\s*때문|때문|인해|통해|위해|따라|방지하|예방하|연결하|대응하|대응시|"
    r"준비하|수립하|결정하|유지하|변환하|제어하|보상하|유발하|초래하|의미하|나타내|"
    r"높아지|낮아지|증가하|감소하|"
    r"\b(?:is|are|connects?|maps?|causes?|ensures?|prevents?|because|therefore|"
    r"requires?|defines?|corresponds?|means?|prepares?)\b)",
    re.IGNORECASE,
)

_NEGATION_CUE_RE = re.compile(
    r"(?:아니라|아니다|아님|않는다|않고|않으며|잘못된|틀린|오류|피해야|지양|"
    r"불가|금지|not\s+a|incorrect|wrong|avoid)",
    re.IGNORECASE,
)

_PRINCIPLE_RELATION_RE = re.compile(
    r"(?:대응시|대응하|연결하|연결되|인과|때문|인해|따라|초기에|비례|반비례|"
    r"상승|하강|증가|감소|원인|결과|영향|조건|한계|차이|비교|대비|통해|유도|보상|"
    r"\b(?:because|therefore|leads?\s+to|corresponds?|maps?\s+to|proportional)\b)",
    re.IGNORECASE,
)


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", str(text or "")).casefold()).strip()


def _stem_token(token: str) -> str:
    if re.search(r"[가-힣]", token) and len(token) >= 3:
        stripped = _KO_SUFFIX_RE.sub("", token)
        if len(stripped) >= 2:
            return stripped
    return token


def _content_stems(text: str) -> list[str]:
    raw_tokens = re.findall(r"[0-9a-z가-힣]+", _normalize(text))
    result: list[str] = []
    for raw in raw_tokens:
        stem = _stem_token(raw)
        if len(stem) >= 2 and stem not in _STOP_TOKENS and stem not in result:
            result.append(stem)
    return result


_DOMAIN_TERM_ALIASES: dict[str, tuple[str, ...]] = {
    "p&id": ("pid", "p id", "배관계장도", "계장배관도"),
    "fbd": ("기능블록선도", "function block diagram"),
    "pfd": ("공정흐름도", "process flow diagram"),
    "sil": ("안전무결성수준", "safety integrity level"),
    "sis": ("안전계장시스템", "safety instrumented system"),
    "pfh": ("시간당위험사망확률", "probability of failure per hour"),
    "pfdavg": ("평균요구시실패확률", "average probability of failure on demand"),
    "2oo3": ("2 of 3", "two out of three", "삼중다수결"),
    "1oo2": ("1 of 2", "one out of two", "이중중복"),
    "pst": ("부분스트로크시험", "partial stroke test"),
    "esd": ("긴급차단", "emergency shutdown"),
    "moc": ("변경관리", "management of change"),
    "v-model": ("v모델", "v model", "브이모델"),
}


def _term_variants(term: str) -> list[str]:
    norm = _normalize(term)
    if not norm:
        return []
    variants = [norm]
    compact = re.sub(r"[\s·_/-]+", "", norm)
    if compact and compact not in variants:
        variants.append(compact)
    for alias in _DOMAIN_TERM_ALIASES.get(norm, ()) + _DOMAIN_TERM_ALIASES.get(compact, ()):
        nalias = _normalize(alias)
        if nalias and nalias not in variants:
            variants.append(nalias)
        calias = re.sub(r"[\s·_/-]+", "", nalias)
        if calias and calias not in variants:
            variants.append(calias)
    return variants


def _term_present(term: str, normalized_text: str) -> bool:
    variants = _term_variants(term)
    if not variants:
        return False
    compact_text = re.sub(r"[\s·_/-]+", "", normalized_text)
    for var in variants:
        if len(var) < 2:
            continue
        if re.search(r"^[a-z0-9]+$", var) and len(var) <= 4:
            if re.search(rf"(?<![a-z0-9]){re.escape(var)}(?![a-z0-9])", normalized_text):
                return True
        elif var in normalized_text:
            return True
        compact_var = re.sub(r"[\s·_/-]+", "", var)
        if len(compact_var) >= 3 and compact_var in compact_text:
            return True
    return False


def _mask_terms(normalized_text: str, terms: Iterable[str]) -> str:
    masked = normalized_text
    sorted_terms = sorted(
        {_normalize(t) for t in terms if len(_normalize(t)) >= 2},
        key=len,
        reverse=True,
    )
    for term in sorted_terms:
        masked = masked.replace(term, " ")
    return re.sub(r"\s+", " ", masked).strip()


def _clauses_with_spans(answer_text: str) -> list[dict[str, Any]]:
    clauses: list[dict[str, Any]] = []
    for match in re.finditer(r"[^\n.!?。;]+", answer_text):
        raw = match.group(0)
        stripped = raw.strip()
        if not stripped:
            continue
        lead = len(raw) - len(raw.lstrip())
        start = match.start() + lead
        end = start + len(stripped)
        clauses.append({
            "start": start,
            "end": end,
            "text": stripped,
            "normalized": _normalize(stripped),
        })
    return clauses


def _stem_overlap_ratio(reference_stems: list[str], normalized_text: str) -> tuple[float, list[str]]:
    if not reference_stems:
        return 0.0, []
    matched = [stem for stem in reference_stems if stem in normalized_text]
    return len(matched) / len(reference_stems), matched


_REFUTATION_MARKER_RE = re.compile(
    r"(?:오개념|잘못된\s*(?:설명|이해|시각|접근)|틀린\s*(?:설명|이해|관점)|"
    r"반박|비판|주의해야\s*할\s*(?:점|오류)|혼동하기\s*쉬운)",
    re.IGNORECASE,
)


def _is_refuting_clause(clause_norm: str) -> bool:
    return bool(_REFUTATION_MARKER_RE.search(clause_norm) and _NEGATION_CUE_RE.search(clause_norm))


def _matches_rejected_explanation(
    rejected_explanations: Iterable[str],
    clauses: list[dict[str, Any]],
) -> tuple[bool, list[dict[str, int]]]:
    matched_spans: list[dict[str, int]] = []
    for rejected in rejected_explanations:
        ref_stems = _content_stems(rejected)
        if len(ref_stems) < 3:
            continue
        ref_negated = bool(_NEGATION_CUE_RE.search(_normalize(rejected)))
        min_hits = min(4, len(ref_stems))
        for clause in clauses:
            clause_norm = clause["normalized"]
            if _is_refuting_clause(clause_norm):
                continue
            clause_negated = bool(_NEGATION_CUE_RE.search(clause_norm))
            if clause_negated and not ref_negated:
                continue
            ratio, hits = _stem_overlap_ratio(ref_stems, clause_norm)
            if len(hits) >= min_hits and ratio >= 0.6:
                matched_spans.append({"start": clause["start"], "end": clause["end"]})
    return bool(matched_spans), matched_spans


def evaluate_anchor_keyword_explanation(
    *,
    topic_id: str,
    anchor: dict[str, Any],
    answer_text: str,
    linked_claims: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Evaluate mention and explanation quality separately for one Fact Anchor."""
    anchor_id = str(anchor.get("anchor_id") or anchor.get("id") or "").strip()
    core_terms = [str(t).strip() for t in (anchor.get("core_terms") or []) if str(t).strip()]
    keywords = [str(t).strip() for t in (anchor.get("keywords") or []) if str(t).strip()]
    accepted_explanations = [
        str(x).strip() for x in (anchor.get("accepted_explanations") or []) if str(x).strip()
    ]
    rejected_explanations = [
        str(x).strip() for x in (anchor.get("rejected_explanations") or []) if str(x).strip()
    ]
    statement = str(anchor.get("statement") or anchor.get("claim") or "").strip()

    normalized_answer = _normalize(answer_text)
    clauses = _clauses_with_spans(answer_text)

    matched_core_terms = [t for t in core_terms if _term_present(t, normalized_answer)]
    missing_core_terms = [t for t in core_terms if t not in matched_core_terms]
    matched_keywords = [t for t in keywords if _term_present(t, normalized_answer)]
    all_terms = list(dict.fromkeys([*core_terms, *keywords]))

    term_stem_pool = {
        stem
        for term in all_terms
        for stem in _content_stems(term)
    }
    # Mask matched keywords so bare keyword listings cannot inflate explanation coverage.
    masked_answer = _mask_terms(normalized_answer, [*matched_core_terms, *matched_keywords])

    explanation_refs = accepted_explanations or ([statement] if statement else [])
    best_ref_ratio = 0.0
    best_non_term_hits = 0
    all_non_term_ref_stems: list[str] = []
    for ref in explanation_refs:
        ref_stems = _content_stems(ref)
        non_term_stems = [s for s in ref_stems if s not in term_stem_pool]
        for s in non_term_stems:
            if s not in all_non_term_ref_stems:
                all_non_term_ref_stems.append(s)
        ratio, _ = _stem_overlap_ratio(ref_stems, normalized_answer)
        _, non_term_matched = _stem_overlap_ratio(non_term_stems, masked_answer)
        if ratio > best_ref_ratio:
            best_ref_ratio = ratio
        if len(non_term_matched) > best_non_term_hits:
            best_non_term_hits = len(non_term_matched)

    overall_non_term_ratio, overall_non_term_matched = _stem_overlap_ratio(
        all_non_term_ref_stems, masked_answer
    )
    accepted_coverage = round(
        overall_non_term_ratio if not best_non_term_hits else max(best_ref_ratio, overall_non_term_ratio),
        4,
    )

    evidence_spans: list[dict[str, int]] = []
    has_explanatory_clause = False
    has_principle_cue = False
    for clause in clauses:
        cnorm = clause["normalized"]
        cmasked = _mask_terms(cnorm, [*matched_core_terms, *matched_keywords])
        term_hit = any(_term_present(t, cnorm) for t in all_terms)
        non_term_hit_count = sum(1 for s in all_non_term_ref_stems if s in cmasked)
        if not term_hit and non_term_hit_count < 2:
            continue
        evidence_spans.append({"start": clause["start"], "end": clause["end"]})
        if _EXPLANATORY_PREDICATE_RE.search(cnorm) and non_term_hit_count >= 1:
            has_explanatory_clause = True
        if _PRINCIPLE_RELATION_RE.search(cnorm) and non_term_hit_count >= 2:
            has_principle_cue = True

    rejected_matched, rejected_spans = _matches_rejected_explanation(
        rejected_explanations, clauses
    )

    linked_claim_ids: list[str] = []
    has_positive_claim = False
    for claim in linked_claims or []:
        refs = claim.get("requirement_refs") or []
        if anchor_id and anchor_id in refs:
            cid = str(claim.get("claim_id") or "").strip()
            if cid:
                linked_claim_ids.append(cid)
            if (
                claim.get("polarity") == "positive"
                and claim.get("assertion_context") == "asserted"
            ):
                has_positive_claim = True

    if rejected_matched:
        explanation_status = "REJECTED"
    elif has_positive_claim or (
        has_explanatory_clause
        and has_principle_cue
        and (
            len(overall_non_term_matched) >= 4
            or (best_ref_ratio >= 0.55 and best_non_term_hits >= 3)
        )
    ):
        explanation_status = "PRINCIPLE"
    elif has_explanatory_clause and (
        len(overall_non_term_matched) >= 2
        or (best_ref_ratio >= 0.35 and best_non_term_hits >= 1)
    ):
        explanation_status = "DEFINITION"
    elif matched_core_terms or matched_keywords:
        explanation_status = "MENTION_ONLY"
    else:
        explanation_status = "NONE"

    if matched_core_terms or matched_keywords:
        mention_status = "MENTIONED"
    elif explanation_status in {"PRINCIPLE", "DEFINITION"}:
        mention_status = "IMPLICIT_CONCEPT"
    else:
        mention_status = "NOT_MENTIONED"

    return {
        "owner_topic_id": topic_id,
        "requirement_id": anchor_id,
        "mention_status": mention_status,
        "explanation_status": explanation_status,
        "matched_core_terms": matched_core_terms,
        "missing_core_terms": missing_core_terms,
        "matched_keywords": matched_keywords,
        "accepted_explanation_coverage": accepted_coverage,
        "rejected_explanation_matched": rejected_matched,
        "rejected_spans": rejected_spans,
        "linked_claim_ids": linked_claim_ids,
        "evidence_spans": evidence_spans[:5],
        "score_effect": "none",
        "authority": "diagnostic_only",
    }


def evaluate_keyword_explanations(
    *,
    topic_id: str,
    anchors: Iterable[dict[str, Any]],
    answer_text: str,
    claims: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Evaluate all selected anchors for a topic without affecting score."""
    rows = [
        evaluate_anchor_keyword_explanation(
            topic_id=topic_id,
            anchor=anchor,
            answer_text=answer_text,
            linked_claims=claims,
        )
        for anchor in anchors
    ]
    return {
        "version": VERSION,
        "marker": MARKER,
        "score_effect": "none",
        "authority": "diagnostic_only",
        "items": rows,
        "summary": {
            "total_anchors": len(rows),
            "mention_counts": {
                status: sum(r["mention_status"] == status for r in rows)
                for status in ("MENTIONED", "IMPLICIT_CONCEPT", "NOT_MENTIONED")
            },
            "explanation_counts": {
                status: sum(r["explanation_status"] == status for r in rows)
                for status in ("PRINCIPLE", "DEFINITION", "MENTION_ONLY", "REJECTED", "NONE")
            },
        },
    }
