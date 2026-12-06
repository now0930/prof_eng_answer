from __future__ import annotations

import json
import math
import re
from typing import Any

from grading.evidence.logic_check_canonical_axis import (
    _build_canonical_axis_context,
    _canonical_axis_alignment_to_findings,
    _mode_from_findings,
    _normalize_canonical_axis_alignment_response,
    _stage22_extend_batch_prompt,
    _stage22_extend_batch_schema,
)
from grading.evidence.logic_check_secondary_profiles import (
    _copy_optional_fatal_rule_metadata,
)
from grading.evidence.logic_check_text import _normalize_text


def _semantic_evidence_is_corrective_context(
    text: str,
    evidence: str,
) -> bool:
    """Return True only for explicitly corrective evidence contexts."""

    normalized_text = _normalize_text(text)
    normalized_evidence = _normalize_text(evidence)

    if not normalized_text or not normalized_evidence:
        return False

    evidence_pattern = re.compile(
        re.escape(normalized_evidence),
        flags=re.IGNORECASE,
    )

    correction_prefix = re.compile(
        r"(?:"
        r"주의(?:할)?\s*오류"
        r"|오류\s*(?:항목|사례|표현)?"
        r"|잘못된?\s*(?:주장|설명|표현|오개념)"
        r"|틀린\s*(?:주장|설명|표현)"
        r"|금지\s*(?:표현|사항)"
        r"|오개념"
        r"|반대로\s*(?:쓰|설명|표현)"
        r")\s*[:：\-]?\s*$",
        flags=re.IGNORECASE,
    )

    explicit_negation = re.compile(
        r"(?:"
        r"아니(?:다|며|고|므로|라는)"
        r"|않(?:다|으며|고|아야|도록)"
        r"|안\s*된(?:다|다고|다는|다며)"
        r"|해서는\s*안\s*된"
        r"|하면\s*안\s*된"
        r"|단정(?:하면|해서는)\s*안"
        r"|잘못(?:이다|이며|된|되었)"
        r"|틀리(?:다|며|고|므로)"
        r"|오류(?:이다|이며|로)"
        r"|금지(?:한다|해야|된다)"
        r")",
        flags=re.IGNORECASE,
    )

    for match in evidence_pattern.finditer(
        normalized_text
    ):
        start = match.start()
        end = match.end()

        prefix = normalized_text[
            max(0, start - 50):start
        ]

        suffix = normalized_text[
            end:min(
                len(normalized_text),
                end + 70,
            )
        ]

        if correction_prefix.search(prefix):
            return True

        if explicit_negation.search(
            normalized_evidence
        ):
            return True

        if explicit_negation.search(suffix):
            return True

    return False


# STAGE19B2_EXISTING_SEMANTIC_RESPONSE_NORMALIZATION_V2
def _normalize_topic_fatal_semantic_response(
    value: Any,
) -> Any:
    # No new technical judgement is created here.
    # Only explicit asserted major/fatal checks become findings.
    if not isinstance(value, dict):
        return value

    normalized = dict(value)

    for container_key in (
        "result",
        "output",
        "analysis",
    ):
        nested = normalized.get(container_key)

        if not isinstance(nested, dict):
            continue

        if not any(
            key in nested
            for key in (
                "findings",
                "checks",
                "verdict",
                "confidence",
                "reason",
            )
        ):
            continue

        for key in (
            "findings",
            "checks",
            "verdict",
            "confidence",
            "reason",
        ):
            if key not in normalized and key in nested:
                normalized[key] = nested[key]

    if isinstance(normalized.get("findings"), list):
        return normalized

    checks = normalized.get("checks")

    if not isinstance(checks, list):
        return normalized

    findings = []

    for row in checks:
        if not isinstance(row, dict):
            continue

        if row.get("asserted") is not True:
            continue

        severity = str(
            row.get("severity")
            or row.get("status")
            or ""
        ).strip().lower()

        if severity not in {"major", "fatal"}:
            continue

        rule_id = str(
            row.get("rule_id")
            or row.get("id")
            or ""
        ).strip()

        if not rule_id:
            continue

        finding = {
            "rule_id": rule_id,
            "severity": severity,
            "candidate_id": str(
                row.get("candidate_id") or ""
            ).strip(),
            "evidence": str(
                row.get("evidence") or ""
            ).strip(),
            "message": str(
                row.get("message")
                or row.get("reason")
                or ""
            ).strip(),
            "correct_rule": str(
                row.get("correct_rule")
                or row.get("correction")
                or ""
            ).strip(),
        }

        confidence = row.get(
            "confidence",
            normalized.get("confidence"),
        )

        if confidence is not None:
            finding["confidence"] = confidence

        findings.append(finding)

    normalized["findings"] = findings
    normalized["semantic_response_normalization"] = {
        "marker": (
            "STAGE19B2_EXISTING_SEMANTIC_"
            "RESPONSE_NORMALIZATION_V2"
        ),
        "source": "existing_checks",
        "asserted_required": True,
        "allowed_statuses": ["major", "fatal"],
        "new_rule_owner_created": False,
        "score_effect": "none",
    }
    return normalized



# STAGE19D_EXISTING_SEMANTIC_SCHEMA_REPAIR_V1

# STAGE19F_EXISTING_FATAL_RULE_JSON_SCHEMA_V1
def _topic_fatal_semantic_json_schema(
    topic_check: dict[str, Any],
) -> dict[str, Any]:
    # The enum comes only from the existing Topic Profile rule IDs.
    fatal_checks = topic_check.get("fatal_checks")

    if not isinstance(fatal_checks, list):
        fatal_checks = []

    rule_ids = []

    for row in fatal_checks:
        if not isinstance(row, dict):
            continue

        rule_id = str(
            row.get("id")
            or row.get("rule_id")
            or ""
        ).strip()

        if rule_id and rule_id not in rule_ids:
            rule_ids.append(rule_id)

    rule_id_schema: dict[str, Any] = {
        "type": "string",
    }

    if rule_ids:
        rule_id_schema["enum"] = rule_ids

    check_schema = {
        "type": "object",
        "properties": {
            "rule_id": rule_id_schema,
            "status": {
                "type": "string",
                "enum": [
                    "pass",
                    "major",
                    "fatal",
                ],
            },
            "asserted": {
                "type": "boolean",
            },
            "candidate_id": {
                "type": "string",
            },
            "evidence": {
                "type": "string",
            },
            "reason": {
                "type": "string",
            },
            "correction": {
                "type": "string",
            },
            "confidence": {
                "type": "number",
                "minimum": 0.0,
                "maximum": 1.0,
            },
        },
        "required": [
            "rule_id",
            "status",
            "asserted",
            "candidate_id",
            "evidence",
            "reason",
            "correction",
            "confidence",
        ],
        "additionalProperties": False,
    }

    finding_schema = {
        "type": "object",
        "properties": {
            "candidate_id": {
                "type": "string",
            },
            "rule_id": rule_id_schema,
            "severity": {
                "type": "string",
                "enum": [
                    "major",
                    "fatal",
                ],
            },
            "message": {
                "type": "string",
            },
            "correct_rule": {
                "type": "string",
            },
            "confidence": {
                "type": "number",
                "minimum": 0.0,
                "maximum": 1.0,
            },
        },
        "required": [
            "candidate_id",
            "rule_id",
            "severity",
            "message",
            "correct_rule",
            "confidence",
        ],
        "additionalProperties": False,
    }

    return {
        "type": "object",
        "properties": {
            "verdict": {
                "type": "string",
                "enum": [
                    "pass",
                    "warn",
                    "fatal",
                ],
            },
            "confidence": {
                "type": "number",
                "minimum": 0.0,
                "maximum": 1.0,
            },
            "reason": {
                "type": "string",
            },
            "checks": {
                "type": "array",
                "items": check_schema,
            },
            "findings": {
                "type": "array",
                "items": finding_schema,
            },
        },
        "required": [
            "verdict",
            "confidence",
            "reason",
            "checks",
            "findings",
        ],
        "additionalProperties": False,
    }


def _repair_topic_fatal_semantic_schema_once(
    *,
    prompt: str,
    initial_response: Any,
    topic_check: dict[str, Any],
) -> Any:
    # Retry once only when the existing verifier omitted its schema.
    normalized = (
        _normalize_topic_fatal_semantic_response(
            initial_response
        )
    )

    if (
        isinstance(normalized, dict)
        and isinstance(
            normalized.get("findings"),
            list,
        )
    ):
        return normalized

    if not isinstance(normalized, dict):
        return normalized

    fatal_checks = topic_check.get(
        "fatal_checks"
    )

    if not isinstance(fatal_checks, list):
        return normalized

    existing_rules = []

    for row in fatal_checks:
        if not isinstance(row, dict):
            continue

        rule_id = str(
            row.get("id")
            or row.get("rule_id")
            or ""
        ).strip()

        if not rule_id:
            continue

        existing_rules.append(
            {
                "rule_id": rule_id,
                "condition": str(
                    row.get("message")
                    or row.get("condition")
                    or ""
                ).strip(),
                "correct_rule": str(
                    row.get("correct_rule")
                    or ""
                ).strip(),
            }
        )

    if not existing_rules:
        return normalized

    import json
    from grading.evidence.logic_llm_verifier import (
        _call_ollama_json,
    )

    repair_prompt = (
        "이전 기술 검증 응답은 필수 schema를 누락했다.\n"
        "새로운 기술 판단이나 새로운 rule id를 만들지 말고, "
        "아래 기존 rule id만 사용하여 이전 판정을 구조화하라.\n"
        "각 rule을 checks에 정확히 한 번 포함한다.\n"
        "답안이 해당 오개념을 직접 주장한 경우에만 "
        "asserted=true 및 status=major 또는 fatal로 기록한다.\n"
        "직접 주장하지 않았거나 근거가 불충분하면 "
        "asserted=false 및 status=pass로 기록한다.\n"
        "findings에는 asserted=true인 major/fatal만 포함한다.\n"
        "반드시 JSON 객체만 반환한다.\n\n"
        "기존 rule 목록:\n"
        + json.dumps(
            existing_rules,
            ensure_ascii=False,
            sort_keys=True,
        )
        + "\n\n이전 응답:\n"
        + json.dumps(
            normalized,
            ensure_ascii=False,
            sort_keys=True,
        )
        + "\n\n원래 검증 지시:\n"
        + str(prompt)
        + "\n\n필수 출력 필드: "
        "verdict, confidence, reason, checks, findings"
    )

    repaired = (
        _normalize_topic_fatal_semantic_response(
            _call_ollama_json(
                repair_prompt,
                format_schema=(
                    _topic_fatal_semantic_json_schema(
                        topic_check
                    )
                ),
            )
        )
    )

    if not (
        isinstance(repaired, dict)
        and isinstance(
            repaired.get("findings"),
            list,
        )
    ):
        return normalized

    repaired[
        "semantic_schema_repair"
    ] = {
        "marker": (
            "STAGE19D_EXISTING_SEMANTIC_"
            "SCHEMA_REPAIR_V1"
        ),
        "attempt_count": 1,
        "rule_source": (
            "existing_topic_fatal_checks"
        ),
        "new_rule_owner_created": False,
        "direct_reason_to_rule_inference": False,
        "score_effect": "none",
    }
    return repaired


# STAGE19J_EXISTING_FATAL_PER_RULE_EVALUATION_V1
def _single_topic_fatal_finding_schema(
    rule_id: str,
) -> dict[str, Any]:
    return {
        "type": "object",
        "properties": {
            "findings": {
                "type": "array",
                "maxItems": 1,
                "items": {
                    "type": "object",
                    "properties": {
                        "rule_id": {
                            "type": "string",
                            "const": rule_id,
                        },
                        "severity": {
                            "type": "string",
                            "enum": [
                                "major",
                                "fatal",
                            ],
                        },
                        "evidence": {
                            "type": "string",
                        },
                        "confidence": {
                            "type": "number",
                            "minimum": 0.0,
                            "maximum": 1.0,
                        },
                    },
                    "required": [
                        "rule_id",
                        "severity",
                        "evidence",
                        "confidence",
                    ],
                    "additionalProperties": False,
                },
            },
        },
        "required": [
            "findings",
        ],
        "additionalProperties": False,
    }


def _single_topic_fatal_prompt(
    text: str,
    check: dict[str, Any],
) -> str:
    rule_id = str(
        check.get("id")
        or check.get("rule_id")
        or ""
    ).strip()
    condition = str(
        check.get("message")
        or check.get("condition")
        or ""
    ).strip()
    correct_rule = str(
        check.get("correct_rule")
        or ""
    ).strip()

    return (
        "다음 답안이 아래 기존 fatal rule 하나를 "
        "직접 위반하는지만 판정하라.\n"
        "새로운 rule id 또는 새로운 기술 기준을 만들지 않는다.\n"
        "답안에 오개념이 직접 주장된 경우에만 findings에 "
        "항목 하나를 기록한다.\n"
        "누락, 애매함, 설명 부족 또는 추론만으로는 "
        "findings를 만들지 않는다.\n"
        "evidence는 답안에서 공백을 포함해 직접 복사한 "
        "짧은 원문이어야 한다.\n"
        "답안이 잘못된 표현을 부정하거나 정정하는 문맥이면 "
        "findings를 만들지 않는다.\n"
        "반드시 제공된 JSON schema만 반환한다.\n\n"
        f"rule_id: {rule_id}\n"
        f"오류 조건: {condition}\n"
        f"정정 기준: {correct_rule}\n\n"
        "답안:\n"
        + str(text)
    )


def _evaluate_topic_fatal_checks_with_llm_legacy_contract(text: str, topic_check: dict[str, Any]) -> list[dict[str, Any]]:
    """Use an LLM to semantically verify topic fatal rules.

    Regex wrong_patterns are kept as a fast deterministic path, but they are not
    expressive enough for professional-engineering answers. This verifier reads
    the answer in context and checks whether the answer actually asserts one of
    the topic's fatal misconceptions.

    Safety:
    - If the verifier is unavailable, return no fatal finding.
    - If confidence is below threshold, downgrade fatal to major.
    - Contrastive/corrective statements must not be treated as fatal.
    """
    fatal_checks = topic_check.get("fatal_checks") or []
    if not isinstance(fatal_checks, list) or not fatal_checks:
        return []

    topic_id = str(topic_check.get("topic_id") or "").strip()
    topic_name = str(topic_check.get("topic_name") or "").strip()

    rules: list[dict[str, Any]] = []
    rule_map: dict[str, dict[str, Any]] = {}

    for check in fatal_checks:
        if not isinstance(check, dict):
            continue

        rid = str(check.get("id") or "").strip()
        if not rid:
            continue

        rule = {
            "id": rid,
            "message": check.get("message"),
            "correct_rule": check.get("correct_rule"),
            "recommended_ceiling": check.get("recommended_ceiling", 10.0),
            "examples_or_patterns": check.get("wrong_patterns", []),
        }
        rules.append(rule)
        rule_map[rid] = check

    if not rules:
        return []

    def _diagnostic_finding(
        reason: str,
        error: Exception | None = None,
    ) -> list[dict[str, Any]]:
        diagnostic = {
            "ok": False,
            "reason": reason,
            "error": (
                repr(error)
                if error is not None
                else ""
            ),
        }

        return [
            {
                "id": (
                    "topic_fatal_semantic_"
                    "llm_error"
                ),
                "severity": "minor",
                "message": (
                    "Topic fatal LLM verifier를 "
                    "사용할 수 없어 semantic "
                    "fatal 판정을 건너뛰었습니다: "
                    f"{reason}"
                ),
                "correct_rule": (
                    "LLM verifier 실패 시 fatal "
                    "cap을 적용하지 않습니다."
                ),
                "affected_layers": ["C"],
                "engine": (
                    "topic_fatal_semantic_llm_v1"
                ),
                "diagnostic": diagnostic,
            }
        ]

    def _finite_confidence(
        value: Any,
        field_name: str,
    ) -> float:
        if isinstance(value, bool):
            raise ValueError(
                f"{field_name} must not be bool"
            )

        try:
            confidence = float(value)
        except (
            TypeError,
            ValueError,
            OverflowError,
        ) as error:
            raise ValueError(
                f"{field_name} must be numeric"
            ) from error

        if not math.isfinite(confidence):
            raise ValueError(
                f"{field_name} must be finite"
            )

        return confidence

    prompt = f"""
너는 산업계측제어기술사 답안 채점용 Logic Check verifier다.

중요 원칙:
- 정규표현식 매칭이 아니라 답안의 문맥과 주장을 해석한다.
- 아래 Fatal rules는 이미 fatal로 정의된 규칙이다.
- 답안이 Fatal rule의 wrong claim을 실제로 주장하면 severity는 반드시 "fatal"이다.
- "major"는 답안이 의심스럽지만 wrong claim을 직접 주장했다고 보기 어려운 경우에만 사용한다.
- 단순 누락, 짧은 답안, 설명 부족은 fatal이 아니다.
- 정답을 대비 설명하거나 오류를 부정하는 문장은 fatal이 아니다.
- 애매하면 fatal로 판정하지 말고 major 또는 none으로 둔다.
- 특히 topic_id가 second_order_system_resonance_frequency_response일 때:
  * "공진주파수는 ωr=ωn√(1-ζ²)이다"라고 설명하면 fatal이다.
  * "ωr와 ωd가 같다", "감쇠진동수와 공진주파수가 같다"라고 설명하면 fatal이다.
  * "ζ=1에서 공진 peak가 발생한다" 또는 "ζ=1이 공진 조건이다"라고 설명하면 fatal이다.
  * "ζ=1/√2 또는 0.707이 임계감쇠/중근 조건이다"라고 설명하면 fatal이다.
  * "0<ζ<1이면 공진 peak가 존재한다"처럼 overshoot 조건을 resonance 조건으로 동일시하면 fatal이다.
- 출력은 JSON object 하나만 반환한다.

Topic:
- topic_id: {topic_id}
- topic_name: {topic_name}

Fatal rules:
{json.dumps(rules, ensure_ascii=False, indent=2)}

False-positive caution:
- ζ=1을 시간응답의 임계감쇠로만 설명하면 정상이다.
- ζ=1을 공진 조건 또는 공진 peak 발생 조건으로 설명할 때만 fatal이다.
- ωd=ωn√(1-ζ²)를 시간응답 감쇠진동수로 설명하면 정상이다.
- ωd를 공진주파수 ωr와 같다고 하거나, ωr=ωn√(1-ζ²)로 설명하면 fatal이다.
- ωr≈ωn은 감쇠비가 매우 작은 경우의 근사 설명이면 정상이다.
- ζ=1/√2 또는 0.707을 공진 peak가 사라지는 경계로 설명하면 정상이다.
- ζ=1/√2 또는 0.707을 임계감쇠/중근 조건으로 설명하면 fatal이다.
- overshoot와 resonance가 관련 있다고 말하는 것은 정상이다.
- overshoot 조건 0<ζ<1을 resonance peak 조건으로 동일시하면 fatal이다.

Answer:
<<<ANSWER>>>
{text}
<<<END_ANSWER>>>

Return JSON only:
{{
  "verdict": "fatal | major | pass",
  "confidence": 0.0,
  "findings": [
    {{
      "rule_id": "fatal rule id",
      "severity": "fatal | major",
      "evidence": "답안에서 실제로 문제 되는 주장 요약 또는 짧은 인용",
      "message": "왜 이 rule에 해당하는지",
      "correct_rule": "정정 기준"
    }}
  ],
  "reason": "brief reason"
}}
""".strip()

    try:
        from grading.evidence.logic_llm_verifier import _call_ollama_json

        verdict = _call_ollama_json(prompt)
    except Exception as error:
        return _diagnostic_finding(
            "verifier_call_failed",
            error,
        )

    if not isinstance(verdict, dict):
        return _diagnostic_finding(
            "response_must_be_object",
            TypeError(
                "logic LLM response must be "
                f"dict, got "
                f"{type(verdict).__name__}"
            ),
        )

    if "findings" not in verdict:
        return _diagnostic_finding(
            "findings_field_missing",
            KeyError("findings"),
        )

    raw_findings = verdict.get("findings")

    if not isinstance(raw_findings, list):
        return _diagnostic_finding(
            "findings_must_be_list",
            TypeError(
                "findings must be list, got "
                f"{type(raw_findings).__name__}"
            ),
        )

    if not all(
        isinstance(item, dict)
        for item in raw_findings
    ):
        return _diagnostic_finding(
            "finding_item_must_be_object",
            TypeError(
                "every findings item must be dict"
            ),
        )

    try:
        global_confidence = _finite_confidence(
            verdict.get("confidence"),
            "confidence",
        )
    except ValueError as error:
        return _diagnostic_finding(
            "invalid_global_confidence",
            error,
        )

    fatal_threshold = 0.75
    findings: list[dict[str, Any]] = []

    for item in raw_findings:

        rid = str(item.get("rule_id") or item.get("id") or "").strip()
        if rid not in rule_map:
            continue

        severity = str(item.get("severity") or "").strip().lower()
        if severity not in {"fatal", "major"}:
            continue

        if "confidence" in item:
            try:
                item_confidence = (
                    _finite_confidence(
                        item.get("confidence"),
                        (
                            "findings."
                            f"{rid}.confidence"
                        ),
                    )
                )
            except ValueError as error:
                return _diagnostic_finding(
                    "invalid_item_confidence",
                    error,
                )
        else:
            item_confidence = (
                global_confidence
            )

        confidence = max(
            global_confidence,
            item_confidence,
        )

        # Never apply fatal cap on low-confidence semantic interpretation.
        if severity == "fatal" and confidence < fatal_threshold:
            severity = "major"

        # If the LLM selected one of this topic's fatal rules with high
        # confidence, keep the source rule's fatal policy. This is not regex
        # matching; the LLM has already semantically mapped the answer to a
        # fatal rule. Keep it as major only when the LLM explicitly says the
        # answer did not directly assert the misconception or is merely vague.
        elif severity == "major" and confidence >= fatal_threshold:
            combined = " ".join(
                str(x or "")
                for x in [
                    item.get("message"),
                    item.get("evidence"),
                    item.get("reason"),
                ]
            )
            ambiguity_markers = [
                "직접적으로 없",
                "직접 주장은 없",
                "직접 주장하지",
                "오해를 줄 수",
                "오해를 유발",
                "설명 부족",
                "추가 설명",
                "애매",
                "불명확",
                "부족하여",
                "가능성",
            ]
            if not any(marker in combined for marker in ambiguity_markers):
                severity = "fatal"

        source_rule = rule_map[rid]
        message = str(item.get("message") or source_rule.get("message") or "핵심 이론 오류").strip()
        correct_rule = str(item.get("correct_rule") or source_rule.get("correct_rule") or "").strip()
        evidence = str(item.get("evidence") or "").strip()

        if _semantic_evidence_is_corrective_context(
            text,
            evidence,
        ):
            continue

        finding = {
            "id": f"llm_semantic_{rid}",
            "source_rule_id": rid,
            "severity": severity,
            "message": message,
            "correct_rule": correct_rule,
            "affected_layers": source_rule.get("affected_layers", ["C"]),
            "evidence": evidence,
            "engine": "topic_fatal_semantic_llm_v1",
            "confidence": confidence,
        }

        ceiling = source_rule.get("recommended_ceiling")
        if severity == "fatal":
            finding["recommended_ceiling"] = float(ceiling) if isinstance(ceiling, (int, float)) else 10.0

        _copy_optional_fatal_rule_metadata(
            finding,
            source_rule,
        )
        findings.append(finding)

    # Keep this step focused; avoid flooding the user with many LLM findings.
    fatal_findings = [f for f in findings if f.get("severity") == "fatal"]
    major_findings = [f for f in findings if f.get("severity") == "major"]

    if fatal_findings:
        return fatal_findings[:3] + major_findings[:2]

    return major_findings[:3]


def _topic_fatal_batch_finding_schema(
    eligible_checks: list[dict[str, Any]],
) -> dict[str, Any]:
    rule_ids = [
        str(
            check.get("id")
            or check.get("rule_id")
            or ""
        ).strip()
        for check in eligible_checks
    ]
    rule_ids = [
        rule_id
        for rule_id in rule_ids
        if rule_id
    ]

    return {
        "type": "object",
        "properties": {
            "findings": {
                "type": "array",
                "maxItems": len(rule_ids),
                "items": {
                    "type": "object",
                    "properties": {
                        "rule_id": {
                            "type": "string",
                            "enum": rule_ids,
                        },
                        "severity": {
                            "type": "string",
                            "enum": [
                                "major",
                                "fatal",
                            ],
                        },
                        "evidence": {
                            "type": "string",
                        },
                        "confidence": {
                            "type": "number",
                            "minimum": 0.0,
                            "maximum": 1.0,
                        },
                    },
                    "required": [
                        "rule_id",
                        "severity",
                        "evidence",
                        "confidence",
                    ],
                    "additionalProperties": False,
                },
            },
        },
        "required": [
            "findings",
        ],
        "additionalProperties": False,
    }


def _topic_fatal_batch_prompt(
    text: str,
    eligible_checks: list[dict[str, Any]],
) -> str:
    rules = []

    for check in eligible_checks:
        rule_id = str(
            check.get("id")
            or check.get("rule_id")
            or ""
        ).strip()

        if not rule_id:
            continue

        rules.append(
            {
                "rule_id": rule_id,
                "error_condition": str(
                    check.get("message")
                    or check.get("condition")
                    or ""
                ).strip(),
                "correct_rule": str(
                    check.get("correct_rule")
                    or ""
                ).strip(),
            }
        )

    return (
        "다음 답안이 아래 기존 fatal rule들을 직접 "
        "위반하는지 한 번에 판정하라.\n"
        "새로운 rule id 또는 새로운 기술 기준을 만들지 않는다.\n"
        "각 rule은 서로 독립적으로 판정한다.\n"
        "답안에 오개념이 직접 주장된 rule만 findings에 기록한다.\n"
        "한 rule_id당 findings 항목은 최대 하나이다.\n"
        "누락, 애매함, 설명 부족 또는 추론만으로는 "
        "findings를 만들지 않는다.\n"
        "evidence는 답안에서 공백을 포함해 직접 복사한 "
        "짧은 원문이어야 한다.\n"
        "답안이 잘못된 표현을 부정하거나 정정하는 문맥이면 "
        "findings를 만들지 않는다.\n"
        "반드시 제공된 JSON schema만 반환한다.\n\n"
        "기존 fatal rules:\n"
        + json.dumps(
            rules,
            ensure_ascii=False,
            indent=2,
        )
        + "\n\n답안:\n"
        + str(text)
    )



# STAGE25G3C_COMPACT_ONE_CALL_SECONDARY_V1
def _stage25g3c_compact_batch_config(
    local_values: dict[str, Any],
) -> dict[str, Any] | None:
    for value in local_values.values():
        if not isinstance(value, dict):
            continue

        direct = value.get("compact_batch_verification")
        if isinstance(direct, dict):
            return direct

        nested = value.get("llm_profile")
        if isinstance(nested, dict):
            direct = nested.get("compact_batch_verification")
            if isinstance(direct, dict):
                return direct

    return None


def _stage25g3c_extract_compact_evidence(
    text: str,
    selectors: list[dict[str, Any]],
) -> str:
    normalized_text = str(text or "")
    chunks: list[str] = []

    for selector in selectors:
        if not isinstance(selector, dict):
            continue

        pattern = str(selector.get("pattern") or "").strip()
        if not pattern:
            continue

        window = max(
            0,
            min(int(selector.get("window") or 300), 1200),
        )
        max_matches = max(
            1,
            min(int(selector.get("max_matches") or 1), 4),
        )

        try:
            matches = list(
                re.finditer(
                    pattern,
                    normalized_text,
                    flags=re.IGNORECASE | re.DOTALL,
                )
            )
        except re.error:
            matches = list(
                re.finditer(
                    re.escape(pattern),
                    normalized_text,
                    flags=re.IGNORECASE,
                )
            )

        for match in matches[:max_matches]:
            start = max(0, match.start() - window)
            end = min(
                len(normalized_text),
                match.end() + window,
            )
            chunk = re.sub(
                r"\s+",
                " ",
                normalized_text[start:end],
            ).strip()
            if chunk and chunk not in chunks:
                chunks.append(chunk)

    return "\n\n".join(chunks)[:5000]


def _stage25g3c_compact_rule_record(
    raw: Any,
) -> dict[str, Any] | None:
    if isinstance(raw, dict):
        rule_id = str(
            raw.get("id")
            or raw.get("rule_id")
            or raw.get("check_id")
            or ""
        ).strip()
        if not rule_id:
            return None

        return {
            "id": rule_id,
            "wrong_claim": str(
                raw.get("wrong_claim")
                or raw.get("claim")
                or raw.get("description")
                or ""
            ).strip(),
            "correct_rule": str(
                raw.get("correct_rule")
                or raw.get("correction")
                or raw.get("message")
                or ""
            ).strip(),
            "severity": str(
                raw.get("severity") or "fatal"
            ).strip().lower(),
            "affected_layers": list(
                raw.get("affected_layers") or ["C"]
            ),
            "recommended_ceiling": raw.get(
                "recommended_ceiling"
            ),
        }

    if not isinstance(raw, str):
        return None

    text = re.sub(r"\s+", " ", raw).strip()
    match = re.match(
        r"^\[([^\]]+)\]\s*(.*)$",
        text,
    )
    if not match:
        return None

    rule_id = match.group(1).strip()
    body = match.group(2).strip()
    wrong_claim = body
    correct_rule = ""

    if "정답은" in body:
        left, right = body.split("정답은", 1)
        wrong_claim = left.strip()
        correct_rule = "정답은 " + right.strip()
    else:
        sentence_match = re.match(
            r"^(.+?[.!?])\s*(.+)$",
            body,
        )
        if sentence_match:
            wrong_claim = sentence_match.group(1).strip()
            correct_rule = sentence_match.group(2).strip()

    return {
        "id": rule_id,
        "wrong_claim": wrong_claim,
        "correct_rule": correct_rule,
        "severity": "fatal",
        "affected_layers": ["C", "D"],
        "recommended_ceiling": 14.5,
    }


def _stage25g3c_compact_diagnostic(
    reason: str,
    detail: str = "",
) -> dict[str, Any]:
    return {
        "mode": "warn",
        "fatal_error_detected": False,
        "findings": [],
        "diagnostics": [
            {
                "id": "stage25g3c_compact_batch_diagnostic",
                "severity": "warn",
                "reason": reason,
                "message": detail.strip() or reason,
                "affected_layers": [],
            }
        ],
        "compact_batch_verification": {
            "status": "invalid",
            "reason": reason,
            "llm_call_count": 1,
        },
    }


# STAGE25G3D_COMPACT_STRUCTURED_EVIDENCE_ARBITRATION_V1
def _stage25g3d_extract_structured_relation(
    text: str,
    spec: Any,
) -> str:
    if not isinstance(spec, dict):
        return ""

    pattern = str(
        spec.get("combined_pattern") or ""
    ).strip()
    rendered = str(
        spec.get("render") or ""
    ).strip()
    if not pattern or not rendered:
        return ""

    try:
        matched = re.search(
            pattern,
            str(text or ""),
            flags=re.IGNORECASE | re.DOTALL,
        )
    except re.error:
        matched = re.search(
            re.escape(pattern),
            str(text or ""),
            flags=re.IGNORECASE,
        )

    return rendered if matched else ""


def _stage25g3c_compact_batch_secondary_once(
    text: str,
    eligible_checks: list[Any],
    local_values: dict[str, Any],
) -> dict[str, Any] | None:
    from grading.evidence.logic_llm_verifier import (
        _call_ollama_json,
    )

    config = _stage25g3c_compact_batch_config(
        local_values
    )
    if not isinstance(config, dict):
        return None

    if not bool(config.get("enabled", True)):
        return None

    if int(config.get("max_llm_calls") or 1) != 1:
        return _stage25g3c_compact_diagnostic(
            "compact_batch_invalid_max_llm_calls",
            "max_llm_calls must be 1",
        )

    fields = config.get("fields")
    if not isinstance(fields, list) or not fields:
        return _stage25g3c_compact_diagnostic(
            "compact_batch_missing_fields"
        )

    rule_records: dict[str, dict[str, Any]] = {}
    for raw in eligible_checks:
        record = _stage25g3c_compact_rule_record(raw)
        if record is not None:
            rule_records[record["id"]] = record

    field_ids: list[str] = []
    field_evidence: dict[str, str] = {}
    structured_evidence: dict[str, str] = {}

    for field in fields:
        if not isinstance(field, dict):
            return _stage25g3c_compact_diagnostic(
                "compact_batch_invalid_field"
            )

        field_id = str(
            field.get("field_id") or ""
        ).strip()
        if (
            not field_id
            or field_id in field_ids
            or re.fullmatch(
                r"[a-z][a-z0-9_]*",
                field_id,
            )
            is None
        ):
            return _stage25g3c_compact_diagnostic(
                "compact_batch_invalid_field_id",
                field_id,
            )

        selectors = field.get("evidence_selectors")
        if not isinstance(selectors, list):
            selectors = []

        raw_evidence = (
            _stage25g3c_extract_compact_evidence(
                text,
                selectors,
            )
        )
        structured = (
            _stage25g3d_extract_structured_relation(
                text,
                field.get("structured_relation"),
            )
        )

        evidence_parts: list[str] = []
        if structured:
            evidence_parts.extend(
                [
                    "[STRUCTURED_TABLE_RELATION]",
                    structured,
                ]
            )
        if raw_evidence:
            evidence_parts.extend(
                [
                    "[RAW_EVIDENCE]",
                    raw_evidence,
                ]
            )

        field_ids.append(field_id)
        structured_evidence[field_id] = structured
        field_evidence[field_id] = "\n".join(
            evidence_parts
        ).strip()

        if "control_expected" in field:
            continue

        rule_id = str(
            field.get("rule_id") or ""
        ).strip()
        if not rule_id:
            return _stage25g3c_compact_diagnostic(
                "compact_batch_missing_rule_id",
                field_id,
            )
        if rule_id not in rule_records:
            return _stage25g3c_compact_diagnostic(
                "compact_batch_rule_not_found",
                rule_id,
            )

    schema = {
        "type": "object",
        "properties": {
            field_id: {"type": "boolean"}
            for field_id in field_ids
        },
        "required": list(field_ids),
        "additionalProperties": False,
    }

    prompt_lines = [
        str(
            config.get("prompt_intro")
            or (
                "각 field를 전용 evidence만 보고 "
                "독립적으로 판정한다."
            )
        ).strip(),
        "",
        "판정 기준:",
    ]

    for index, field in enumerate(fields, start=1):
        field_id = str(field["field_id"])
        prompt_lines.append(
            f"{index}. field_id={field_id}"
        )

        if "control_expected" not in field:
            rule_id = str(
                field.get("rule_id") or ""
            ).strip()
            record = rule_records[rule_id]
            prompt_lines.extend(
                [
                    f"   rule_id={rule_id}",
                    (
                        "   오류 조건="
                        + str(
                            record.get("wrong_claim")
                            or ""
                        ).strip()
                    ),
                    (
                        "   정답 기준="
                        + str(
                            record.get("correct_rule")
                            or ""
                        ).strip()
                    ),
                ]
            )

        prompt_lines.append(
            "   field criterion="
            + str(
                field.get("criterion") or ""
            ).strip()
        )

        relation_hint = str(
            field.get("relation_hint") or ""
        ).strip()
        if relation_hint:
            prompt_lines.append(
                f"   판정 보조={relation_hint}"
            )

        exclusion_hint = str(
            field.get("exclusion_hint") or ""
        ).strip()
        if exclusion_hint:
            prompt_lines.append(
                f"   제외 조건={exclusion_hint}"
            )

    notes = config.get("global_notes")
    if isinstance(notes, list) and notes:
        prompt_lines.extend(["", "중요:"])
        for note in notes:
            prompt_lines.append(
                "- " + str(note).strip()
            )

    prompt_lines.extend(
        ["", "Field-specific Evidence:"]
    )
    for field_id in field_ids:
        prompt_lines.extend(
            [
                f"[{field_id}]",
                field_evidence[field_id]
                or "(matching evidence 없음)",
                "",
            ]
        )

    prompt = "\n".join(prompt_lines).strip()

    try:
        response = _call_ollama_json(
            prompt,
            format_schema=schema,
        )
    except Exception as exc:
        return _stage25g3c_compact_diagnostic(
            "compact_batch_llm_call_failed",
            repr(exc),
        )

    if (
        not isinstance(response, dict)
        or set(response) != set(field_ids)
        or any(
            not isinstance(response.get(field_id), bool)
            for field_id in field_ids
        )
    ):
        return _stage25g3c_compact_diagnostic(
            "compact_batch_invalid_boolean_schema",
            json.dumps(
                response,
                ensure_ascii=False,
                default=str,
            )[:1200],
        )

    for field in fields:
        if "control_expected" not in field:
            continue

        field_id = str(field["field_id"])
        expected = field.get("control_expected")
        if not isinstance(expected, bool):
            return _stage25g3c_compact_diagnostic(
                "compact_batch_invalid_control_contract",
                field_id,
            )
        if response[field_id] is not expected:
            return _stage25g3c_compact_diagnostic(
                "compact_batch_control_mismatch",
                field_id,
            )

    effective_response = {
        field_id: response[field_id]
        for field_id in field_ids
    }
    arbitration: list[dict[str, Any]] = []

    for field in fields:
        if "control_expected" in field:
            continue

        field_id = str(field["field_id"])
        raw_value = response[field_id]
        evidence_present = bool(
            field_evidence.get(field_id)
        )
        structured_spec = field.get(
            "structured_relation"
        )
        authoritative_true = (
            isinstance(structured_spec, dict)
            and bool(
                structured_spec.get(
                    "authoritative_true"
                )
            )
            and bool(
                structured_evidence.get(field_id)
            )
        )

        if authoritative_true:
            effective_response[field_id] = True
            if raw_value is not True:
                arbitration.append(
                    {
                        "field_id": field_id,
                        "action": (
                            "structured_relation_"
                            "false_negative_override"
                        ),
                        "raw_value": raw_value,
                        "effective_value": True,
                    }
                )
            continue

        requires_evidence = bool(
            field.get(
                "require_nonempty_evidence_for_true",
                True,
            )
        )
        if (
            raw_value is True
            and requires_evidence
            and not evidence_present
        ):
            effective_response[field_id] = False
            arbitration.append(
                {
                    "field_id": field_id,
                    "action": (
                        "true_without_field_evidence_"
                        "suppressed"
                    ),
                    "raw_value": True,
                    "effective_value": False,
                }
            )

    findings: list[dict[str, Any]] = []

    for field in fields:
        field_id = str(field["field_id"])
        if "control_expected" in field:
            continue
        if effective_response[field_id] is not True:
            continue

        rule_id = str(
            field.get("rule_id") or ""
        ).strip()
        record = rule_records[rule_id]

        wrong_claim = str(
            record.get("wrong_claim") or ""
        ).strip()
        finding = {
            "id": rule_id,
            "severity": str(
                record.get("severity") or "fatal"
            ).strip().lower(),
            "message": (
                "오류 주장 탐지: " + wrong_claim
                if wrong_claim
                else rule_id
            ),
            "correct_rule": str(
                record.get("correct_rule") or ""
            ).strip(),
            "affected_layers": list(
                record.get("affected_layers") or ["C"]
            ),
            "evidence": field_evidence.get(
                field_id,
                "",
            ),
            "source": (
                "stage25g3d_compact_structured_"
                "evidence_arbitration"
            ),
        }

        ceiling = record.get("recommended_ceiling")
        if ceiling is not None:
            finding["recommended_ceiling"] = ceiling

        findings.append(finding)

    fatal_error_detected = any(
        str(finding.get("severity") or "").lower()
        == "fatal"
        for finding in findings
    )

    return {
        "mode": _mode_from_findings(findings),
        "fatal_error_detected": fatal_error_detected,
        "findings": findings,
        "diagnostics": [],
        "compact_batch_verification": {
            "status": "accepted",
            "llm_call_count": 1,
            "raw_field_values": {
                field_id: response[field_id]
                for field_id in field_ids
            },
            "field_values": {
                field_id: effective_response[field_id]
                for field_id in field_ids
            },
            "field_evidence_present": {
                field_id: bool(
                    field_evidence.get(field_id)
                )
                for field_id in field_ids
            },
            "structured_true_fields": [
                field_id
                for field_id in field_ids
                if bool(
                    structured_evidence.get(field_id)
                )
            ],
            "arbitration": arbitration,
            "diagnostic_only": bool(
                config.get("diagnostic_only", True)
            ),
        },
    }


def _evaluate_topic_fatal_checks_with_llm_stage19_contract(
    text: str,
    topic_check: dict[str, Any],
) -> list[dict[str, Any]]:
    from grading.evidence.logic_llm_verifier import (
        _call_ollama_json,
    )

    fatal_checks = topic_check.get(
        "fatal_checks"
    )

    # STAGE34C_V4_PROFILE_FATAL_RULE_RECORD_BRIDGE_V1
    # Internal compact secondary replay attaches the active profile under
    # llm_profile. Profile fatal_conditions are source-owned strings, while
    # the stage19 evaluator accepts only dict rule records. Convert them with
    # the existing compact rule parser before eligible_checks filtering.
    if not isinstance(fatal_checks, list) or not fatal_checks:
        attached_profile = topic_check.get(
            "llm_profile"
        )
        profile_fatal_checks = (
            attached_profile.get(
                "fatal_conditions"
            )
            if isinstance(
                attached_profile,
                dict,
            )
            else None
        )
        if isinstance(
            profile_fatal_checks,
            list,
        ):
            bridged_fatal_checks = []
            for raw_profile_rule in (
                profile_fatal_checks
            ):
                rule_record = (
                    _stage25g3c_compact_rule_record(
                        raw_profile_rule
                    )
                )
                if rule_record is not None:
                    bridged_fatal_checks.append(
                        rule_record
                    )
            fatal_checks = bridged_fatal_checks

    if not isinstance(fatal_checks, list) or not fatal_checks:
        return []

    eligible_checks = [
        row
        for row in fatal_checks
        if isinstance(row, dict)
        and str(
            row.get("id")
            or row.get("rule_id")
            or ""
        ).strip()
    ]

    if not eligible_checks:
        return []

    canonical_axes = _build_canonical_axis_context(topic_check)

    rule_map = {
        str(
            check.get("id")
            or check.get("rule_id")
            or ""
        ).strip(): check
        for check in eligible_checks
    }
    rule_ids = list(rule_map)
    batch_size = len(rule_ids)
    compact_result = (
        _stage25g3c_compact_batch_secondary_once(
            text,
            eligible_checks,
            locals(),
        )
    )
    if compact_result is not None:
        return compact_result

    schema = _stage22_extend_batch_schema(
        _topic_fatal_batch_finding_schema(
            eligible_checks
        ),
        canonical_axes,
    )
    prompt = _stage22_extend_batch_prompt(
        _topic_fatal_batch_prompt(
            text,
            eligible_checks,
        ),
        canonical_axes,
    )

    diagnostics: list[dict[str, str]] = []
    normalized_answer = _normalize_text(
        text
    ).casefold()

    normalized_response: Any = None

    try:
        normalized_response = (
            _normalize_topic_fatal_semantic_response(
                _call_ollama_json(
                    prompt,
                    format_schema=schema,
                )
            )
        )
    except Exception as error:
        diagnostics.extend(
            {
                "rule_id": rule_id,
                "reason": "verifier_call_failed",
                "error": repr(error),
            }
            for rule_id in rule_ids
        )

    if not (
        isinstance(
            normalized_response,
            dict,
        )
        and isinstance(
            normalized_response.get(
                "findings"
            ),
            list,
        )
    ) and not diagnostics:
        repair_prompt = (
            "이전 응답은 필수 findings schema를 "
            "누락했다.\n"
            "새로운 rule id를 만들지 말고 아래 기존 "
            "rule들만 다시 판정하라.\n"
            "각 rule은 서로 독립적으로 판정한다.\n"
            "직접 위반한 답안 원문이 있을 때만 해당 "
            "rule_id의 findings 항목을 반환하고, "
            "아니면 빈 배열을 반환한다.\n"
            "한 rule_id당 항목은 최대 하나이다.\n"
            "evidence는 답안에서 직접 복사한다.\n\n"
            "허용 rule ids:\n"
            + json.dumps(
                rule_ids,
                ensure_ascii=False,
            )
            + "\n\n"
            + prompt
        )

        try:
            normalized_response = (
                _normalize_topic_fatal_semantic_response(
                    _call_ollama_json(
                        repair_prompt,
                        format_schema=schema,
                    )
                )
            )
        except Exception as error:
            diagnostics.extend(
                {
                    "rule_id": rule_id,
                    "reason": (
                        "schema_repair_call_failed"
                    ),
                    "error": repr(error),
                }
                for rule_id in rule_ids
            )

    if not (
        isinstance(
            normalized_response,
            dict,
        )
        and isinstance(
            normalized_response.get(
                "findings"
            ),
            list,
        )
    ) and not diagnostics:
        diagnostics.extend(
            {
                "rule_id": rule_id,
                "reason": "findings_field_missing",
                "error": (
                    "batch response did not "
                    "contain findings"
                ),
            }
            for rule_id in rule_ids
        )

    findings: list[dict[str, Any]] = []
    seen_rule_ids: set[str] = set()

    raw_findings = (
        normalized_response.get("findings")
        if isinstance(
            normalized_response,
            dict,
        )
        else []
    )

    if not isinstance(raw_findings, list):
        raw_findings = []

    for raw_finding in raw_findings:
        if not isinstance(
            raw_finding,
            dict,
        ):
            continue

        returned_rule_id = str(
            raw_finding.get("rule_id")
            or raw_finding.get(
                "source_rule_id"
            )
            or ""
        ).strip()

        if (
            returned_rule_id not in rule_map
            or returned_rule_id in seen_rule_ids
        ):
            diagnostics.append(
                {
                    "rule_id": returned_rule_id,
                    "reason": (
                        "unexpected_or_duplicate_rule_id"
                    ),
                    "error": returned_rule_id,
                }
            )
            continue

        seen_rule_ids.add(returned_rule_id)
        check = rule_map[returned_rule_id]

        severity = str(
            raw_finding.get("severity")
            or ""
        ).strip().lower()

        if severity not in {
            "major",
            "fatal",
        }:
            continue

        confidence_raw = raw_finding.get(
            "confidence"
        )

        try:
            confidence = float(
                confidence_raw
            )
        except (
            TypeError,
            ValueError,
        ):
            confidence = 0.0

        if confidence < 0.80:
            diagnostics.append(
                {
                    "rule_id": returned_rule_id,
                    "reason": (
                        "confidence_below_threshold"
                    ),
                    "error": str(
                        confidence_raw
                    ),
                }
            )
            continue

        evidence = str(
            raw_finding.get("evidence")
            or ""
        ).strip()
        normalized_evidence = _normalize_text(
            evidence
        ).casefold()

        if (
            not normalized_evidence
            or normalized_evidence
            not in normalized_answer
        ):
            diagnostics.append(
                {
                    "rule_id": returned_rule_id,
                    "reason": (
                        "evidence_not_in_answer"
                    ),
                    "error": evidence[:240],
                }
            )
            continue

        if _semantic_evidence_is_corrective_context(
            text,
            evidence,
        ):
            diagnostics.append(
                {
                    "rule_id": returned_rule_id,
                    "reason": (
                        "corrective_context_excluded"
                    ),
                    "error": evidence[:240],
                }
            )
            continue

        compatibility_single_rule = (
            batch_size == 1
        )
        finding = {
            "id": (
                "llm_semantic_"
                + returned_rule_id
            ),
            "source_rule_id": (
                returned_rule_id
            ),
            "severity": severity,
            "message": str(
                check.get("message")
                or check.get("condition")
                or "핵심 이론 오류"
            ).strip(),
            "correct_rule": str(
                check.get("correct_rule")
                or ""
            ).strip(),
            "affected_layers": (
                check.get(
                    "affected_layers"
                )
                or ["C"]
            ),
            "evidence": evidence,
            "engine": (
                "topic_fatal_semantic_"
                "llm_per_rule_v1"
                if compatibility_single_rule
                else
                "topic_fatal_semantic_"
                "llm_batch_v1"
            ),
            "confidence": confidence,
            "semantic_rule_evaluation": {
                "mode": (
                    "single_rule"
                    if compatibility_single_rule
                    else "batch"
                ),
                "batch_size": batch_size,
                "schema_kind": (
                    "findings_only"
                ),
                "rule_source": (
                    "existing_topic_fatal_checks"
                ),
                "new_rule_owner_created": False,
                "primary_call_count": 1,
                "max_repair_call_count": 1,
            },
        }

        ceiling = check.get(
            "recommended_ceiling"
        )

        if isinstance(
            ceiling,
            (int, float),
        ) and not isinstance(
            ceiling,
            bool,
        ):
            finding[
                "recommended_ceiling"
            ] = float(ceiling)

        _copy_optional_fatal_rule_metadata(
            finding,
            check,
        )
        findings.append(finding)

    axis_evaluation = _normalize_canonical_axis_alignment_response(
        normalized_response,
        canonical_axes=canonical_axes,
        answer_text=text,
    )
    topic_check["_stage22_axis_alignment_evaluation"] = axis_evaluation
    existing_signatures = {
        str(finding.get("claim_signature") or "").strip()
        for finding in findings
        if isinstance(finding, dict)
    }
    for axis_finding in _canonical_axis_alignment_to_findings(
        axis_evaluation
    ):
        signature = str(
            axis_finding.get("claim_signature") or ""
        ).strip()
        if signature and signature in existing_signatures:
            continue
        findings.append(axis_finding)
        if signature:
            existing_signatures.add(signature)

    diagnostics = [
        diagnostic
        for diagnostic in diagnostics
        if str(
            diagnostic.get("reason") or ""
        ) != "corrective_context_excluded"
    ]

    if diagnostics:
        diagnostic_reasons = {
            row.get("reason")
            for row in diagnostics
            if isinstance(row, dict)
        }
        diagnostic_reason = (
            "findings_field_missing"
            if diagnostic_reasons
            == {"findings_field_missing"}
            else (
                "per_rule_evaluation_partial"
                if batch_size == 1
                else "batch_evaluation_partial"
            )
        )

        findings.append(
            {
                "id": (
                    "topic_fatal_semantic_"
                    "llm_error"
                ),
                "severity": "minor",
                "message": (
                    "일부 기존 fatal rule의 "
                    "batch semantic 검증이 "
                    "fail-open 처리되었습니다."
                ),
                "correct_rule": (
                    "semantic verifier 실패 또는 "
                    "불충분한 evidence에는 fatal "
                    "판정을 적용하지 않습니다."
                ),
                "affected_layers": ["C"],
                "engine": (
                    "topic_fatal_semantic_"
                    "llm_batch_v1"
                    if batch_size > 1
                    else
                    "topic_fatal_semantic_"
                    "llm_per_rule_v1"
                ),
                "diagnostic": {
                    "ok": False,
                    "reason": diagnostic_reason,
                    "rule_failure_count": len(
                        diagnostics
                    ),
                    "details": diagnostics,
                    "batch_size": batch_size,
                    "primary_call_count": 1,
                    "max_repair_call_count": 1,
                },
            }
        )

    return findings


def _evaluate_topic_fatal_checks_with_llm(
    text: str,
    topic_check: dict[str, Any],
) -> list[dict[str, Any]]:
    try:
        import grading.evidence.logic_llm_verifier as verifier_module
    except Exception:
        return _evaluate_topic_fatal_checks_with_llm_legacy_contract(
            text,
            topic_check,
        )

    stage19_capable = (
        callable(
            getattr(
                verifier_module,
                "verify_logic_with_llm",
                None,
            )
        )
        and callable(
            getattr(
                verifier_module,
                "_call_ollama_json",
                None,
            )
        )
    )

    if stage19_capable:
        return _evaluate_topic_fatal_checks_with_llm_stage19_contract(
            text,
            topic_check,
        )

    return _evaluate_topic_fatal_checks_with_llm_legacy_contract(
        text,
        topic_check,
    )

