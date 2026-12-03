"""Deterministic Topic Pack Fact Anchor evidence and requirement adapter."""

from __future__ import annotations

import json
import math
import re
import unicodedata
from pathlib import Path
from typing import Any, Iterable

from .fact_anchor_scoring_exclusions import excluded_from_scoring
from .keyword_explanation_evaluator import evaluate_anchor_keyword_explanation
from .priority_anchor_relations import relation_evidence


VERSION = "fact_anchor_evidence_adapter_v1"
MARKER = "FACT_ANCHOR_EVIDENCE_ADAPTER_V1"
ROOT = Path(__file__).resolve().parents[2]
STOP_TOKENS = {
    "그리고", "그러나", "대한", "또는", "따라", "위한", "으로", "에서", "한다",
    "설명", "정의", "적용", "확인", "포함", "구분", "평가", "검증", "필요",
    "the", "and", "for", "with", "from", "that", "this", "into", "shall",
}
GENERIC_ANCHOR_ID_TOKENS = {
    "anchor", "control", "valve", "system", "definition", "relationship",
    "selection", "requirement", "management", "process", "scope", "and",
    "with", "from", "into", "sw01", "sw02", "sw03", "sw04", "sw05",
    "sw06", "sw07", "sw08", "sw09", "sw10",
}
_DIRECTIONAL_TERM_VARIANTS = {
    "저하": ("낮추", "떨어뜨", "하강", "감소", "decrease", "lower"),
    "감소": ("낮추", "줄이", "떨어뜨", "저하", "decrease", "lower", "reduce"),
    "상승": ("높이", "올리", "증가", "increase", "raise", "higher"),
    "증가": ("높이", "올리", "상승", "increase", "raise", "higher"),
}
_DIAGNOSTIC_QUESTION_CUES = ("진단", "diagnos", "troubleshoot")


# Four EMC requirements have explicit canonical fact relations. Their old
# broad lexical keywords (e.g. "ground loop", "UPS", "EMC") are not evidence
# for source-path-victim or power-quality claims. Positive credit for these
# requirements must come from the canonical relation evaluator only.
# This is independent of their separate production scoring HOLD status.
EMC_CANONICAL_ONLY_TOPIC = (
    "instrumentation_power_grounding_shielding_ups_ground_loop_emc"
)
EMC_CANONICAL_ONLY_REQUIREMENTS = frozenset({
    "ipgse_scope_chain",
    "ipgse_emi_coupling_paths",
    "ipgse_power_quality_scope",
    "ipgse_final_verification",
})

_MOC_IMPACT_ANCHOR = (
    "configuration_change_release_backup_rollback_migration_obsolescence_management",
    "sw06_impact_analysis_multidisciplinary",
)
_MOC_UNIVERSAL_CHECKLIST = re.compile(
    r"(?:영향\s*분석\s*:\s*)?모든\s*변경(?:마다|에(?:는)?)\s*"
    r"(?:(?:동일한|같은)\s*)?고정\s*체크\s*리스트(?:를|을)\s*"
    r"(?:강제한다|적용해야\s*한다)"
)


def _normalize(value: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", value).casefold()).strip()


def _terms(anchor: dict[str, Any]) -> list[str]:
    values = anchor.get("core_terms") or anchor.get("keywords") or []
    result: list[str] = []
    for value in values:
        normalized = _normalize(str(value))
        if len(normalized) >= 2 and normalized not in result:
            result.append(normalized)
    return result


def _anchor_tokens(anchor: dict[str, Any]) -> list[str]:
    """Return compact concept tokens from human-authored engineering statements."""
    texts = [str(anchor.get("statement") or "")]
    explanations = anchor.get("accepted_explanations") or []
    if explanations:
        texts.append(str(explanations[0]))
    result: list[str] = []
    for token in re.findall(r"[0-9a-zㄱ-ㆎ가-힣]+", _normalize(" ".join(texts))):
        if len(token) >= 2 and token not in STOP_TOKENS and token not in result:
            result.append(token)
    return result


def _anchor_identity_tokens(anchor: dict[str, Any]) -> list[str]:
    """Return topic-local identity hints; a hit proves mention, not correctness."""
    anchor_id = str(anchor.get("anchor_id") or anchor.get("id") or "").casefold()
    return [
        token for token in re.findall(r"[0-9a-z]+", anchor_id)
        if len(token) >= 3 and token not in GENERIC_ANCHOR_ID_TOKENS
    ]


def _tokens(value: str) -> set[str]:
    return {
        token for token in re.findall(r"[0-9a-zㄱ-ㆎ가-힣]+", _normalize(value))
        if len(token) >= 2
    }


def _term_present(term: str, normalized_answer: str) -> bool:
    """Match an authored concept term, tolerating OCR/spacing variation."""
    if term in normalized_answer:
        return True
    compact_term = re.sub(r"[\s·_-]+", "", term)
    if len(compact_term) < 4:
        return False
    compact_answer = re.sub(r"[\s·_-]+", "", normalized_answer)
    if compact_term in compact_answer:
        return True
    # Preserve the direction of a stated physical trend while tolerating
    # common Korean conjugations/English paraphrases (e.g. "온도 저하" /
    # "온도를 낮추어", "Pv 감소" / "Pv를 lower"). This establishes mention
    # only; semantic correctness still belongs to canonical relations.
    words = _normalize(term).split()
    if len(words) < 2 or words[-1] not in _DIRECTIONAL_TERM_VARIANTS:
        return False
    prefix = re.escape("".join(words[:-1]))
    alternatives = "|".join(
        re.escape(value) for value in (words[-1], *_DIRECTIONAL_TERM_VARIANTS[words[-1]])
    )
    return bool(re.search(
        rf"{prefix}[\s가-힣·_-]{{0,6}}(?:{alternatives})",
        normalized_answer,
        re.IGNORECASE,
    ))


def _question_similarity(left: str, right: str) -> float:
    """Return deterministic lexical similarity; this selects scope, not correctness."""
    left_normalized = _normalize(left)
    right_normalized = _normalize(right)
    if not left_normalized or not right_normalized:
        return 0.0
    if left_normalized == right_normalized:
        return 1.0
    left_tokens = _tokens(left_normalized)
    right_tokens = _tokens(right_normalized)
    token_score = (
        len(left_tokens & right_tokens) / len(left_tokens | right_tokens)
        if left_tokens and right_tokens else 0.0
    )
    left_grams = {left_normalized[index:index + 3] for index in range(len(left_normalized) - 2)}
    right_grams = {right_normalized[index:index + 3] for index in range(len(right_normalized) - 2)}
    gram_score = (
        len(left_grams & right_grams) / len(left_grams | right_grams)
        if left_grams and right_grams else 0.0
    )
    return max(token_score, gram_score)


def _requests_diagnostic_scope(question_text: str) -> bool:
    normalized = _normalize(question_text)
    return any(cue in normalized for cue in _DIAGNOSTIC_QUESTION_CUES)


def _requests_impulse_blockage_diagnosis(question_text: str) -> bool:
    normalized = _normalize(question_text)
    impulse_line = re.search(
        r"(?:도압관|도파관|impulse[\s_-]*(?:line|piping))",
        normalized,
    )
    blockage = re.search(r"(?:막힘|폐색|blockage|clog|plug)", normalized)
    return bool(impulse_line and blockage and _requests_diagnostic_scope(normalized))


def _derived_anchor_scope(topic_path: Path, question_text: str) -> tuple[set[str], dict[str, Any]]:
    """Derive a bounded anchor set from question-owned concept terms."""
    anchor_path = topic_path / "fact_anchor.json"
    if not anchor_path.is_file():
        return set(), {"mode": "scope_unresolved", "reason": "fact_anchor_unavailable"}
    payload = json.loads(anchor_path.read_text(encoding="utf-8"))
    normalized_question = _normalize(question_text)
    question_tokens = _tokens(normalized_question) - STOP_TOKENS
    ranked = []
    for index, anchor in enumerate(payload.get("anchors", [])):
        anchor_id = str(anchor.get("anchor_id") or anchor.get("id") or "").strip()
        if excluded_from_scoring(topic_id=topic_path.name, anchor_id=anchor_id):
            continue
        terms = _terms(anchor)
        term_hits = [term for term in terms if _term_present(term, normalized_question)]
        statement = str(anchor.get("statement") or anchor.get("claim") or "")
        token_hits = question_tokens & (_tokens(statement) - STOP_TOKENS)
        similarity = _question_similarity(question_text, statement)
        strength = 2 * len(term_hits) + len(token_hits)
        if strength == 0 and similarity < 0.12:
            continue
        ranked.append((strength, similarity, -index, anchor_id))
    if not ranked:
        return set(), {
            "mode": "scope_unresolved",
            "reason": "no_question_owned_anchor_evidence",
        }
    ranked.sort(reverse=True)
    best_strength, best_similarity, _, _ = ranked[0]
    selected = [
        row for row in ranked
        if row[0] >= max(1, best_strength - 1)
        or row[1] >= max(0.12, best_similarity * 0.65)
    ][:12]
    return {row[3] for row in selected}, {
        "mode": "derived_question_contract",
        "reason": "bounded_anchor_term_projection",
        "best_similarity": round(best_similarity, 6),
        "selected_anchor_count": len(selected),
    }


def _required_anchor_ids(topic_path: Path, question_text: str) -> tuple[set[str] | None, dict[str, Any]]:
    """Select the closest explicit question contract, if the Topic Pack owns one."""
    model_answer_path = topic_path / "model_answer.json"
    if not question_text:
        return None, {"mode": "all_anchors", "reason": "question_contract_unavailable"}
    if not model_answer_path.is_file():
        return set(), {"mode": "scope_unresolved", "reason": "question_contract_unavailable"}
    payload = json.loads(model_answer_path.read_text(encoding="utf-8"))
    candidates: list[tuple[float, int, dict[str, Any]]] = []
    for index, row in enumerate(payload.get("expected_question_patterns", [])):
        if not isinstance(row, dict) or not row.get("required_anchor_ids"):
            continue
        pattern = str(row.get("pattern") or row.get("question") or "")
        # A superficially similar general flow question is not evidence that
        # a blockage-diagnosis contract exists.
        if _requests_impulse_blockage_diagnosis(question_text) and not (
            _requests_impulse_blockage_diagnosis(pattern)
        ):
            continue
        candidates.append((_question_similarity(question_text, pattern), -index, row))
    if not candidates:
        if _requests_impulse_blockage_diagnosis(question_text):
            return set(), {
                "mode": "scope_unresolved",
                "reason": "diagnostic_question_contract_unmatched",
            }
        return _derived_anchor_scope(topic_path, question_text)
    similarity, _, selected = max(candidates, key=lambda row: (row[0], row[1]))
    if similarity < 0.2:
        if _requests_impulse_blockage_diagnosis(question_text):
            return set(), {
                "mode": "scope_unresolved",
                "reason": "diagnostic_question_contract_unmatched",
                "best_pattern_similarity": round(similarity, 6),
            }
        required, derived = _derived_anchor_scope(topic_path, question_text)
        return required, {
            **derived,
            "best_pattern_similarity": round(similarity, 6),
        }
    return {
        str(anchor_id) for anchor_id in selected.get("required_anchor_ids", [])
        if str(anchor_id).strip()
    }, {
        "mode": "explicit_question_contract",
        "pattern": str(selected.get("pattern") or selected.get("question") or ""),
        "similarity": round(similarity, 6),
        "pass_required_anchor_ids": [
            str(anchor_id) for anchor_id in selected.get("pass_required_anchor_ids", [])
            if str(anchor_id).strip()
        ],
    }


def _pressure_relations(text: str) -> set[tuple[str, str, str]]:
    """Normalize symbolic pressure inequalities for EVIDENCE LOCATION only.

    This does not award correctness or infer an absent engineering fact.
    A chained inequality such as Pvc <= Pv < P2 yields its adjacent relations.
    Equality/strictness is retained; the location rank compares direction only.
    """
    normalized = _normalize(text)
    normalized = re.sub(r"p_\{\s*(vc|1|2|v)\s*\}", r"p\1", normalized)
    normalized = re.sub(r"p_(vc|1|2|v)\b", r"p\1", normalized)
    normalized = (
        normalized.replace(r"\leq", "<=").replace(r"\le", "<=")
        .replace(r"\geq", ">=").replace(r"\ge", ">=")
    )
    expressions = re.findall(
        r"\b(?:pvc|pv|p1|p2)(?:\s*(?:<=|>=|<|>)\s*(?:pvc|pv|p1|p2))+",
        normalized,
    )
    result: set[tuple[str, str, str]] = set()
    for expression in expressions:
        fields = re.findall(r"pvc|pv|p1|p2|<=|>=|<|>", expression)
        for left, operator, right in zip(fields[::2], fields[1::2], fields[2::2]):
            direction = "<" if "<" in operator else ">"
            result.add((left, direction, right))
            result.add((right, ">" if direction == "<" else "<", left))
    return result


def _reference_gram_overlap(reference: str, content: str) -> int:
    """Give source-owned distinctive prose priority over generic topic mentions."""
    def grams(value: str) -> set[str]:
        compact = re.sub(r"[^0-9a-z가-힣]+", "", _normalize(value))
        return {compact[index:index + 4] for index in range(max(0, len(compact) - 3))}
    return len(grams(reference) & grams(content))


def _source_spans(
    answer_text: str,
    matched_terms: list[str],
    *,
    limit: int = 5,
    reference_text: str = "",
) -> list[dict[str, int]]:
    """Locate relevant original lines; do not confuse a topic mention with a proof.

    Source-owned statement overlap and explicit pressure relations only rank
    candidate spans. They never grant SATISFIED, revise a hold, or change score.
    """
    if not matched_terms:
        return []
    candidates: list[tuple[int, int, int, int, int, int]] = []
    reference_relations = _pressure_relations(reference_text) if reference_text else set()
    start = 0
    for line in answer_text.splitlines(keepends=True):
        end = start + len(line.rstrip("\r\n"))
        content = answer_text[start:end]
        hits = [term for term in matched_terms if _term_present(term, _normalize(content))]
        if hits:
            # A heading can establish a subject, but a substantive sentence
            # provides stronger evidence for the same matched concept.
            heading = bool(re.match(r"^\s*(?:#{1,5}\s*|\d+[.)]\s*)", content))
            substantive = int(not heading and len(content.strip()) >= 12)
            relation_hits = len(reference_relations & _pressure_relations(content)) // 2
            phrase_hits = _reference_gram_overlap(reference_text, content) if reference_text else 0
            candidates.append((relation_hits, phrase_hits, len(hits), substantive,
                               start, end))
        start += len(line)
    if not candidates:
        return []
    if reference_text:
        candidates.sort(key=lambda row: (-row[0], -row[1], -row[2], -row[3], row[4]))
    else:
        candidates.sort(key=lambda row: (-row[2], -row[3], row[4]))
    substantive_rows = [row for row in candidates if row[3]]
    selected = (substantive_rows or candidates)[:limit]
    return [{"start": start, "end": end} for _, _, _, _, start, end in selected]


def _source_span(answer_text: str, matched_terms: list[str]) -> dict[str, int] | None:
    spans = _source_spans(answer_text, matched_terms, limit=1)
    return spans[0] if spans else None


_QUESTION_REQUEST_FACETS = {
    # These cues describe requested work, not evidence in the submitted answer.
    "principle": ("발생 원리", "작동 원리", "측정 원리", "측정원리", "발생원리", "원리", "principle"),
    "comparison": ("차이", "비교", "compare", "difference"),
    "impact": ("에 미치는 영향", "영향 및", "영향을 설명", "손상", "damage", "impact", "effect on"),
    "accuracy_factors": ("정확도 영향", "정확도에 영향을", "정확도 요인", "오차 요인", "accuracy factor", "accuracy-affecting"),
    "improvement_methods": ("개선 대책", "개선방안", "개선 방안", "개선 방법", "저감", "방지", "대책", "예방", "mitigation", "prevention"),
    "field_application": ("현장 적용", "현장 운전", "현장 고려", "적용 시 고려", "운영 고려", "field application", "field condition"),
    "calculation": ("계산", "산정", "수식", "관계식", "calculation", "equation"),
}

_ANCHOR_FACET_MARKERS = {
    # Anchor IDs only provide a scope diagnostic; they are never proof of facts.
    "principle": ("formation_condition", "classification", "pressure_recovery", "principle", "primary_element", "pressure_relation", "measurement"),
    "comparison": ("difference", "commonality", "comparison"),
    "symptoms": ("impulse_line_blockage", "impulse_line_failure", "pressure_transfer_error"),
    "diagnostic_methods": ("impulse_line_diagnostic", "impulse_line_troubleshoot", "impulse_line_inspection"),
    "impact": ("damage_mechanism", "erosion", "damage_effect", "failure_effect"),
    "accuracy_factors": ("accuracy", "error", "condition", "correction", "installation", "calibration"),
    "improvement_methods": ("prevention", "mitigation", "anti_cavitation_trim", "maintenance", "diagnostic", "correction", "improvement"),
    "field_application": ("selection", "maintenance", "installation", "tradeoff", "process_condition", "field", "operation"),
    "calculation": ("relation", "equation", "formula", "calculation"),
}


def _composite_question_scope_diagnostic(
    question_text: str,
    *,
    selected_ids: set[str],
    eligible_ids: set[str],
    selection_mode: str,
) -> dict[str, Any]:
    """Report under-represented essay facets without changing any score.

    An explicit expected-question pattern may cover only one anchor while the
    submitted question explicitly asks for several independent tasks. This
    diagnostic is deliberately independent of answer text: it cannot admit a
    held Fact or award evidence credit.
    """
    normalized = _normalize(question_text)
    requested = [
        facet for facet, cues in _QUESTION_REQUEST_FACETS.items()
        if any(cue in normalized for cue in cues)
    ]
    if _requests_impulse_blockage_diagnosis(question_text):
        requested.extend(("symptoms", "diagnostic_methods"))
    has_symptom_and_diagnosis = {
        "symptoms", "diagnostic_methods",
    }.issubset(requested)
    if len(requested) < 3 and not has_symptom_and_diagnosis:
        return {"status": "NOT_APPLICABLE", "score_effect": "none"}
    available = [
        facet for facet in requested
        if any(
            any(marker in anchor_id for marker in _ANCHOR_FACET_MARKERS[facet])
            for anchor_id in eligible_ids
        )
    ]
    represented = [
        facet for facet in available
        if any(
            any(marker in anchor_id for marker in _ANCHOR_FACET_MARKERS[facet])
            for anchor_id in selected_ids
        )
    ]
    unsupported = [facet for facet in requested if facet not in available]
    missing = [facet for facet in requested if facet not in represented]
    diagnostic = {
        "status": "INCOMPLETE_COMPOSITE_SCOPE" if missing else "COVERED",
        "requested_facets": requested,
        "available_facets": available,
        "represented_facets": represented,
        "unrepresented_facets": missing,
        "unsupported_facets": unsupported,
        "selected_eligible_anchor_count": len(selected_ids & eligible_ids),
        "score_effect": "none",
        "authority": "diagnostic_only",
        "selection_mode": selection_mode,
    }
    if _requests_impulse_blockage_diagnosis(question_text) and unsupported:
        diagnostic.update({
            "evidence_status": "HOLD",
            "held_facets": unsupported,
        })
    return diagnostic


# Bounded evidence gate for the source-owned encoder frequency-selection Anchor.
# This does not create a machine fact, change WRONG/Fatal policy, or expand
# keyword-only matching to other requirements.
_ENCODER_FREQUENCY_TOPIC = (
    "speed_rotation_measurement_encoder_proximity_tachometer_selection_error"
)
_ENCODER_FREQUENCY_ANCHOR = "encoder_frequency_limit_selection"


def _encoder_frequency_relation_status(answer_text: str) -> str:
    """Require asserted frequency-limit and resolution/rate relations, not nouns.

    One verified Anchor only. A contradiction or quoted/hypothetical claim
    never earns full credit. Uncertain explanations remain partial/missing
    rather than manufacturing a deterministic WRONG or technical approval.
    """
    frequency_limit = False
    resolution_rate = False
    contradiction = False
    resolution = (
        r"해상도|분해능|ppr|n_eff|cpr|resolution|"
        r"(?:한\s*바퀴|회전당).{0,8}(?:펄스\s*수|채널\s*주기수)"
    )
    output_rate = r"pulse|펄스|frequency|주파수|계수율|헤르츠|\bhz\b"
    channel_rate = r"(?:a\s*상|채널|전기적).{0,10}(?:주파수|주기|헤르츠|\bhz\b)"
    increase = r"높이|높을수록|증가|상승|높아|늘어|커지|두\s*배|higher|increase"
    decrease = r"낮추|낮을수록|감소|하락|낮아|줄|작아|lower|decrease"
    for fragment in re.split(r"[\n.!?。;]+", answer_text):
        clause = _normalize(fragment)
        if not clause:
            continue
        # Quoted assertions and hypothetical examples are not endorsed facts.
        if re.search(
            r'["“”「」『』]|(?:라고|라는)\s*(?:주장|가정|인용)|일부는|누군가는|'
            r"틀린\s*(?:주장|예)|잘못된\s*(?:주장|예)",
            fragment,
        ):
            continue
        # Detect explicit denial before evaluating lexical positive cues.
        if re.search(
            r"(?:제한|한계|상한)(?:이|가|은|는)?\s*없|"
            r"(?:넘어|초과)(?:도|서도|해도)\s*상관\s*없|"
            r"(?:증가|상승|높아지|늘어나)(?:하|되)?지\s*않|"
            r"(?:고려|확인|점검)(?:할)?\s*필요(?:가)?\s*없|"
            r"무관|상관\s*없|no\s+(?:input\s+|output\s+)?frequency\s+limit|"
            r"(?:ppr|해상도).{0,25}(?:무조건|항상)\s*(?:좋|유리)",
            clause,
        ) or re.search(
            rf"(?:x4|4\s*체배).{{0,28}}(?:설정|전환|바꾸|쓰면).{{0,22}}{channel_rate}"
            r".{0,14}(?:네\s*배|4\s*배|4분의\s*1)", clause,
        ):
            contradiction = True
            continue
        # Keep the direction of each quantity separate. The rate's
        # "increase" cannot also count as an increase in resolution.
        if re.search(
            rf"(?:{resolution}).{{0,24}}?(?:{decrease}).{{0,36}}?"
            rf"(?:{output_rate}).{{0,32}}?(?:{increase})|"
            rf"(?:{resolution}).{{0,24}}?(?:{increase}).{{0,36}}?"
            rf"(?:{output_rate}).{{0,32}}?(?:{decrease})",
            clause,
        ):
            contradiction = True
            continue
        subject = bool(re.search(r"encoder|엔코더|인코더|plc|counter|카운터", clause))
        frequency = bool(re.search(r"frequency|주파수|pulse|펄스|계수율|대역|헤르츠|\bhz\b", clause))
        limitation = bool(re.search(r"최대|maximum|max|허용|제한|한계|limit", clause))
        selection = bool(re.search(
            r"넘지|초과하지|이내|확인|점검|검토|선정|준수|"
            r"not\s+exceed|within|check|verify|select", clause,
        ))
        if subject and frequency and limitation and selection:
            frequency_limit = True
        # The source Anchor also requires an explicitly asserted
        # resolution-up -> output-rate-up relationship. Listing PPR alone
        # is not enough; a mere 'depends on' is partial evidence at most.
        if re.search(
            rf"(?:{resolution}).{{0,24}}?(?:{increase}).{{0,36}}?"
            rf"(?:{output_rate}).{{0,32}}?(?:{increase})",
            clause,
        ):
            resolution_rate = True
    if contradiction:
        return "PARTIAL" if frequency_limit or resolution_rate else "MISSING"
    if frequency_limit and resolution_rate:
        return "SATISFIED"
    if frequency_limit or resolution_rate:
        return "PARTIAL"
    return "MISSING"


def evaluate_fact_anchor_requirements(
    *,
    answer_text: str,
    topic_ids: Iterable[str],
    question_text: str = "",
    claims: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    normalized_answer = _normalize(answer_text)
    requirements: list[dict[str, Any]] = []
    keyword_explanations: list[dict[str, Any]] = []
    selections: list[dict[str, Any]] = []
    scope_diagnostics: list[dict[str, Any]] = []
    for topic_id in sorted({str(row).strip() for row in topic_ids if str(row).strip()}):
        topic_path = ROOT / "rubrics" / "topic_packs" / topic_id
        path = topic_path / "fact_anchor.json"
        if not path.is_file():
            continue
        payload = json.loads(path.read_text(encoding="utf-8"))
        required_ids, selection = _required_anchor_ids(topic_path, question_text)
        pass_required_ids = set(selection.get("pass_required_anchor_ids") or [])
        selections.append({"owner_topic_id": topic_id, **selection})
        eligible_ids = {
            str(anchor.get("anchor_id") or anchor.get("id") or "")
            for anchor in payload.get("anchors", [])
            if not excluded_from_scoring(
                topic_id=topic_id,
                anchor_id=str(anchor.get("anchor_id") or anchor.get("id") or ""),
            )
        }
        scope_diagnostics.append({
            "owner_topic_id": topic_id,
            **_composite_question_scope_diagnostic(
                question_text,
                selected_ids=required_ids if required_ids is not None else eligible_ids,
                eligible_ids=eligible_ids,
                selection_mode=selection["mode"],
            ),
        })
        if selection["mode"] == "scope_unresolved":
            requirements.append({
                "owner_topic_id": topic_id,
                "requirement_id": "__question_scope__",
                "status": "MISSING",
                "evidence_mode": "question_scope_guard",
                "importance": "core",
                "source_span": None,
                "evidence_text": "",
                "scope_reason": selection["reason"],
            })
            continue
        for anchor in payload.get("anchors", []):
            anchor_id = str(anchor.get("anchor_id") or anchor.get("id") or "")
            if excluded_from_scoring(topic_id=topic_id, anchor_id=anchor_id):
                continue
            if required_ids is not None and anchor_id not in required_ids:
                continue
            terms = _terms(anchor)
            matched = [term for term in terms if _term_present(term, normalized_answer)]
            threshold = max(2, math.ceil(len(terms) * 0.6)) if terms else 1
            anchor_tokens = _anchor_tokens(anchor)
            matched_tokens = [
                token for token in anchor_tokens if token in normalized_answer
            ]
            matched_identity_tokens = [
                token for token in _anchor_identity_tokens(anchor)
                if token in normalized_answer
            ]
            token_coverage = (
                len(matched_tokens) / len(anchor_tokens) if anchor_tokens else 0.0
            )
            identity_term_matched = bool(terms and terms[0] in matched)
            if (
                len(matched) >= threshold
                or (len(matched_tokens) >= 3 and token_coverage >= 0.3)
            ):
                status = "SATISFIED"
            elif (
                identity_term_matched
                or len(matched) >= 2
                or bool(matched_identity_tokens)
                or (len(matched_tokens) >= 3 and token_coverage >= 0.25)
            ):
                status = "PARTIAL"
            else:
                status = "MISSING"
            relation_guarded = (
                topic_id == _ENCODER_FREQUENCY_TOPIC
                and anchor_id == _ENCODER_FREQUENCY_ANCHOR
            )
            if relation_guarded:
                status = _encoder_frequency_relation_status(answer_text)
            # The source Anchor explicitly rejects a universal checklist.
            # Match only a direct assertion, not a quote or a denial.
            rejected_checklist = (topic_id, anchor_id) == _MOC_IMPACT_ANCHOR and any(
                _MOC_UNIVERSAL_CHECKLIST.fullmatch(_normalize(clause))
                for clause in re.split(r"[.!?。\n]+", answer_text)
            )
            if rejected_checklist:
                status = "MISSING"
            evidence_terms = list(dict.fromkeys([*matched, *matched_tokens]))
            spans = [] if rejected_checklist else _source_spans(
                answer_text, evidence_terms,
                reference_text=str(anchor.get("statement") or anchor.get("claim") or ""),
            )
            # A mention-only or contradicted encoder explanation must not
            # receive even partial B-coverage via a grounded MISSING span.
            if relation_guarded and status == "MISSING":
                spans = []
            bounded_relation = relation_evidence(topic_id, anchor_id, answer_text)
            if bounded_relation is not None:
                status, spans = bounded_relation
            span = spans[0] if spans else None
            kw_eval = evaluate_anchor_keyword_explanation(
                topic_id=topic_id,
                anchor=anchor,
                answer_text=answer_text,
                linked_claims=claims,
            )
            keyword_explanations.append(kw_eval)
            requirements.append({
                "owner_topic_id": topic_id,
                "requirement_id": anchor_id,
                # This is the approved source-owned requirement description,
                # not a learner quotation or a new scoring criterion.
                "requirement_text": str(anchor.get("statement") or anchor.get("claim") or ""),
                "status": status,
                "evidence_mode": (
                    "bounded_encoder_frequency_relation"
                    if relation_guarded else "bounded_priority_anchor_relation"
                    if bounded_relation is not None else "lexical_fact_anchor"
                ),
                "importance": str(anchor.get("importance") or "normal"),
                "pass_required": anchor_id in pass_required_ids,
                "matched_terms": matched,
                "matched_concept_tokens": matched_tokens,
                "matched_identity_tokens": matched_identity_tokens,
                "concept_token_coverage": round(token_coverage, 6),
                "required_term_count": len(terms),
                "match_threshold": threshold,
                "identity_term_matched": identity_term_matched,
                "source_span": span,
                "source_spans": spans,
                "evidence_text": (
                    answer_text[span["start"]:span["end"]] if span is not None else ""
                ),
                "keyword_explanation": kw_eval,
            })
    return {
        "version": VERSION,
        "marker": MARKER,
        "engine": "deterministic",
        "provider_calls": 0,
        "extraction_complete": True,
        "requirements": requirements,
        "question_contract_selections": selections,
        "question_scope_diagnostics": scope_diagnostics,
        "keyword_explanation_evaluation": {
            "score_effect": "none",
            "authority": "diagnostic_only",
            "items": keyword_explanations,
            "summary": {
                "total_anchors": len(keyword_explanations),
                "mention_counts": {
                    st: sum(row["mention_status"] == st for row in keyword_explanations)
                    for st in ("MENTIONED", "IMPLICIT_CONCEPT", "NOT_MENTIONED")
                },
                "explanation_counts": {
                    st: sum(row["explanation_status"] == st for row in keyword_explanations)
                    for st in ("PRINCIPLE", "DEFINITION", "MENTION_ONLY", "REJECTED", "NONE")
                },
            },
        },
        "summary": {
            status: sum(row["status"] == status for row in requirements)
            for status in ("SATISFIED", "PARTIAL", "WRONG", "MISSING")
        },
    }


def _lexical_recall_supported(canonical: dict[str, Any], lexical: dict[str, Any]) -> bool:
    """Keep lexical recovery outside EMC's canonical-only Fact requirements."""
    if (
        canonical.get("owner_topic_id") == EMC_CANONICAL_ONLY_TOPIC
        and canonical.get("requirement_id") in EMC_CANONICAL_ONLY_REQUIREMENTS
    ):
        # A wrong/noisy sentence can satisfy three generic EMC keywords while
        # providing no source-owned positive canonical relation. Fail closed.
        return False
    return bool(
        canonical.get("status") == "MISSING"
        and lexical.get("status") == "SATISFIED"
        and lexical.get("source_span")
    )


def augment_requirement_evaluation(
    base: dict[str, Any],
    fact_anchor_evaluation: dict[str, Any],
) -> dict[str, Any]:
    """Add source-owned anchor requirements without weakening invariants."""
    output = dict(base)
    existing = {
        (row.get("owner_topic_id"), row.get("requirement_id"))
        for row in base.get("requirements", [])
    }
    lexical_rows = list(fact_anchor_evaluation.get("requirements", []))
    base_by_key = {
        (row.get("owner_topic_id"), row.get("requirement_id")): row
        for row in base.get("requirements", [])
    }
    comparisons = []
    for row in lexical_rows:
        key = (row.get("owner_topic_id"), row.get("requirement_id"))
        canonical = base_by_key.get(key)
        if canonical is None:
            continue
        recall_floor_applied = _lexical_recall_supported(canonical, row)
        comparisons.append({
            "owner_topic_id": key[0],
            "requirement_id": key[1],
            "lexical_status": row.get("status"),
            "canonical_status": canonical.get("status"),
            "selected_mode": (
                "lexical_recall_floor" if recall_floor_applied else "canonical_claim"
            ),
            "status_changed": row.get("status") != canonical.get("status"),
            "recall_floor_applied": recall_floor_applied,
        })
    enriched_base = []
    lexical_by_key = {
        (row.get("owner_topic_id"), row.get("requirement_id")): row
        for row in lexical_rows
    }
    for row in base.get("requirements", []):
        lexical = lexical_by_key.get(
            (row.get("owner_topic_id"), row.get("requirement_id"))
        )
        if lexical is None:
            enriched_base.append(row)
            continue
        recall_floor_applied = _lexical_recall_supported(row, lexical)
        enriched_base.append({
            **row,
            # A strong source-owned lexical match proves that the requirement
            # was addressed, but not that every canonical relation is correct.
            # Recover only PARTIAL; WRONG and SATISFIED remain exclusively
            # owned by deterministic relation/invariant evaluation.
            "status": "PARTIAL" if recall_floor_applied else row.get("status"),
            "importance": lexical.get("importance", row.get("importance", "normal")),
            "pass_required": lexical.get("pass_required", row.get("pass_required", False)),
            "requirement_text": lexical.get("requirement_text", row.get("requirement_text", "")),
            "source_span": lexical.get("source_span"),
            "source_spans": lexical.get("source_spans", []),
            "evidence_text": lexical.get("evidence_text", ""),
            "evidence_mode": (
                "canonical_claim+lexical_recall_floor"
                if recall_floor_applied else row.get("evidence_mode")
            ),
            "lexical_recall_floor_applied": recall_floor_applied,
            "keyword_explanation": lexical.get("keyword_explanation"),
        })
    output["requirements"] = enriched_base + [
        row for row in fact_anchor_evaluation.get("requirements", [])
        if (row.get("owner_topic_id"), row.get("requirement_id")) not in existing
    ]
    output["summary"] = {
        status: sum(row.get("status") == status for row in output["requirements"])
        for status in ("SATISFIED", "PARTIAL", "WRONG", "MISSING", "UNKNOWN")
    }
    output["canonical_promotion"] = {
        "comparison_count": len(comparisons),
        "status_change_count": sum(row["status_changed"] for row in comparisons),
        "canonical_selected_count": sum(
            not row["recall_floor_applied"] for row in comparisons
        ),
        "lexical_selected_count": sum(
            row["recall_floor_applied"] for row in comparisons
        ),
        "lexical_recall_floor_count": sum(
            row["recall_floor_applied"] for row in comparisons
        ),
        "comparisons": comparisons,
    }
    if fact_anchor_evaluation.get("keyword_explanation_evaluation") is not None:
        output["keyword_explanation_evaluation"] = fact_anchor_evaluation[
            "keyword_explanation_evaluation"
        ]
    return output


def requirement_scope_by_topic(
    fact_anchor_evaluation: dict[str, Any],
) -> dict[str, list[str]]:
    """Project question-selected anchor IDs into machine-contract scope."""
    output: dict[str, set[str]] = {}
    for row in fact_anchor_evaluation.get("requirements", []):
        topic_id = str(row.get("owner_topic_id") or "").strip()
        requirement_id = str(row.get("requirement_id") or "").strip()
        if topic_id and requirement_id:
            output.setdefault(topic_id, set()).add(requirement_id)
    return {key: sorted(value) for key, value in sorted(output.items())}
