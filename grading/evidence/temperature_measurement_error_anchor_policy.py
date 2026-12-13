"""Bounded misconception guard for temperature_measurement_error_heat_transfer."""

from __future__ import annotations

import re
import unicodedata

TEMPERATURE_ERROR_TOPIC_ID = "temperature_measurement_error_heat_transfer"

_QUOTED_OR_NEGATED = re.compile(
    r'["“”「」『』\'`]|(?:라고|라는)\s*(?:주장|가정|인용|오해|표현|단정|오류|생각|말)|'
    r"틀린\s*(?:주장|예|표현|논리|생각)|잘못된\s*(?:주장|예|표현|논리|생각)|오개념|오해|혼동|"
    r"(?:금지|해서는\s*안|아니다|아니며|아니라|아니고|아니므로|볼\s*수\s*없|볼\s*것이\s*아니|"
    r"단정(?:하|할\s*수)\s*(?:없|않|지\s*않)|틀리|잘못)"
)

_HEAT_TRANSFER_PATHS_DENIED = re.compile(
    r"(?:전도|대류|복사|열전달).{0,36}"
    r"(?:무관|큰\s*관계(?:가|는|도)?\s*없|관계(?:가|는|도)?\s*(?:없|크지\s*않)|"
    r"영향(?:이|은)?\s*(?:없|미미))"
)

_CALIBRATION_ALONE_SOLVES = re.compile(
    r"(?:센서\s*)?(?:교정|정확도)\s*만.{0,22}(?:하면|으로).{0,18}(?:해결|충분)"
)

_THERMOWELL_ALWAYS_ACCURATE = re.compile(
    r"(?:보호관|써모웰|thermowell).{0,36}(?:항상|무조건|언제나).{0,24}"
    r"(?:정확도.{0,12}(?:향상|개선|높)|오차.{0,8}없)"
)

_FIXED_IMMERSION_SUFFICIENT = re.compile(
    r"(?:담금\s*깊이|삽입\s*깊이).{0,24}(?:80\s*mm|일정).{0,24}"
    r"(?:모든\s*현장|항상|무조건).{0,12}(?:충분|가능)"
)

_REPLACEMENT_CALIBRATION_ONLY = re.compile(
    r"(?:대책|해결).{0,28}(?:교체|교정).{0,24}(?:만|하면\s*(?:된다|충분))"
)


def _norm(value: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", value).casefold()).strip()


def _find_wrong_spans(
    answer_text: str,
    patterns: tuple[re.Pattern[str], ...],
) -> list[dict[str, int]]:
    spans: list[dict[str, int]] = []
    start = 0
    for raw_line in answer_text.splitlines(keepends=True):
        raw_content = raw_line.rstrip("\r\n")
        end = start + len(raw_content)
        norm = _norm(raw_content)
        if (
            norm
            and any(pat.search(norm) for pat in patterns)
            and not (_QUOTED_OR_NEGATED.search(raw_content) or _QUOTED_OR_NEGATED.search(norm))
        ):
            spans.append({"start": start, "end": end})
        start += len(raw_line)
    return spans


def evaluate_temperature_error_misconception(
    anchor_id: str,
    answer_text: str,
) -> tuple[str, list[dict[str, int]]] | None:
    """Return ('WRONG', spans) when an explicit misconception is asserted; else None."""
    if anchor_id == "temperature_heat_transfer_error_paths":
        spans = _find_wrong_spans(
            answer_text,
            (_HEAT_TRANSFER_PATHS_DENIED, _CALIBRATION_ALONE_SOLVES),
        )
        if spans:
            return "WRONG", spans
    elif anchor_id == "temperature_error_reduction_measures":
        spans = _find_wrong_spans(
            answer_text,
            (
                _THERMOWELL_ALWAYS_ACCURATE,
                _FIXED_IMMERSION_SUFFICIENT,
                _REPLACEMENT_CALIBRATION_ONLY,
            ),
        )
        if spans:
            return "WRONG", spans
    return None
