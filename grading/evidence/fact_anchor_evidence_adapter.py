"""Deterministic Topic Pack Fact Anchor evidence and requirement adapter."""

from __future__ import annotations

import json
import math
import re
import unicodedata
from functools import lru_cache
from pathlib import Path
from typing import Any, Iterable

from grading.rubrics.rubric_registry import normalize_text

from .cavitation_flashing_anchor_policy import select_cavitation_only_scope
from .iiot_smart_factory_anchor_policy import select_smart_factory_overview_scope
from .fact_anchor_domain_policies import (
    EMC_CANONICAL_ONLY_REQUIREMENTS,
    EMC_CANONICAL_ONLY_TOPIC,
    apply_anchor_domain_policy,
    is_canonical_only_requirement,
)
from .fact_anchor_scoring_exclusions import excluded_from_scoring
from .keyword_explanation_evaluator import evaluate_anchor_keyword_explanation
from .priority_anchor_relations import relation_evidence
from .process_control_loop_anchor_policy import select_process_control_loop_scope
from .rbd_importance_redundancy_anchor_policy import (
    evaluate_rbd_importance_subrequirements,
    select_rbd_importance_redundancy_scope,
)
from .thermocouple_cjc_anchor_policy import (
    evaluate_thermocouple_cjc_subrequirements,
    select_thermocouple_cjc_scope,
)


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
_EXPLANATORY_SENTENCE_RE = re.compile(
    r"(?:다\b|한다|된다|이다|있다|없다|준다|않는다|않고|않으며|필요하|발생하|변하|"
    r"정하|확인하|적용하|검증하|선정하|검토하|결정하|제거하|유발하|증가하|감소하|"
    r"비례하|반비례하|유지하|변환하|"
    r"\b(?:is|are|was|were|causes?|increases?|decreases?|requires?|depends?|means?)\b)",
    re.IGNORECASE,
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


_ENGINEERING_UNIT_RE = (
    r"ma|mv|kv|kw|mw|khz|mhz|hz|ohm|psig|psia|psi|bar|kpa|mpa|pa|"
    r"mm|cm|km|ms|us|ns|min|hr|rpm|db|ppm|ppb|lpm|gpm|v|a|w|m|s|c|k|f"
)
_NUMERIC_RANGE_UNIT_RE = re.compile(
    rf"(?<![0-9a-z])(\d+(?:\.\d+)?)\s*[~～–—−-]\s*(\d+(?:\.\d+)?)(?:\s*({_ENGINEERING_UNIT_RE}))?(?![0-9a-z가-힣])",
    re.IGNORECASE,
)
_NUMERIC_UNIT_SPACE_RE = re.compile(
    rf"(?<![0-9a-z])(\d+(?:\.\d+)?)\s+({_ENGINEERING_UNIT_RE})(?![0-9a-z가-힣])",
    re.IGNORECASE,
)


def _tokens(value: str) -> set[str]:
    normalized = _normalize(value)
    range_tokens: set[str] = set()

    def _collect_range(match: re.Match[str]) -> str:
        lo, hi, unit = match.group(1), match.group(2), match.group(3) or ""
        range_tokens.add(f"{lo}-{hi}{unit.casefold()}")
        return " "

    remainder = _NUMERIC_RANGE_UNIT_RE.sub(_collect_range, normalized)
    remainder = _NUMERIC_UNIT_SPACE_RE.sub(lambda m: f"{m.group(1)}{m.group(2).casefold()}", remainder)
    tokens = {
        token for token in re.findall(r"[0-9a-zㄱ-ㆎ가-힣]+", remainder)
        if len(token) >= 2
    }
    return tokens | range_tokens


def _term_present(term: str, normalized_answer: str) -> bool:
    """Match an authored concept term, tolerating OCR/spacing variation."""
    if term in normalized_answer:
        return True
    compact_term = re.sub(r"[\s·ㆍ•_~～–—−-]+", "", term)
    if len(compact_term) < 4:
        return False
    compact_answer = re.sub(r"[\s·ㆍ•_~～–—−-]+", "", normalized_answer)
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


def _strip_question_echo_headings(answer_text: str, question_text: str) -> str:
    """Drop short non-explanatory lines that merely echo the question prompt."""
    if not question_text or not question_text.strip():
        return answer_text
    question_tokens = _tokens(question_text) - STOP_TOKENS
    if not question_tokens:
        return answer_text
    kept_lines: list[str] = []
    for line in answer_text.splitlines():
        stripped = line.strip()
        if stripped and len(stripped) <= 120 and not _EXPLANATORY_SENTENCE_RE.search(stripped):
            line_tokens = _tokens(stripped) - STOP_TOKENS
            matched_question_tokens = line_tokens & question_tokens
            if len(line_tokens) >= 5 and len(matched_question_tokens) >= 4:
                overlap = len(matched_question_tokens) / len(line_tokens)
                if overlap >= 0.6:
                    continue
        kept_lines.append(line)
    return "\n".join(kept_lines)


_PROMPT_CONDITION_HEADER_RE = re.compile(
    r"^\s*(?:답안\s*작성\s*조건|작성\s*조건|답안\s*조건|평가\s*조건|유의\s*사항)\s*[:：]?\s*$"
)
_IMPERATIVE_EXAM_DIRECTIVE_RE = re.compile(
    r"(?:설명|제시|기술|논|포함|비교|서술|작성|구분|검토|평가|도출|산정|정리)"
    r"(?:하여\s*(?:설명|제시|기술|서술|논|비교))?"
    r"(?:하시오|하십시오|하라)\s*[.!?]?\s*$"
)


def _is_exam_directive_line(line: str) -> bool:
    stripped = line.strip()
    return bool(
        stripped
        and (
            _PROMPT_CONDITION_HEADER_RE.match(stripped)
            or _IMPERATIVE_EXAM_DIRECTIVE_RE.search(stripped)
        )
    )


def _strip_exam_directives(answer_text: str) -> str:
    """Drop prompt condition headers and imperative exam-directive lines."""
    return "\n".join(
        line for line in answer_text.splitlines()
        if not _is_exam_directive_line(line)
    )


@lru_cache(maxsize=1)
def _ontology_concept_alias_keys() -> frozenset[str]:
    concepts_path = ROOT / "grading_ontology/engineering_concepts.json"
    if not concepts_path.is_file():
        return frozenset()
    payload = json.loads(concepts_path.read_text(encoding="utf-8"))
    keys: set[str] = set()
    for row in payload.get("concepts", []):
        for alias in row.get("aliases", []):
            alias_key = normalize_text(str(alias))
            if len(alias_key) >= 4:
                keys.add(alias_key)
    return frozenset(keys)


@lru_cache(maxsize=256)
def _topic_ontology_anchor_aliases(topic_id: str) -> tuple[tuple[str, str], ...]:
    anchor_path = ROOT / "rubrics/topic_packs" / topic_id / "fact_anchor.json"
    if not anchor_path.is_file():
        return ()
    alias_keys = _ontology_concept_alias_keys()
    if not alias_keys:
        return ()
    anchors = json.loads(anchor_path.read_text(encoding="utf-8")).get("anchors", [])
    pairs: list[tuple[str, str]] = []
    for anchor in anchors:
        anchor_id = str(anchor.get("anchor_id") or anchor.get("id") or "").strip()
        if not anchor_id or excluded_from_scoring(topic_id=topic_id, anchor_id=anchor_id):
            continue
        terms = anchor.get("core_terms") or anchor.get("keywords") or []
        term_keys = {normalize_text(str(term)) for term in terms if str(term).strip()}
        for alias_key in sorted(alias_keys & term_keys):
            pairs.append((alias_key, anchor_id))
    return tuple(pairs)


def _ontology_owned_anchor_ids(topic_id: str, question_text: str) -> set[str]:
    normalized_question = normalize_text(question_text)
    if not normalized_question:
        return set()
    return {
        anchor_id
        for alias_key, anchor_id in _topic_ontology_anchor_aliases(topic_id)
        if alias_key in normalized_question
    }


def _derived_anchor_scope(topic_path: Path, question_text: str) -> tuple[set[str], dict[str, Any]]:
    """Derive a bounded anchor set from question-owned concept terms."""
    anchor_path = topic_path / "fact_anchor.json"
    if not anchor_path.is_file():
        return set(), {"mode": "scope_unresolved", "reason": "fact_anchor_unavailable"}
    payload = json.loads(anchor_path.read_text(encoding="utf-8"))
    normalized_question = _normalize(question_text)
    question_tokens = _tokens(normalized_question) - STOP_TOKENS
    ontology_anchor_ids = _ontology_owned_anchor_ids(topic_path.name, question_text)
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
    if not ranked and not ontology_anchor_ids:
        return set(), {
            "mode": "scope_unresolved",
            "reason": "no_question_owned_anchor_evidence",
        }
    ranked.sort(reverse=True)
    best_strength, best_similarity, _, _ = ranked[0] if ranked else (0, 0.0, 0, "")
    selected = [
        row for row in ranked
        if row[0] >= max(1, best_strength - 1)
        or row[1] >= max(0.12, best_similarity * 0.65)
    ][:12]
    selected_ids = {row[3] for row in selected}
    for anchor_id in sorted(ontology_anchor_ids):
        if anchor_id not in selected_ids:
            if len(selected_ids) >= 12:
                for row in reversed(selected):
                    if row[3] not in ontology_anchor_ids:
                        selected_ids.remove(row[3])
                        break
            if len(selected_ids) < 12:
                selected_ids.add(anchor_id)
    return selected_ids, {
        "mode": "derived_question_contract",
        "reason": "bounded_anchor_term_projection",
        "best_similarity": round(best_similarity, 6),
        "selected_anchor_count": len(selected_ids),
    }


_CV_DEFINITION_TOPIC_ID = "control_valve_sizing_cv_kv_reynolds_liquid_selection"
_CV_DEFINITION_ANCHORS = frozenset({
    "cv_flow_capacity_physical_meaning",
    "cv_reference_definition_us_units",
    "basic_nonchoked_liquid_flow_relation",
    "required_vs_rated_coefficient",
})
_CV_SPECIALIZED_EN_CUE_RE = re.compile(
    r"(?<![a-z])(?:kv|fp|fr|reynolds|small[\s-]*flow|reducer|expander|"
    r"cavitation|flashing|choked|oversized|undersized|minimum|normal|maximum)(?![a-z])"
)
_CV_SPECIALIZED_KO_TERMS = (
    "점도", "극저유량", "캐비테이션", "플래싱", "초크", "과대", "과소",
)


_PID_TOPIC_ID = "pid_controller_tuning_sequence_gain_effects"
_PID_ACTION_SCOPE_ANCHORS = frozenset({
    "pid_controller_definition",
    "p_action_effect",
    "i_action_effect",
    "d_action_effect",
    "pi_controller_common_in_process_control",
})
_PID_RESPONSE_CUE_RE = re.compile(r"응답|안정성|비례|적분|미분|영향|성능")
_PID_TUNING_ORDER_RE = re.compile(r"튜닝\s*순서|tuning\s*sequence|조정\s*순서")


def _select_pid_action_effects_scope(topic_id: str, question_text: str) -> set[str] | None:
    if topic_id != _PID_TOPIC_ID or not question_text:
        return None
    normalized = _normalize(question_text)
    if (
        re.search(r"(?<![a-z])pid(?![a-z])", normalized)
        and _PID_RESPONSE_CUE_RE.search(normalized)
        and not _PID_TUNING_ORDER_RE.search(normalized)
    ):
        return set(_PID_ACTION_SCOPE_ANCHORS)
    return None


def _select_cv_definition_scope(topic_id: str, question_text: str) -> set[str] | None:
    if topic_id != _CV_DEFINITION_TOPIC_ID:
        return None
    normalized = _normalize(question_text)
    mentions_cv = bool(
        re.search(r"(?<![a-z])cv(?![a-z])", normalized)
        or any(term in normalized for term in ("valve flow coefficient", "밸브 유량계수", "밸브 계수"))
    )
    if not mentions_cv:
        return None
    if _CV_SPECIALIZED_EN_CUE_RE.search(normalized) or any(
        term in normalized for term in _CV_SPECIALIZED_KO_TERMS
    ):
        return None
    return set(_CV_DEFINITION_ANCHORS)


def _required_anchor_ids(topic_path: Path, question_text: str) -> tuple[set[str] | None, dict[str, Any]]:
    """Select the closest explicit question contract, if the Topic Pack owns one."""
    model_answer_path = topic_path / "model_answer.json"
    if not question_text:
        return None, {"mode": "all_anchors", "reason": "question_contract_unavailable"}
    tc_cjc_scope = select_thermocouple_cjc_scope(topic_path.name, question_text)
    if tc_cjc_scope is not None:
        return tc_cjc_scope, {
            "mode": "explicit_question_contract",
            "reason": "thermocouple_cjc_granular_scope",
            "selected_anchor_count": len(tc_cjc_scope),
        }
    rbd_scope = select_rbd_importance_redundancy_scope(topic_path.name, question_text)
    if rbd_scope is not None:
        return rbd_scope
    cv_scope = _select_cv_definition_scope(topic_path.name, question_text)
    if cv_scope is not None:
        return cv_scope, {
            "mode": "explicit_question_contract",
            "reason": "cv_definition_granular_scope",
            "selected_anchor_count": len(cv_scope),
            "pass_required_anchor_ids": [],
        }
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
        pcl_scope = select_process_control_loop_scope(topic_path.name, question_text)
        if pcl_scope is not None:
            return pcl_scope, {
                "mode": "explicit_question_contract",
                "reason": "process_control_loop_granular_scope",
                "selected_anchor_count": len(pcl_scope),
                "pass_required_anchor_ids": [],
                "best_pattern_similarity": round(similarity, 6),
            }
        pid_scope = _select_pid_action_effects_scope(topic_path.name, question_text)
        if pid_scope is not None:
            return pid_scope, {
                "mode": "explicit_question_contract",
                "reason": "pid_action_effects_granular_scope",
                "selected_anchor_count": len(pid_scope),
                "pass_required_anchor_ids": [],
                "best_pattern_similarity": round(similarity, 6),
            }
        cav_scope = select_cavitation_only_scope(topic_path.name, question_text)
        if cav_scope is not None:
            return cav_scope, {
                "mode": "explicit_question_contract",
                "reason": "cavitation_only_granular_scope",
                "selected_anchor_count": len(cav_scope),
                "pass_required_anchor_ids": [],
                "best_pattern_similarity": round(similarity, 6),
            }
        sf_scope = select_smart_factory_overview_scope(topic_path.name, question_text)
        if sf_scope is not None:
            return sf_scope, {
                "mode": "explicit_question_contract",
                "reason": "smart_factory_overview_granular_scope",
                "selected_anchor_count": len(sf_scope),
                "pass_required_anchor_ids": [],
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
    skip_exam_directives: bool = True,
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
        if skip_exam_directives and _is_exam_directive_line(content):
            start += len(line)
            continue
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
    "accuracy_factors": ("정확도 영향", "정확도에 영향을", "정확도에 미치는 영향", "정확도 요인", "오차 요인", "accuracy factor", "accuracy-affecting"),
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
    normalized_for_impact = re.sub(
        r"(?:측정\s*)?정확도에\s*미치는\s*영향", " ", normalized,
    )
    requested = [
        facet for facet, cues in _QUESTION_REQUEST_FACETS.items()
        if any(
            cue in (normalized_for_impact if facet == "impact" else normalized)
            for cue in cues
        )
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


def evaluate_fact_anchor_requirements(
    *,
    answer_text: str,
    topic_ids: Iterable[str],
    question_text: str = "",
    claims: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    lexical_answer = _strip_exam_directives(
        _strip_question_echo_headings(answer_text, question_text)
    )
    normalized_answer = _normalize(lexical_answer)
    compact_answer = re.sub(r"[\s·_-]+", "", normalized_answer)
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
                token
                for token in anchor_tokens
                if token in normalized_answer
                or (len(token) >= 4 and token in compact_answer)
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
            domain_policy = apply_anchor_domain_policy(
                topic_id, anchor_id, answer_text, status,
            )
            if domain_policy is not None:
                status = domain_policy.status
            evidence_terms = list(dict.fromkeys([*matched, *matched_tokens]))
            spans = (
                []
                if (domain_policy is not None and domain_policy.clear_spans)
                else list(domain_policy.spans)
                if (domain_policy is not None and domain_policy.spans is not None)
                else _source_spans(
                    answer_text, evidence_terms,
                    reference_text=str(anchor.get("statement") or anchor.get("claim") or ""),
                )
            )
            if (
                domain_policy is not None
                and domain_policy.clear_spans_on_missing
                and status == "MISSING"
            ):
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
            req_row: dict[str, Any] = {
                "owner_topic_id": topic_id,
                "requirement_id": anchor_id,
                # This is the approved source-owned requirement description,
                # not a learner quotation or a new scoring criterion.
                "requirement_text": str(anchor.get("statement") or anchor.get("claim") or ""),
                "status": status,
                "evidence_mode": (
                    domain_policy.evidence_mode
                    if (domain_policy is not None and domain_policy.evidence_mode)
                    else "bounded_priority_anchor_relation"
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
            }
            if domain_policy is not None and domain_policy.metadata:
                req_row.update(domain_policy.metadata)
            requirements.append(req_row)
        existing_ids = {
            str(row.get("requirement_id") or "")
            for row in requirements
            if row.get("owner_topic_id") == topic_id
        }
        requirements.extend(
            evaluate_thermocouple_cjc_subrequirements(
                topic_id, question_text, answer_text, existing_ids,
            )
        )
        requirements.extend(
            evaluate_rbd_importance_subrequirements(
                topic_id, question_text, answer_text, existing_ids,
            )
        )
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
    """Keep lexical recovery outside registered canonical-only Fact requirements."""
    if is_canonical_only_requirement(
        canonical.get("owner_topic_id"),
        canonical.get("requirement_id"),
    ):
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
        enriched_row = {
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
        }
        for meta_key in (
            "evidence_level",
            "concept_detected",
            "technical_correctness",
            "detected_terms",
            "sub_evidence",
            "asr_candidates_used",
            "evidence_recall_notes",
            "alignment_metrics",
            "linkage_stages",
        ):
            if meta_key in lexical:
                enriched_row[meta_key] = lexical[meta_key]
        enriched_base.append(enriched_row)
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
