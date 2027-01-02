"""Deterministic, ontology-driven engineering relation invariants."""

from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path
from typing import Any, Iterable


VERSION = "engineering_invariant_evaluator_v1"
MARKER = "ENGINEERING_INVARIANT_EVALUATION_V1"
ROOT = Path(__file__).resolve().parents[2]
ONTOLOGY = ROOT / "grading_ontology"
_UNIT = re.compile(r"[^\n.!?。]+(?:\n|[.!?。]|$)")
_CORRECTION = re.compile(
    r"(?:잘못된\s*(?:예|주장)|오류\s*(?:예|주장)|혼동(?:하면|해서는)\s*안|"
    r"대체하지\s*않|자동으로\s*(?:줄어들|감소하)지\s*않|"
    r"분류하지\s*않|서로\s*구분|다른\s*분류축|별도로?\s*(?:평가|검증|수행)|"
    r"incorrect\s+example|must\s+not|does\s+not\s+replace)",
    re.IGNORECASE,
)


def _normalized(value: str) -> str:
    return unicodedata.normalize("NFKC", value).casefold()


_SCOPED_REBUTTAL = re.compile(
    r"^\s*(?:하지(?:는)?\s*(?:않|못)|되지\s*않|되지\s*못|해서는\s*안)"
    r"|^.{0,36}(?:"
    r"(?:라는|다는|이라는)\s*주장(?:은|이)?\s*(?:틀리|잘못|오류|오답)"
    r"|주장(?:은|이)?\s*(?:틀리|잘못|오답|오류)"
    r"|해서는\s*안|하지\s*않|하지\s*못|되지\s*않|되지\s*못"
    r"|틀리|잘못|오답|오류|아니|금지|허용되지)"
)


def _scoped_claim_rejected(text: str, relation_end: int) -> bool:
    tail = _normalized(text[relation_end:relation_end + 72])
    return bool(_SCOPED_REBUTTAL.search(tail))


def _pattern(alias: str) -> re.Pattern[str]:
    normalized = _normalized(alias)
    escaped = re.escape(normalized).replace(r"\ ", r"\s*")
    if re.fullmatch(r"[a-z0-9_, ]+", normalized):
        return re.compile(rf"(?<![a-z0-9_]){escaped}(?![a-z0-9_])", re.I)
    return re.compile(escaped, re.I)


def load_engineering_ontology() -> dict[str, Any]:
    concepts_payload = json.loads(
        (ONTOLOGY / "engineering_concepts.json").read_text(encoding="utf-8")
    )
    invariants_payload = json.loads(
        (ONTOLOGY / "engineering_invariants.json").read_text(encoding="utf-8")
    )
    concepts = {row["id"]: row for row in concepts_payload["concepts"]}
    cues = concepts_payload["cue_groups"]
    for rule in invariants_payload["rules"]:
        required = list(rule.get("all_concepts", []))
        required.extend(rule.get("none_concepts", []))
        for alternative in rule.get("alternatives", []):
            required.extend(alternative.get("all_concepts", []))
            required.extend(alternative.get("none_concepts", []))
        if not set(required) <= set(concepts):
            raise ValueError(f"unknown concept in {rule['code']}")
        cue_refs = list(rule.get("any_cue_groups", []))
        for alternative in rule.get("alternatives", []):
            cue_refs.extend(alternative.get("any_cue_groups", []))
        if not set(cue_refs) <= set(cues):
            raise ValueError(f"unknown cue group in {rule['code']}")
    return {"concepts": concepts, "cue_groups": cues, "rules": invariants_payload["rules"]}


def _present_concepts(text: str, concepts: dict[str, Any]) -> set[str]:
    return {
        concept_id
        for concept_id, concept in concepts.items()
        if any(_pattern(alias).search(_normalized(text)) for alias in concept["aliases"])
    }


def _has_any_cue(text: str, group_ids: list[str], cues: dict[str, list[str]]) -> bool:
    if not group_ids:
        return True
    normalized = _normalized(text)
    return any(
        _pattern(alias).search(normalized)
        for group_id in group_ids
        for alias in cues[group_id]
    )


def _matches_clause(
    text: str,
    present: set[str],
    clause: dict[str, Any],
    cues: dict[str, list[str]],
) -> bool:
    return (
        set(clause.get("all_concepts", [])) <= present
        and not (set(clause.get("none_concepts", [])) & present)
        and _has_any_cue(text, clause.get("any_cue_groups", []), cues)
    )


def evaluate_engineering_invariants(
    answer_text: str,
    *,
    topic_ids: Iterable[str] | None = None,
) -> dict[str, Any]:
    ontology = load_engineering_ontology()
    active_topics = {
        str(topic) for topic in (topic_ids or [])
        if str(topic).strip()
    }
    violations: list[dict[str, Any]] = []

    for match in _UNIT.finditer(answer_text):
        source = match.group(0)
        normalized = _normalized(source)
        present = _present_concepts(source, ontology["concepts"])
        unit_codes: set[str] = set()

        for rule in ontology["rules"]:
            if rule["code"] in unit_codes:
                continue
            owner = rule.get("owner_topic_id")

            if owner:
                if owner not in active_topics:
                    continue

                matches = [
                    found
                    for pattern in rule.get("match_patterns", [])
                    if (found := re.search(pattern, normalized, re.I))
                ]
                if not matches:
                    continue

                if _scoped_claim_rejected(
                    normalized, matches[0].end()
                ):
                    continue
                if rule["code"].startswith(("IMHE_", "RGPQ_")):
                    _guard_src = source
                    _guard_norm = normalized
                    if rule["code"] == "RGPQ_POWER_GRID_RF_IMPEDANCE_REFLECTION_CONFLATION":
                        _guard_src = re.sub(r"일치하지\s*않(?:으면|는다면|을\s*때)", "불일치시", _guard_src)
                        _guard_norm = re.sub(r"일치하지\s*않(?:으면|는다면|을\s*때)", "불일치시", _guard_norm)
                    if re.search(
                        r'["“”「」『』\'`]|오해|오개념|혼동|'
                        r"잘못된\s*(?:주장|예|표현)|틀린\s*(?:주장|예|표현)|"
                        r"볼\s*수\s*없|아니(?:다|며|라|고|므로|ㄴ|ㅁ)|"
                        r"않(?:는다|고|으며|아야|음|은)",
                        _guard_src,
                        re.I,
                    ) or re.search(
                        r'["“”「」『』\'`]|오해|오개념|혼동|'
                        r"잘못된\s*(?:주장|예|표현)|틀린\s*(?:주장|예|표현)|"
                        r"볼\s*수\s*없|아니(?:다|며|라|고|므로|ㄴ|ㅁ)|"
                        r"않(?:는다|고|으며|아야|음|은)",
                        _guard_norm,
                        re.I,
                    ):
                        continue
                    if rule["code"] == "IMHE_INPUT_FILTER_ROLE_CONFUSION" and re.search(
                        r"부수적|부가적|"
                        r"정류[^.,;\n]{0,18}(?:고조파|유출|전파)|"
                        r"계통(?:으로)?\s*(?:유출|전파|방출)[^.,;\n]{0,14}(?:억제|저감|방지)",
                        normalized,
                        re.I,
                    ):
                        continue
                    if (
                        rule["code"] == "RGPQ_POWER_GRID_RF_IMPEDANCE_REFLECTION_CONFLATION"
                        and re.search(
                            r"(?:단락\s*용량|(?<![a-z])scr(?![a-z])|r\s*/\s*x|고조파\s*임피던스)[^.,;\n]{0,20}(?:로|으로)?\s*(?:평가|검토|해석|판단)|"
                            r"고주파\s*(?:전송|신호)\s*선로[^.,;\n]{0,20}(?:와|과)\s*(?:구분|다르)",
                            normalized,
                            re.I,
                        )
                    ):
                        continue
                # Cable metal screens may be designed and qualified as protective
                # conductors in specific standards. A conditionally qualified
                # installation must not be classified as an unconditional claim.
                if rule["code"] == "EMC_SHIELD_REPLACES_PE" and re.search(
                    r"(?:규격|기준|표준).{0,40}(?:적합|충족|검증)|"
                    r"(?:보호도체|pe).{0,25}(?:단면적|연속성).{0,25}(?:충족|확보)",
                    normalized,
                ):
                    continue
            else:
                # 기존 전역 불변조건 판정은 변경하지 않는다.
                if _CORRECTION.search(source):
                    continue

                if not _matches_clause(
                    source, present, rule, ontology["cue_groups"]
                ):
                    continue

                alternatives = rule.get("alternatives", [])
                if alternatives and not any(
                    _matches_clause(
                        source, present, row, ontology["cue_groups"]
                    )
                    for row in alternatives
                ):
                    continue

            unit_codes.add(rule["code"])
            violations.append({
                "code": rule["code"],
                "source_text": source,
                "source_span": {
                    "start": match.start(),
                    "end": match.end(),
                },
                "matched_concepts": sorted(present),
            })

    return {
        "version": VERSION,
        "marker": MARKER,
        "engine": "deterministic",
        "provider_calls": 0,
        "score_effect": "none",
        "violations": violations,
        "technical_error_detected": bool(violations),
    }
