# Conservative normalization for grading input.
#
# This module removes transport metadata and nested /grade wrappers while
# preserving technical answer content. It is topic-neutral and idempotent.

from __future__ import annotations

import copy
import hashlib
import inspect
import re
import unicodedata
from typing import Any, Callable

SUBMISSION_NORMALIZATION_VERSION = (
    "grade_submission_normalizer_v1"
)
SUBMISSION_NORMALIZATION_MARKER = (
    "GRADE_SUBMISSION_NORMALIZED_V1"
)

_TIMESTAMP_PREFIX = re.compile(
    r"^\s*\[\d{4}-\d{2}-\d{2}\s+"
    r"(?:(?:오전|오후)\s*)?\d{1,2}:\d{2}\]\s*(.*)$"
)
_SPEAKER_PREFIX = re.compile(
    r"^([^:\n]{1,80}):\s*(.*)$"
)
_GRADE_COMMAND = re.compile(
    r"^\s*/grade(?:\s+.*)?$",
    re.IGNORECASE,
)
_CANCEL_COMMAND = re.compile(
    r"^\s*/cancel\s*$",
    re.IGNORECASE,
)
_END_MARKER = re.compile(r"^\s*끝[.]?\s*$")
_ZERO_WIDTH = re.compile(
    r"[\u200b-\u200d\u2060\ufeff]"
)
_PROTECTED_LABELS = {
    "문제",
    "[문제]",
    "답안",
    "[답안]",
    "답변",
    "배점",
    "주제",
}


def _hash_text(value: str) -> str:
    return hashlib.sha256(
        value.encode("utf-8")
    ).hexdigest()


def _clean_transport_lines(
    raw_text: str,
) -> tuple[list[str], list[str]]:
    events: list[str] = []
    cleaned: list[str] = []
    skip_bot_block = False

    for original_line in raw_text.splitlines():
        line = original_line.rstrip()
        timestamp_match = _TIMESTAMP_PREFIX.match(line)

        if timestamp_match:
            line = timestamp_match.group(1).strip()
            skip_bot_block = False
            events.append("timestamp_prefix_removed")

            if line.casefold().startswith("bot name:"):
                skip_bot_block = True
                events.append("bot_message_removed")
                continue

            speaker_match = _SPEAKER_PREFIX.match(line)
            if speaker_match:
                label = speaker_match.group(1).strip()
                body = speaker_match.group(2)

                if label not in _PROTECTED_LABELS:
                    line = body
                    events.append(
                        "speaker_prefix_removed"
                    )

        elif line.strip().casefold().startswith(
            "bot name:"
        ):
            skip_bot_block = True
            events.append("bot_message_removed")
            continue
        elif skip_bot_block:
            continue

        cleaned.append(line)

    return cleaned, events


def _select_last_grade_segment(
    lines: list[str],
    events: list[str],
) -> list[str]:
    marker_indexes = [
        index
        for index, line in enumerate(lines)
        if _GRADE_COMMAND.match(line)
    ]

    if not marker_indexes:
        return lines

    if len(marker_indexes) > 1:
        events.append(
            "nested_grade_segments_removed"
        )
    else:
        events.append("grade_command_removed")

    return lines[marker_indexes[-1] + 1 :]


_OCR_ASSISTANT_PREAMBLE_RE = re.compile(
    r"^\s*(?:업로드하신\s*)?스캔\s*문서의\s*.{0,60}"
    r"(?:정리한\s*(?:순수\s*)?텍스트|추출한\s*텍스트)입니다[.!]?\s*$"
)


def _remove_commands_and_end_markers(
    lines: list[str],
    events: list[str],
) -> list[str]:
    result: list[str] = []

    for line in lines:
        if _GRADE_COMMAND.match(line):
            events.append("grade_command_removed")
            continue
        if _CANCEL_COMMAND.match(line):
            events.append("cancel_command_removed")
            continue
        if _END_MARKER.match(line):
            events.append("end_marker_removed")
            continue
        result.append(line)

    while result and not result[0].strip():
        result.pop(0)

    while result and _OCR_ASSISTANT_PREAMBLE_RE.match(result[0]):
        result.pop(0)
        events.append("ocr_preamble_removed")
        while result and not result[0].strip():
            result.pop(0)

    while result and not result[-1].strip():
        result.pop()

    compact: list[str] = []
    blank_count = 0

    for line in result:
        if not line.strip():
            blank_count += 1
            if blank_count > 2:
                continue
        else:
            blank_count = 0

        compact.append(line.rstrip())

    return compact


QUESTION_ANSWER_BOUNDARY_VERSION = (
    "question_answer_boundary_v1"
)

_PROMPT_CONDITION_HEADER_RE = re.compile(
    r"^\s*(?:답안\s*작성\s*조건|작성\s*조건|답안\s*조건|평가\s*조건|유의\s*사항)\s*[:：]?\s*$"
)
_IMPERATIVE_EXAM_DIRECTIVE_RE = re.compile(
    r"(?:설명|제시|기술|논|포함|비교|서술|작성|구분|검토|평가|도출|산정|정리)"
    r"(?:하여\s*(?:설명|제시|기술|서술|논|비교))?"
    r"(?:하시오|하십시오|하라|할\s*것)\s*[.!?]?\s*$"
)


def _is_instruction_only_answer_body(answer_text: str) -> bool:
    """Return True when an extracted answer contains only prompt directives."""
    non_empty = [line.strip() for line in answer_text.splitlines() if line.strip()]
    if not non_empty:
        return False
    saw_condition_header = False
    remaining: list[str] = []
    for line in non_empty:
        if _PROMPT_CONDITION_HEADER_RE.match(line):
            saw_condition_header = True
            continue
        remaining.append(line)
    if saw_condition_header and not remaining:
        return True
    return bool(remaining) and all(
        _IMPERATIVE_EXAM_DIRECTIVE_RE.search(line) for line in remaining
    )


def _boundary_result(
    *,
    question_text: str,
    answer_text: str,
    status: str,
    confidence: str,
    question_start_line: int | None = None,
    answer_start_line: int | None = None,
) -> dict[str, Any]:
    question = question_text.strip()
    answer = answer_text.strip()
    separated = bool(
        question
        and answer
        and question != answer
    )
    if separated and _is_instruction_only_answer_body(answer):
        separated = False
        status = "instruction_only_answer_body"
        confidence = "low"
    manual_review_required = not separated

    return {
        "question_text": question,
        "answer_text": answer,
        "question_answer_boundary": {
            "version": QUESTION_ANSWER_BOUNDARY_VERSION,
            "status": status,
            "confidence": confidence,
            "question_answer_separated": separated,
            "question_equals_answer": bool(
                question
                and answer
                and question == answer
            ),
            "manual_review_required": (
                manual_review_required
            ),
            "confidence_ceiling": (
                "medium"
                if manual_review_required
                else "high"
            ),
            # 1-based line positions in normalized_text. These are useful
            # for auditing the split without retaining answer text in logs.
            "question_start_line": question_start_line,
            "answer_start_line": answer_start_line,
        },
    }


# Numbered question headings ("문제 1. ...") are explicit question markers,
# distinct from numbered answer sections ("1. 개요"). Avoid numeric decimals.
_QUESTION_LINE_MARKER = re.compile(
    r"^\s*(?:#{1,6}\s*)?(?:\[문제\]|문제\s*(?::|：|\d+\s*[.):](?!\d)))\s*",
    flags=re.IGNORECASE,
)
_ANSWER_LINE_MARKER = re.compile(
    r"^\s*(?:\[답안\]|답안(?:\s*[:：]|\s*$)|답변\s*[:：])\s*",
    flags=re.IGNORECASE,
)


def _with_wrapped_ocr_question_header(
    lines: list[str],
    question_start: int,
    question_text: str,
) -> str:
    """Prepend a short wrapped OCR header line right above an explicit marker."""
    if (
        question_start == 1
        and lines[0].strip()
        and len(lines[0].strip()) <= 80
        and not _NUMBERED_ANSWER_HEADING.match(lines[0])
        and not _ANSWER_LINE_MARKER.match(lines[0])
        and not re.match(r"^(?:\[\d+쪽\]|배점\s*:|세션\s*:|사진|끝\.?)$", lines[0].strip())
    ):
        return f"{lines[0].strip()} {question_text}".strip()
    return question_text


def _strip_question_marker(value: str) -> str:
    return _QUESTION_LINE_MARKER.sub("", str(value or ""), count=1).strip()


_STANDALONE_QUESTION_MARKER = re.compile(
    r"^\s*(?:#{1,6}\s*)?(?:\[문제\]|문제(?:\s*[:：]|\s+\d+\s*[.)]|\s*))\s*$",
    flags=re.IGNORECASE,
)
_ANSWER_BODY_HEADING = re.compile(
    r"^\s*(?:#{1,6}\s*)?(?:[-*•]\s*)?1\s*[.)]\s*"
    r"(?:배경|개요|서론)\b",
    flags=re.IGNORECASE,
)
_UNNUMBERED_ANSWER_INTRO_HEADING = re.compile(
    r"^\s*(?:#{1,6}\s*)?(?:배경|개요|서론)\s*[:：]?\s*$",
    flags=re.IGNORECASE,
)
_INLINE_QUESTION_BODY_MARKER = re.compile(
    r"^\s*(?:#{1,6}\s*)?(?:\[문제\]|문제\s*(?:\d+\s*[.):]?(?!\d)|[:：])?)\s*"
    r"(.+?(?:하시오|설명하라|설명하세요|제시하시오|논하시오|기술하시오|"
    r"비교하시오|구하시오|작성하시오)[.。]?)\s+"
    r"((?:서론|개요|배경|1\s*[.)])\s*[:：]?.+)$",
    flags=re.IGNORECASE,
)
_SECTION_START_LINE_RE = re.compile(
    r"^\s*(?:#{1,6}\s+\S|\d+\s*[.)]\s+\S|[①-⑳])"
)
_NUMBERED_ANSWER_HEADING = re.compile(
    r"^\s*(?:#{1,6}\s*)?(?:[-*•]\s*)?\d+\s*[.)]\s*"
    r"[^:：]{0,80}?(?:발생\s*원리|발생\s*기구|원리|영향|대책|저감|방지|개요|배경|"
    r"서론|본론|결론|특성|비교|설계|절차|검증|운영|현장|측정\s*원리|정의)"
    r"(?=$|[\s:：(/])",
    flags=re.IGNORECASE,
)
_LEADING_QUESTION_SENTENCE = re.compile(
    r"(?:하시오|설명하라|설명하세요|제시하시오|논하시오|기술하시오|"
    r"비교하시오|구하시오|작성하시오)[.。]?\s*$",
    flags=re.IGNORECASE,
)
_QUESTION_DEMAND_CUE = re.compile(
    r"(?:설명|비교|제시|논하|기술|구하|작성|선정|설계\s*기준)",
    flags=re.IGNORECASE,
)
_SERIALIZED_PATTERN = re.compile(
    r"['\"]pattern['\"]\s*:\s*(['\"])(.+?)\1",
    flags=re.IGNORECASE,
)


def _strip_scope_heading(value: str) -> str:
    return re.sub(
        r"^\s*(?:#{1,6}\s*|[-*•]\s*)",
        "",
        value,
        count=1,
    ).strip()


def _extract_submission_envelope(
    normalized_text: str,
) -> dict[str, Any]:
    lines = normalized_text.splitlines()

    # Explicit labels outrank any structural inference. A numbered answer
    # heading must not absorb a preceding [답안] marker into the question.
    explicit_question = next(
        (i for i, line in enumerate(lines) if _QUESTION_LINE_MARKER.match(line)),
        None,
    )
    if explicit_question is not None:
        explicit_answer = next(
            (
                i for i in range(explicit_question + 1, len(lines))
                if _ANSWER_LINE_MARKER.match(lines[i])
            ),
            None,
        )
        if explicit_answer is not None:
            answer_line = lines[explicit_answer]
            inline_answer = _ANSWER_LINE_MARKER.sub("", answer_line, count=1)
            answer_parts = [inline_answer] if inline_answer else []
            answer_parts.extend(lines[explicit_answer + 1:])
            return _boundary_result(
                question_text=_strip_question_marker(
                    "\n".join(lines[explicit_question:explicit_answer])
                ),
                answer_text="\n".join(answer_parts),
                status="explicit_question_answer_markers",
                confidence="high",
                question_start_line=explicit_question + 1,
                answer_start_line=explicit_answer + 1,
            )

    divider = re.search(
        r"={20,}",
        normalized_text,
    )
    if divider:
        return _boundary_result(
            question_text=_strip_question_marker(
                normalized_text[: divider.start()]
            ),
            answer_text=(
                normalized_text[divider.end() :]
            ),
            status="long_divider",
            confidence="high",
            question_start_line=1,
            answer_start_line=normalized_text.count("\n", 0, divider.end()) + 1,
        )

    problem_definition_index = None
    for index, line in enumerate(lines):
        if re.match(
            r"^\s*(?:📌\s*)?문제\s*정의\s*:?\s*$",
            line,
            flags=re.IGNORECASE,
        ):
            problem_definition_index = index
            break

    if problem_definition_index is not None:
        body_start = None
        for index in range(
            problem_definition_index + 1,
            len(lines),
        ):
            if re.match(
                r"^\s*(?:[🔹▶▷■□●○◆◇※★☆]\s*)?"
                r"1\s*[.)]\s*(?:배경|개요|서론)\b",
                lines[index],
                flags=re.IGNORECASE,
            ):
                body_start = index
                break

        if body_start is not None:
            return _boundary_result(
                question_text="\n".join(
                    lines[:body_start]
                ),
                answer_text="\n".join(
                    lines[body_start:]
                ),
                status=(
                    "problem_definition_body_marker"
                ),
                confidence="high",
                question_start_line=problem_definition_index + 1,
                answer_start_line=body_start + 1,
            )

    standalone_marker = next(
        (
            index for index, line in enumerate(lines)
            if _STANDALONE_QUESTION_MARKER.match(line)
        ),
        None,
    )
    if standalone_marker is not None:
        body_start = next(
            (
                index for index in range(standalone_marker + 1, len(lines))
                if (
                    _ANSWER_BODY_HEADING.match(lines[index])
                    or _UNNUMBERED_ANSWER_INTRO_HEADING.match(lines[index])
                    or _NUMBERED_ANSWER_HEADING.match(lines[index])
                )
            ),
            None,
        )
        if body_start is not None and body_start > standalone_marker + 1:
            return _boundary_result(
                question_text="\n".join(lines[standalone_marker + 1:body_start]),
                answer_text="\n".join(lines[body_start:]),
                status="standalone_question_marker_body_heading",
                confidence="high",
                question_start_line=standalone_marker + 2,
                answer_start_line=body_start + 1,
            )

    if (
        len(lines) >= 2
        and lines[0].strip()
        and _LEADING_QUESTION_SENTENCE.search(lines[0])
        and not _QUESTION_LINE_MARKER.match(lines[0])
    ):
        return _boundary_result(
            question_text=_strip_question_marker(lines[0]),
            answer_text="\n".join(lines[1:]),
            status="leading_question_sentence",
            confidence="high",
            question_start_line=1,
            answer_start_line=2,
        )

    early_body_start = next(
        (
            index for index in range(1, min(len(lines), 9))
            if (
                _ANSWER_BODY_HEADING.match(lines[index])
                or _UNNUMBERED_ANSWER_INTRO_HEADING.match(lines[index])
                or _NUMBERED_ANSWER_HEADING.match(lines[index])
            )
        ),
        None,
    )
    if (
        early_body_start is not None
        and not any(
            _QUESTION_LINE_MARKER.match(line)
            for line in lines[:early_body_start]
        )
    ):
        prefix_lines = [line for line in lines[:early_body_start] if line.strip()]
        prefix = "\n".join(prefix_lines).strip()
        serialized = _SERIALIZED_PATTERN.search(prefix_lines[0]) if prefix_lines else None
        if serialized:
            return _boundary_result(
                question_text=serialized.group(2),
                answer_text="\n".join(lines[early_body_start:]),
                status="serialized_question_pattern_body_heading",
                confidence="high",
                question_start_line=1,
                answer_start_line=early_body_start + 1,
            )
        answer_title = next(
            (
                re.sub(r"^\s*\[답안\]\s*", "", line, count=1).strip()
                for line in prefix_lines
                if re.match(r"^\s*\[답안\]\s*\S", line)
            ),
            "",
        )
        if answer_title and _QUESTION_DEMAND_CUE.search(answer_title):
            return _boundary_result(
                question_text=answer_title,
                answer_text="\n".join(lines[early_body_start:]),
                status="answer_title_scope_body_heading",
                confidence="medium",
                question_start_line=1,
                answer_start_line=early_body_start + 1,
            )
        short_title_before_intro = bool(
            _ANSWER_BODY_HEADING.match(lines[early_body_start])
            and 1 <= len(prefix_lines) <= 2
            and all(len(ln.strip()) <= 100 for ln in prefix_lines)
            and not _SECTION_START_LINE_RE.match(prefix_lines[0])
            and not re.match(r"^\s*[-*•]\s*", prefix_lines[0])
            and not _PROMPT_CONDITION_HEADER_RE.match(prefix_lines[0])
        )
        if (
            prefix
            and "[답안]" not in prefix
            and (
                _QUESTION_DEMAND_CUE.search(prefix)
                or re.match(r"^\s*#{1,6}\s+\S", prefix_lines[0])
                or short_title_before_intro
            )
        ):
            return _boundary_result(
                question_text="\n".join(
                    _strip_question_marker(_strip_scope_heading(line))
                    for line in prefix_lines
                ),
                answer_text="\n".join(lines[early_body_start:]),
                status="leading_question_scope_body_heading",
                confidence="high",
                question_start_line=1,
                answer_start_line=early_body_start + 1,
            )



    if len(lines) == 1:
        inline_match = _INLINE_QUESTION_BODY_MARKER.match(lines[0])
        if inline_match:
            return _boundary_result(
                question_text=inline_match.group(1),
                answer_text=inline_match.group(2),
                status="inline_question_sentence_body_marker",
                confidence="high",
                question_start_line=1,
                answer_start_line=1,
            )

    question_start = None

    for index, line in enumerate(lines):
        if _QUESTION_LINE_MARKER.match(line):
            question_start = index
            break

    if question_start is None:
        return _boundary_result(
            question_text="",
            answer_text=normalized_text,
            status="unknown_answer_only",
            confidence="low",
            answer_start_line=1,
        )

    answer_marker = None
    for index in range(
        question_start + 1,
        len(lines),
    ):
        if _ANSWER_LINE_MARKER.match(lines[index]):
            answer_marker = index
            break

    if answer_marker is not None:
        answer_line = lines[answer_marker]
        inline_answer = _ANSWER_LINE_MARKER.sub(
            "", answer_line, count=1,
        )
        answer_parts = []
        if inline_answer:
            answer_parts.append(inline_answer)
        answer_parts.extend(
            lines[answer_marker + 1 :]
        )
        return _boundary_result(
            question_text=_strip_question_marker(
                "\n".join(
                    lines[question_start:answer_marker]
                )
            ),
            answer_text="\n".join(answer_parts),
            status="explicit_question_answer_markers",
            confidence="high",
            question_start_line=question_start + 1,
            answer_start_line=answer_marker + 1,
        )

    # A numbered section heading marks the transition from a possibly
    # multi-line question to the answer body. The answer heading itself is
    # retained verbatim as part of the answer.
    inferred_answer_start = None
    for index in range(question_start + 1, len(lines)):
        if (
            _ANSWER_BODY_HEADING.match(lines[index])
            or _UNNUMBERED_ANSWER_INTRO_HEADING.match(lines[index])
        ):
            inferred_answer_start = index
            break
        if _NUMBERED_ANSWER_HEADING.match(lines[index]) and (
            (index == question_start + 1 and re.match(r"^\s*#{1,6}\s+", lines[index]))
            or any(not ln.strip() for ln in lines[question_start + 1:index])
        ):
            if not any(_SECTION_START_LINE_RE.match(ln) for ln in lines[question_start + 1:index]):
                inferred_answer_start = index
            break
    if inferred_answer_start is not None:
        raw_question = _strip_question_marker(
            "\n".join(lines[question_start:inferred_answer_start])
        )
        return _boundary_result(
            question_text=_with_wrapped_ocr_question_header(lines, question_start, raw_question),
            answer_text="\n".join(lines[inferred_answer_start:]),
            status="explicit_question_marker_inferred_numbered_body",
            confidence="high",
            question_start_line=question_start + 1,
            answer_start_line=inferred_answer_start + 1,
        )

    question_line = _with_wrapped_ocr_question_header(
        lines,
        question_start,
        _strip_question_marker(lines[question_start]),
    )
    answer_lines = lines[question_start + 1 :]

    return _boundary_result(
        question_text=question_line,
        answer_text="\n".join(answer_lines),
        status="explicit_question_line",
        confidence="high",
        question_start_line=question_start + 1,
        answer_start_line=question_start + 2 if answer_lines else None,
    )


def _extract_question_and_answer(
    normalized_text: str,
) -> tuple[str, str]:
    envelope = _extract_submission_envelope(
        normalized_text
    )
    return (
        str(envelope.get("question_text") or ""),
        str(envelope.get("answer_text") or ""),
    )


def normalize_grade_submission(
    value: Any,
) -> dict[str, Any]:
    raw_text = "" if value is None else str(value)
    normalized_unicode = unicodedata.normalize(
        # NFC preserves technical glyphs such as P₁ while still composing
        # canonically equivalent Hangul/Latin sequences. Parsing rules handle
        # compatibility variants explicitly instead of rewriting the answer.
        "NFC",
        raw_text,
    )
    normalized_unicode = _ZERO_WIDTH.sub(
        "",
        normalized_unicode,
    )

    lines, events = _clean_transport_lines(
        normalized_unicode
    )
    lines = _select_last_grade_segment(
        lines,
        events,
    )
    lines = _remove_commands_and_end_markers(
        lines,
        events,
    )

    normalized_text = "\n".join(lines).strip()
    envelope = _extract_submission_envelope(
        normalized_text
    )
    question_text = str(
        envelope.get("question_text") or ""
    )
    answer_text = str(
        envelope.get("answer_text") or ""
    )
    unique_events = list(dict.fromkeys(events))

    return {
        "schema_version": "1.0",
        "version": SUBMISSION_NORMALIZATION_VERSION,
        "marker": SUBMISSION_NORMALIZATION_MARKER,
        "changed": (
            normalized_text != raw_text.strip()
        ),
        "events": unique_events,
        "raw_sha256": _hash_text(raw_text),
        "normalized_sha256": _hash_text(
            normalized_text
        ),
        "raw_length": len(raw_text),
        "normalized_length": len(normalized_text),
        "question_text": question_text,
        "answer_text": answer_text,
        "question_answer_boundary": copy.deepcopy(
            envelope.get(
                "question_answer_boundary"
            )
            or {}
        ),
        "normalized_text": normalized_text,
    }


def _evidence_from_result(
    result: dict[str, Any],
) -> dict[str, Any]:
    evidence = {
        key: copy.deepcopy(item)
        for key, item in result.items()
        if key not in {
            "normalized_text",
            "answer_text",
        }
    }
    return evidence


def normalize_pipeline_call(
    target: Callable[..., Any],
    args: tuple[Any, ...],
    kwargs: dict[str, Any],
) -> tuple[
    tuple[Any, ...],
    dict[str, Any],
    dict[str, Any],
]:
    next_args = list(args)
    next_kwargs = dict(kwargs)
    selected_name = ""

    for candidate in ("raw_text", "input_text"):
        if candidate in next_kwargs:
            selected_name = candidate
            result = normalize_grade_submission(
                next_kwargs[candidate]
            )
            next_kwargs[candidate] = (
                result["normalized_text"]
            )
            evidence = _evidence_from_result(
                result
            )
            evidence["argument_name"] = candidate

            return (
                tuple(next_args),
                next_kwargs,
                evidence,
            )

    try:
        signature = inspect.signature(target)
        bound = signature.bind_partial(
            *next_args,
            **next_kwargs,
        )
    except (TypeError, ValueError):
        bound = None

    if bound is not None:
        for candidate in ("raw_text", "input_text"):
            if candidate in bound.arguments:
                selected_name = candidate
                result = normalize_grade_submission(
                    bound.arguments[candidate]
                )
                bound.arguments[candidate] = (
                    result["normalized_text"]
                )
                evidence = _evidence_from_result(
                    result
                )
                evidence[
                    "argument_name"
                ] = candidate

                return (
                    tuple(bound.args),
                    dict(bound.kwargs),
                    evidence,
                )

    if next_args and isinstance(next_args[0], str):
        result = normalize_grade_submission(
            next_args[0]
        )
        next_args[0] = result["normalized_text"]
        evidence = _evidence_from_result(result)
        evidence["argument_name"] = (
            "positional_0"
        )

        return (
            tuple(next_args),
            next_kwargs,
            evidence,
        )

    return (
        tuple(next_args),
        next_kwargs,
        {
            "schema_version": "1.0",
            "version": (
                SUBMISSION_NORMALIZATION_VERSION
            ),
            "marker": (
                SUBMISSION_NORMALIZATION_MARKER
            ),
            "changed": False,
            "events": ["text_argument_not_found"],
            "argument_name": "",
        },
    )


def attach_submission_normalization(
    grade: Any,
    evidence: dict[str, Any],
) -> Any:
    if not isinstance(grade, dict):
        return grade

    updated = copy.deepcopy(grade)
    updated["submission_normalization"] = (
        copy.deepcopy(evidence)
    )

    boundary = evidence.get(
        "question_answer_boundary"
    )
    if not isinstance(boundary, dict):
        boundary = {
            "version": QUESTION_ANSWER_BOUNDARY_VERSION,
            "status": "missing_boundary_evidence",
            "confidence": "low",
            "question_answer_separated": False,
            "question_equals_answer": False,
            "manual_review_required": True,
            "confidence_ceiling": "medium",
        }

    manual_review_required = bool(
        boundary.get("manual_review_required")
    )
    updated["grading_boundary_evaluation"] = (
        copy.deepcopy(boundary)
    )

    if not manual_review_required:
        return updated

    confidence_rank = {
        "low": 0,
        "medium": 1,
        "high": 2,
    }
    ceiling = str(
        boundary.get("confidence_ceiling")
        or "medium"
    ).strip().lower()
    if ceiling not in confidence_rank:
        ceiling = "medium"

    for key in (
        "confidence",
        "grade_confidence",
        "confidence_level",
    ):
        value = str(
            updated.get(key) or "medium"
        ).strip().lower()
        if confidence_rank.get(value, 1) > confidence_rank[ceiling]:
            updated[key] = ceiling

    updated["manual_review_required"] = True
    updated["strong_verdict_allowed"] = False
    updated["requirements_full_credit_allowed"] = False
    updated["question_type_locked"] = False
    updated["question_type_status"] = "provisional"

    warning = (
        "⚠ 문제문과 답안의 경계를 확정하지 못해 "
        "수동 검토가 필요합니다."
    )
    updated["question_boundary_warning"] = warning
    existing_warning = str(
        updated.get("question_type_warning") or ""
    ).strip()
    if warning not in existing_warning:
        updated["question_type_warning"] = (
            (existing_warning + " " + warning).strip()
        )

    return updated
