"""Deterministic extraction of provider-neutral engineering claims.

The extractor may identify evidence, but it never assigns requirement states,
fatality, scores, or verdicts.  It uses global aliases and additive Topic
machine contracts; it does not special-case complete answer strings.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
import unicodedata
from pathlib import Path
from typing import Any, Iterable

from grading.evidence.canonical_grading_evidence import build_canonical_grading_evidence
from grading.scoring.deterministic_requirement_evaluator import load_machine_contracts
from grading.evidence.quantity_dimension_evaluator import extract_quantity_relation_evidence


VERSION = "canonical_claim_extractor_v1"
MARKER = "CANONICAL_CLAIM_EXTRACTOR_V1"
ROOT = Path(__file__).resolve().parents[2]
_SENTENCE = re.compile(r"[^\n!?。]+?(?:\.(?![A-Za-z0-9])|[!?。]|\n|$)")
_QUOTE = re.compile(r'["“”‘’「」『』](.*?)["“”‘’「」『』]')
_QUOTED_REPORT = re.compile(r"(?:라고|이라는|라는)\s*(?:주장|말|설명|견해)")
_REJECT = re.compile(
    r"(?:잘못|틀리(?:다|는|ㄴ|고|며)|부정확|오류(?:이|인|로|라는|라고)|성립하지\s*않|invalid|incorrect|wrong)",
    re.I,
)
_CORRECT = re.compile(r"(?:정정|올바르게|실제로(?:는)?|대신|correct(?:ly|ion)?)", re.I)
_NEGATE = re.compile(r"(?:하지\s*않|아니(?:다|며|고|라)|할\s*수\s*없|없(?:다|음)|불필요|불가능|not\b|never\b)", re.I)

_UNRELATED = re.compile(
    r"(?:무관하|(?:관계|관련)(?:가|이)?\s*없|unrelated\b|irrelevant\b)",
    re.I,
)
_DOUBLE_NEGATED_UNRELATED = re.compile(
    r"(?:무관하지\s*않|(?:관계|관련)(?:가|이)?\s*없지\s*않|not\s+(?:unrelated|irrelevant)\b)",
    re.I,
)
_CONDITION = re.compile(r"(?:경우|조건|에서는|일\s*때|when\b|if\b|under\b)", re.I)
_CLAUSE_BOUNDARY = re.compile(r";", re.I)
_NEW_KOREAN_SUBJECT = re.compile(r"^\s*[가-힣A-Za-z0-9·_-]{2,32}(?:은|는|이|가)\s")


def _latex_group(expression: str, start: int) -> tuple[str, int] | None:
    while start < len(expression) and expression[start].isspace():
        start += 1
    if start >= len(expression) or expression[start] != "{":
        return None
    depth = 1
    cursor = start + 1
    while cursor < len(expression) and depth:
        if expression[cursor] == "{":
            depth += 1
        elif expression[cursor] == "}":
            depth -= 1
        cursor += 1
    if depth:
        return None
    return expression[start + 1:cursor - 1], cursor


def _normalize_latex_expression(expression: str) -> str:
    output: list[str] = []
    cursor = 0
    while cursor < len(expression):
        if expression.startswith((r"\,", r"\;", r"\quad", r"\qquad"), cursor):
            command = next(
                command for command in (r"\qquad", r"\quad", r"\,", r"\;")
                if expression.startswith(command, cursor)
            )
            output.append(" ")
            cursor += len(command)
            continue
        if expression[cursor] != "\\":
            output.append(expression[cursor])
            cursor += 1
            continue
        command_match = re.match(r"\\([a-z]+)", expression[cursor:])
        if not command_match:
            output.append(expression[cursor])
            cursor += 1
            continue
        command = command_match.group(1)
        command_end = cursor + len(command_match.group(0))
        if command in {"sqrt", "mathrm", "text"}:
            argument = _latex_group(expression, command_end)
            if argument is not None:
                content, cursor = argument
                normalized = _normalize_latex_expression(content)
                output.append(f"sqrt({normalized})" if command == "sqrt" else normalized)
                continue
        elif command == "frac":
            numerator = _latex_group(expression, command_end)
            denominator = (
                _latex_group(expression, numerator[1])
                if numerator is not None else None
            )
            if numerator is not None and denominator is not None:
                output.append(
                    f"{_normalize_latex_expression(numerator[0])} / "
                    f"{_normalize_latex_expression(denominator[0])}"
                )
                cursor = denominator[1]
                continue
        replacements = {
            "delta": "delta ",
            "rho": "rho",
            "left": "",
            "right": "",
            "cdot": "*",
            "propto": "∝",
        }
        if command in replacements:
            output.append(replacements[command])
            cursor = command_end
        else:
            output.append(expression[cursor:command_end])
            cursor = command_end
    return "".join(output)


def _symbolic_flow_relation_claims(
    sentence: str,
    *,
    start: int,
    question_text: str,
    active_topics: set[str],
) -> dict[str, Any] | None:
    """Normalize explicit DP-flow equations into reviewable relation evidence.

    The parser recognizes a deliberately small symbolic grammar. It records
    only the relation visibly written; it does not infer density, geometry,
    discharge-coefficient, Reynolds, or standard-compliance assumptions.
    """
    topic_id = "flow_measurement_meter_principles_velocity_selection"
    if topic_id not in active_topics:
        return None
    context = _normalized(f"{question_text} {sentence}")
    if not any(term in context for term in (
        "차압", "differential pressure", "delta p", "Δp", "orifice",
    )):
        return None

    expression = _normalize_latex_expression(_normalized(sentence))
    expression = expression.replace("ρ", "rho")
    expression = expression.replace("∆", "delta ").replace("Δ", "delta ").replace("δ", "delta ").replace("√", "sqrt")
    expression = re.sub(r"sqrt(?=delta\s*p)", "sqrt ", expression)
    expression = re.sub(r"sqrt\s*\{\s*([^{}]+)\s*\}", r"sqrt(\1)", expression)
    expression = expression.replace("{", "(").replace("}", ")")
    expression = re.sub(r"(?<!\s)(sqrt\s*\()", r" \1", expression)
    expression = re.sub(r"sqrt\s+(delta\s*p)(?![a-z0-9_])", r"sqrt(\1)", expression)
    expression = re.sub(r"\s+", " ", expression)

    equation = re.search(
        r"(?<![a-z0-9_])q(?![a-z0-9_])\s*(?P<operator>∝|=|(?:is\s+)?proportional\s+to)\s*(?P<rhs>[^;.!?。\n]+)",
        expression,
        re.IGNORECASE,
    )
    if not equation:
        return None
    rhs = equation.group("rhs").strip()
    following_assignment = re.search(r"(?<![<>=])=(?![=<>])", rhs)
    if following_assignment:
        rhs = rhs[:following_assignment.start()].rstrip(" ,;:")
    square_root_pressure = re.search(
        r"sqrt\s*\(\s*(?:delta\s*)?p(?:ressure\s*difference)?"
        r"(?:\s*/\s*(?:rho|density))?\s*\)",
        rhs,
        re.IGNORECASE,
    )
    linear_rhs = re.sub(r"sqrt\s*\([^)]*\)", "", rhs, flags=re.IGNORECASE)
    linear_pressure = re.search(
        r"(?<![a-z0-9_])(?:delta\s*)?p(?:ressure\s*difference)?(?![a-z0-9_])",
        linear_rhs,
        re.IGNORECASE,
    )
    if square_root_pressure:
        relation_family = "square_root_pressure_difference"
    elif linear_pressure:
        relation_family = "linear_pressure_difference"
    else:
        return None

    return {
        "owner_topic_id": topic_id,
        "requirement_id": "flow_dp_primary_element_conditions",
        "relation_family": relation_family,
        "candidate_status": (
            "PARTIAL" if relation_family == "square_root_pressure_difference" else "WRONG"
        ),
        "source_text": sentence,
        "source_span": {"start": start, "end": start + len(sentence)},
        "dimension_check": "not_inferred",
        "unstated_conditions_inferred": False,
    }


def _normalized(value: str) -> str:
    return unicodedata.normalize("NFKC", str(value or "")).casefold()


def _load_aliases() -> dict[str, list[str]]:
    concepts = json.loads(
        (ROOT / "grading_ontology/engineering_concepts.json").read_text(encoding="utf-8")
    )
    quantities = json.loads(
        (ROOT / "grading_ontology/quantities.json").read_text(encoding="utf-8")
    )
    output: dict[str, list[str]] = {}
    for row in [*concepts.get("concepts", []), *quantities.get("quantities", [])]:
        concept_id = str(row.get("id") or "")
        values = [concept_id.replace("_", " "), *row.get("aliases", [])]
        output.setdefault(concept_id, [])
        for value in values:
            normalized = _normalized(value).strip()
            if normalized and normalized not in output[concept_id]:
                output[concept_id].append(normalized)
    return output


def _load_predicates() -> dict[str, list[str]]:
    payload = json.loads(
        (ROOT / "grading_ontology/canonical_predicates.json").read_text(encoding="utf-8")
    )
    return {
        row["id"]: [_normalized(value) for value in row.get("aliases", [])]
        for row in payload.get("predicates", [])
    }



def _valid_alias_occurrence(
    text: str,
    alias: str,
    start: int,
) -> bool:
    """Reject short ASCII aliases embedded in longer ASCII words."""
    if not (
        len(alias) <= 2
        and alias.isascii()
        and alias.isalnum()
    ):
        return True

    end = start + len(alias)
    before = text[start - 1] if start > 0 else ""
    after = text[end] if end < len(text) else ""

    left_embedded = before.isascii() and before.isalnum()
    right_embedded = after.isascii() and after.isalnum()

    return not (left_embedded or right_embedded)


def _find_alias(
    text: str,
    aliases: list[str],
    *,
    start_at: int = 0,
) -> tuple[int, int] | None:
    normalized = _normalized(text)
    matches = []

    for raw_alias in aliases:
        alias = _normalized(raw_alias)
        if not alias:
            continue

        # Technical aliases often vary only in whether a compound term is
        # written with a slash (for example ``signal/reference``) or a space.
        # Accept that punctuation variation without changing source offsets.
        slash_pattern = _slash_alias_pattern(alias) if "/" in alias else None

        cursor = max(0, start_at)

        while True:
            start = normalized.find(alias, cursor)
            if start < 0:
                break

            if _valid_alias_occurrence(normalized, alias, start):
                matches.append((start, start + len(alias)))
                break

            cursor = start + 1

        if slash_pattern is not None:
            for match in slash_pattern.finditer(normalized, max(0, start_at)):
                if _valid_alias_occurrence(normalized, match.group(0), match.start()):
                    matches.append((match.start(), match.end()))
                    break

    return min(
        matches,
        key=lambda row: (row[0], -(row[1] - row[0])),
    ) if matches else None


@lru_cache(maxsize=4096)
def _slash_alias_pattern(alias: str) -> re.Pattern[str] | None:
    """Compile slash/space variants once; alias lookup runs in hot paths."""
    slash_parts = re.split(r"[\s/]+", alias)
    if len(slash_parts) < 2:
        return None
    return re.compile(r"[/\s]+".join(re.escape(part) for part in slash_parts))


def _find_subject_alias(
    text: str,
    aliases: list[str],
    predicate_id: str | None = None,
) -> tuple[int, int] | None:
    normalized = _normalized(text)
    matches = []

    for raw_alias in aliases:
        alias = _normalized(raw_alias)
        if not alias:
            continue

        cursor = 0

        while True:
            start = normalized.find(alias, cursor)
            if start < 0:
                break

            if _valid_alias_occurrence(normalized, alias, start):
                matches.append((start, start + len(alias)))

            cursor = start + max(1, len(alias))

    if not matches:
        return None

    marked = [
        span for span in matches
        if _marked_as_subject(
            text, span, predicate_id=predicate_id
        )
    ]

    return min(
        marked or matches,
        key=lambda row: (row[0], -(row[1] - row[0])),
    )


def _assertion_context(text: str, fact_end: int) -> str:
    normalized = _normalized(text)
    correction = _CORRECT.search(normalized)
    if correction and fact_end >= correction.start():
        return "corrected"
    quote_ranges = [match.span(1) for match in _QUOTE.finditer(text)]
    if quote_ranges and any(start <= fact_end <= end for start, end in quote_ranges):
        return "rejected" if _REJECT.search(normalized) else "quoted"
    if _QUOTED_REPORT.search(normalized):
        return "rejected" if _REJECT.search(normalized) else "quoted"
    if _REJECT.search(normalized):
        return "rejected"
    return "asserted"


def _polarity(
    text: str,
    object_span: tuple[int, int],
    predicate_span: tuple[int, int],
    predicate_id: str,
) -> str:
    normalized = _normalized(text)
    predicate_text = normalized[predicate_span[0]:predicate_span[1]]
    # These predicates encode a negative surface relation as a positive
    # canonical fact ("does not replace" => supplements).  Do not invert the
    # claim merely because the predicate phrase itself contains negation.
    encoded_negative_relation = (
        predicate_id == "supplements" and "대체하지" in predicate_text
    )
    if predicate_id == "does_not_guarantee":
        # The canonical predicate itself encodes negation. A surface positive
        # "guarantees" claim contradicts it; its explicit negative form
        # supports it. Do not apply the sentence's negative marker twice.
        return "positive" if re.search(
            r"(?:보장하지|does\s+not\s+guarantee|never\s+guarantee)",
            predicate_text,
            re.I,
        ) else "negative"
    if predicate_id == "distinct_from":
        relation_window = normalized[
            min(predicate_span[0], object_span[0]):
            max(predicate_span[1], object_span[1]) + 12
        ]
        if re.search(
            r"(?:구분되\s*지|다르\s*지\s*않|동일(?:하|하다고)\s*(?:아니|않)|"
            r"not\s+(?:distinct|different)|same\b)",
            relation_window,
            re.I,
        ):
            return "negative"
        if re.search(r"(?:구분되|다르|distinct|different)", predicate_text, re.I):
            return "positive"
    if encoded_negative_relation:
        return "positive"
    relation_start = min(predicate_span[0], object_span[0])
    relation_end = max(predicate_span[1], object_span[1]) + 12
    window = normalized[relation_start:relation_end]
    # In "A가 아니라 B" the object B is the adopted correction.
    not_but = normalized.find("아니라")
    if not_but >= 0 and object_span[0] > not_but:
        return "positive"
    if _DOUBLE_NEGATED_UNRELATED.search(window):
        return "positive"
    return "negative" if _NEGATE.search(window) or _UNRELATED.search(window) else "positive"


def _conditions(
    text: str,
    aliases: dict[str, list[str]],
    excluded: set[str],
) -> list[str]:
    if not _CONDITION.search(_normalized(text)):
        return []
    return sorted(
        concept_id for concept_id, values in aliases.items()
        if concept_id not in excluded and _find_alias(text, values) is not None
    )


def _same_clause(
    text: str,
    subject_span: tuple[int, int],
    object_span: tuple[int, int],
) -> bool:
    start = min(subject_span[1], object_span[1])
    end = max(subject_span[0], object_span[0])
    return not _CLAUSE_BOUNDARY.search(_normalized(text)[start:end])


def _marked_as_subject(
    text: str,
    span: tuple[int, int],
    *,
    predicate_id: str | None = None,
) -> bool:
    """Return whether an occurrence can own a following coordinated relation."""
    tail = _normalized(text)[span[1]:span[1] + 12]
    markers = r"은|는|이(?!며)|가|:"
    if predicate_id == "applies_to":
        markers += r"|을|를"
    return re.match(rf"\s*(?:{markers})", tail) is not None


def _object_before_subject_allowed(
    text: str,
    subject_span: tuple[int, int],
    object_span: tuple[int, int],
    predicate_id: str,
) -> bool:
    """Recognize Korean ``object에는 subject를 적용`` word order."""
    if object_span[0] >= subject_span[0]:
        return False
    normalized = _normalized(text)
    object_tail = normalized[object_span[1]:subject_span[0]]
    subject_tail = normalized[subject_span[1]:subject_span[1] + 8]
    if predicate_id == "mapped_from":
        return bool(
            re.search(r"(?:구간)?(?:으)?로", object_tail)
            and re.match(r"\s*(?:은|는|이|가|을|를)", subject_tail)
        )
    if predicate_id == "derived_from":
        return bool(
            re.search(r"(?:적용\s*후|로부터|기반|이용)", object_tail)
            and re.match(r"\s*(?:은|는|이|가|을|를)", subject_tail)
        )
    if predicate_id == "allocated_to":
        return bool(
            re.search(r"(?:에|에게)(?:는)?", object_tail)
            and re.match(r"\s*(?:목표)?\s*(?:은|는|이|가|을|를)", subject_tail)
        )
    if predicate_id != "applies_to":
        return False
    return bool(
        re.search(r"(?:에|에서)(?:는)?", object_tail)
        and re.match(r"\s*(?:은|는|이|가|을|를)", subject_tail)
    )


def _find_ratio_object_span(
    text: str,
    aliases: list[str],
) -> tuple[int, int] | None:
    """Ground a ratio object from its existing ``numerator/denominator`` alias.

    This recognizes the same ordered components when prose says that one
    frequency is divided by another. It does not infer component aliases or
    reverse the ratio.
    """
    normalized = _normalized(text)
    for alias in aliases:
        parts = re.split(r"\s*/\s*", _normalized(alias), maxsplit=1)
        if len(parts) != 2 or not all(part.strip() for part in parts):
            continue
        left_alias, right_alias = (part.strip().replace("_", " ") for part in parts)
        left = _find_alias(normalized, [left_alias])
        right = _find_alias(normalized, [right_alias])
        if left and right and left[1] <= right[0]:
            return left[0], right[1]
    return None


def _target_probability_product_claim(
    sentence: str,
    *,
    start: int,
    aliases: dict[str, list[str]],
    ratio_facts: set[tuple[str, str]],
) -> dict[str, Any] | None:
    """Ground an explicit product of an approved target-ratio operand pair."""
    if not ratio_facts:
        return None
    assignment = re.search(
        r"(?<![\w])(?:pfd_?avg[_ ]target|(?:target[_ ]|목표\s*)pfd_?avg)\s*=\s*"
        r"([a-z][a-z0-9_]*)\s*(?:[*×·])\s*([a-z][a-z0-9_]*)"
        r'(?=\s*(?:$|[.!?。;“”"’」』]|(?:으?로)\s*계산(?:한다|합니다|하였다)))',
        sentence,
        re.IGNORECASE,
    )
    if not assignment:
        return None
    operands = sorted(value.casefold() for value in assignment.groups())
    owners = {
        (owner, object_id)
        for owner, object_id in ratio_facts
        for alias in aliases.get(object_id, [])
        if (ratio := re.fullmatch(r"([a-z][a-z0-9_]*)\s*/\s*([a-z][a-z0-9_]*)", alias))
        and sorted(ratio.groups()) == operands
    }
    if len(owners) != 1:
        return None
    owner, object_id = next(iter(owners))
    return {
        "subject": "target_probability",
        "predicate": "derived_by_ratio",
        "object": object_id,
        "polarity": "negative",
        "conditions": [],
        "assertion_context": _assertion_context(sentence, assignment.end()),
        "source_text": sentence,
        "source_span": {"start": start, "end": start + len(sentence)},
        "requirement_refs": [],
        "qualifiers": {"owner_topic_id": owner, "context_inferred_subject": False},
        "extraction_confidence": 1.0,
    }


def extract_canonical_claim_evidence(
    answer_text: str,
    *,
    question_text: str = "",
    topic_ids: Iterable[str] | None = None,
) -> dict[str, Any]:
    """Extract explicit contract relations and preserve unresolved spans."""
    aliases = _load_aliases()
    predicates = _load_predicates()
    contracts = load_machine_contracts(topic_ids)
    quantity_document = extract_quantity_relation_evidence(
        answer_text, question_text=question_text,
    )
    claims = [dict(row) for row in quantity_document["claims"]]
    unresolved: list[dict[str, Any]] = []

    facts = [
        (contract["owner_topic_id"], fact)
        for contract in contracts
        for fact in contract["facts"]
    ]
    target_ratio_facts = {
        (owner, fact["object"])
        for owner, fact in facts
        if (fact["subject"], fact["predicate"], fact["polarity"])
        == ("target_probability", "derived_by_ratio", "positive")
    }
    relation_subjects = sorted({
        (owner_topic_id, fact["subject"], fact["predicate"])
        for owner_topic_id, fact in facts
    })
    subject_owners: dict[str, str] = {}
    for owner_topic_id, subject_id, _ in relation_subjects:
        subject_owners.setdefault(subject_id, owner_topic_id)
    predicate_objects: dict[str, set[str]] = {}
    for _, fact in facts:
        predicate_objects.setdefault(fact["predicate"], set()).add(fact["object"])
    previous_subject_id: str | None = None
    previous_sentence_end = 0
    active_topics = {str(topic).strip() for topic in (topic_ids or []) if str(topic).strip()}
    symbolic_formula_candidates: list[dict[str, Any]] = []
    for sentence_match in _SENTENCE.finditer(answer_text):
        sentence = sentence_match.group(0)
        gap_since_previous = answer_text[previous_sentence_end:sentence_match.start()]
        symbolic_candidate = _symbolic_flow_relation_claims(
            sentence,
            start=sentence_match.start(),
            question_text=question_text,
            active_topics=active_topics,
        )
        if symbolic_candidate:
            symbolic_formula_candidates.append(symbolic_candidate)
        sentence_claim_count = int(symbolic_candidate is not None)
        product_claim = _target_probability_product_claim(
            sentence, start=sentence_match.start(), aliases=aliases,
            ratio_facts=target_ratio_facts,
        )
        if product_claim is not None:
            claims.append(product_claim)
            sentence_claim_count += 1
        explicit_subject_ids = {
            subject_id for _, subject_id, _ in relation_subjects
            if _find_alias(sentence, aliases.get(subject_id, [])) is not None
        }
        concept_ids_present = {
            concept_id for concept_id, values in aliases.items()
            if _find_alias(sentence, values) is not None
        }
        marked_concepts = {
            concept_id for concept_id in concept_ids_present
            if (span := _find_subject_alias(sentence, aliases[concept_id]))
            and _marked_as_subject(sentence, span)
        }
        correction_subject_allowed = bool(
            previous_subject_id
            and _CORRECT.search(_normalized(sentence))
            and not marked_concepts
            and not _NEW_KOREAN_SUBJECT.match(sentence)
            and "\n" not in gap_since_previous
        )
        inherited_subject_id = (
            previous_subject_id
            if correction_subject_allowed
            or (
                not explicit_subject_ids
                and not marked_concepts
                and not _NEW_KOREAN_SUBJECT.match(sentence)
                and "\n" not in gap_since_previous
            )
            else None
        )
        for owner_topic_id, subject_id, predicate_id in relation_subjects:
            subject_span = _find_subject_alias(
                sentence, aliases.get(subject_id, []), predicate_id,
            )
            subject_inherited = False
            if (
                subject_span is None
                and subject_id == inherited_subject_id
                and (
                    predicate_id in {"qualified_by", "requires"}
                    or (_CORRECT.search(_normalized(sentence)) and subject_id == previous_subject_id)
                )
            ):
                # A short continuation may omit the already explicit subject.
                # Carry one unambiguous subject for qualifications and for an
                # explicitly marked correction of that same preceding claim.
                # Do not inherit a subject into an unrelated new assertion.
                subject_span = (0, 0)
                subject_inherited = True
            if not subject_span:
                continue
            predicate_span = _find_alias(
                sentence,
                predicates.get(predicate_id, []),
                start_at=subject_span[1],
            )
            if not predicate_span:
                continue
            object_matches = []
            for object_id in sorted(predicate_objects.get(predicate_id, set())):
                object_span = _find_alias(
                    sentence, aliases.get(object_id, []),
                    start_at=subject_span[1] if predicate_id == "proportional_to" else 0,
                )
                if not object_span and predicate_id == "derived_by_ratio":
                    object_span = _find_ratio_object_span(
                        sentence, aliases.get(object_id, []),
                    )
                if (
                    not object_span
                    or (predicate_id == "distinct_from" and object_id == subject_id)
                    or subject_span[0] > predicate_span[0]
                    or (
                        subject_span[0] > object_span[0]
                        and not _object_before_subject_allowed(
                            sentence, subject_span, object_span, predicate_id,
                        )
                    )
                    or not _same_clause(sentence, subject_span, object_span)
                ):
                    continue
                # In a coordinated sentence ("Verification ... and Validation ..."),
                # the nearest compatible subject owns the later object.  This
                # prevents an earlier subject from stealing another clause's
                # relation without relying on a language-specific conjunction.
                compatible_subjects = []
                for _, candidate_subject, candidate_predicate in relation_subjects:
                    if candidate_predicate != predicate_id:
                        continue
                    if predicate_id == "distinct_from" and candidate_subject == object_id:
                        continue
                    candidate_span = _find_subject_alias(
                        sentence, aliases.get(candidate_subject, []), predicate_id,
                    )
                    if (
                        candidate_span
                        and candidate_span[1] <= predicate_span[0]
                        and _marked_as_subject(
                            sentence, candidate_span, predicate_id=predicate_id,
                        )
                    ):
                        compatible_subjects.append((candidate_span[0], candidate_subject))
                if compatible_subjects and max(compatible_subjects)[1] != subject_id:
                    continue
                object_matches.append((object_id, object_span))
            # One surface phrase owns one canonical object. Prefer the longest
            # alias span ("module interface" over the nested word "module").
            selected_objects: list[tuple[str, tuple[int, int]]] = []
            for object_id, object_span in sorted(
                object_matches,
                key=lambda row: (-(row[1][1] - row[1][0]), row[1][0], row[0]),
            ):
                if any(
                    object_span[0] < kept_span[1]
                    and object_span[1] > kept_span[0]
                    for _, kept_span in selected_objects
                ):
                    continue
                selected_objects.append((object_id, object_span))
            for object_id, object_span in sorted(selected_objects):
                observed_polarity = _polarity(
                    sentence, object_span, predicate_span, predicate_id
                )
                context = _assertion_context(sentence, max(subject_span[1], object_span[1]))
                claims.append({
                    "subject": subject_id,
                    "predicate": predicate_id,
                    "object": object_id,
                    "polarity": observed_polarity,
                    "conditions": _conditions(
                        sentence, aliases, {subject_id, object_id},
                    ),
                    "assertion_context": context,
                    "source_text": sentence,
                    "source_span": {
                        "start": sentence_match.start(),
                        "end": sentence_match.end(),
                    },
                    "requirement_refs": [],
                    "qualifiers": {
                        "owner_topic_id": owner_topic_id,
                        "context_inferred_subject": subject_inherited,
                    },
                    "extraction_confidence": 0.8 if subject_inherited else 1.0,
                })
                sentence_claim_count += 1
        relation_subject_ids = {subject_id for _, subject_id, _ in relation_subjects}
        marked_relation_subjects = marked_concepts & relation_subject_ids
        previous_subject_id = (
            next(iter(marked_relation_subjects))
            if len(marked_relation_subjects) == 1 and not sentence.endswith("\n")
            else next(iter(explicit_subject_ids))
            if len(explicit_subject_ids) == 1 and not sentence.endswith("\n")
            else None
        )
        previous_sentence_end = sentence_match.end()
        if concept_ids_present and sentence_claim_count == 0:
            for subject_id in sorted(concept_ids_present & set(subject_owners)):
                claims.append({
                    "subject": subject_id,
                    "predicate": "mentioned",
                    "object": "unspecified_detail",
                    "polarity": "positive",
                    "conditions": [],
                    "assertion_context": _assertion_context(sentence, len(sentence)),
                    "source_text": sentence,
                    "source_span": {
                        "start": sentence_match.start(),
                        "end": sentence_match.end(),
                    },
                    "requirement_refs": [],
                    "qualifiers": {"owner_topic_id": subject_owners[subject_id]},
                    "extraction_confidence": 1.0,
                })
        if concept_ids_present and sentence_claim_count == 0 and not any(
            row["source_span"] == {
                "start": sentence_match.start(), "end": sentence_match.end(),
            }
            for row in quantity_document["claims"]
        ):
            unresolved.append({
                "start": sentence_match.start(),
                "end": sentence_match.end(),
                "source_text": sentence,
                "concept_candidates": sorted(concept_ids_present),
            })

    # Equivalent parser paths may produce the same relation. Keep one stable row.
    unique: dict[tuple[Any, ...], dict[str, Any]] = {}
    for claim in claims:
        key = (
            claim["source_span"]["start"], claim["source_span"]["end"],
            claim["subject"], claim["predicate"], claim["object"],
            claim.get("polarity", "positive"),
            claim.get("assertion_context", "asserted"),
        )
        unique.setdefault(key, claim)
    document = build_canonical_grading_evidence(
        question_text=question_text,
        answer_text=answer_text,
        source={
            "mode": "deterministic_parser",
            "resolver_id": "canonical_claim_extractor",
            "resolver_version": "1",
        },
        claims=list(unique.values()),
    )
    return {
        "version": VERSION,
        "marker": MARKER,
        "provider_calls": 0,
        "llm_verdict_authority": 0,
        "canonical_evidence": document,
        "symbolic_formula_candidates": symbolic_formula_candidates,
        "unresolved_spans": unresolved,
        "extraction_complete": not unresolved,
    }
