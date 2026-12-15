"""Bounded misconception guard for fieldbus_serial_reliability_diagnostics."""

from __future__ import annotations

import re
import unicodedata

FIELDBUS_TOPIC_ID = "fieldbus_serial_reliability_diagnostics"

_QUOTED_OR_NEGATED = re.compile(
    r'["“”「」『』\'`]|(?:라고|라는)\s*(?:주장|가정|인용|오해|표현|단정|오류|생각|말)|'
    r"틀린\s*(?:주장|예|표현|논리|생각)|잘못된\s*(?:주장|예|표현|논리|생각)|"
    r"오개념|오해|혼동|오류|주의|별개|구분|다르|아니며|아니라|아니고|아니다|틀리|잘못"
)

_CAN_RS485_CONFLATION_RE = re.compile(
    r"(?<![a-z])can\s*(?:통신)?\s*(?:에\s*)?기반(?:한|의)?\s*rs[\s-]*485|"
    r"rs[\s-]*485\s*(?:에\s*)?기반(?:한|의)?\s*can(?![a-z])"
)


def _norm(value: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", value).casefold()).strip()


def evaluate_fieldbus_misconception(
    anchor_id: str,
    answer_text: str,
) -> tuple[str, list[dict[str, int]]] | None:
    """Return ('WRONG', spans) when physical-layer CAN/RS-485 conflation is asserted."""
    if anchor_id != "fb_physical_layer_differential":
        return None
    spans: list[dict[str, int]] = []
    start = 0
    for raw_line in answer_text.splitlines(keepends=True):
        raw_content = raw_line.rstrip("\r\n")
        end = start + len(raw_content)
        norm = _norm(raw_content)
        if (
            norm
            and _CAN_RS485_CONFLATION_RE.search(norm)
            and not (_QUOTED_OR_NEGATED.search(raw_content) or _QUOTED_OR_NEGATED.search(norm))
        ):
            spans.append({"start": start, "end": end})
        start += len(raw_line)
    if spans:
        return "WRONG", spans
    return None
