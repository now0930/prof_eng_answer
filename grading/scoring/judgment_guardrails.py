"""Conservative engineering-judgment guardrails shared by D evaluators."""

from __future__ import annotations

import re
import unicodedata

_SELF_DIAGNOSIS_PAT = re.compile(
    r"자가\s*진단|self[\s-]*diagnos(?:is|tic)|내부\s*진단"
)
_SIL_CLAIM_PAT = re.compile(
    r"(?:\bsil\b|안전\s*무결성\s*수준).{0,24}(?:충족|달성|만족|확보|인증|가능|충분|부합)|"
    r"(?:충족|달성|만족|확보|인증).{0,16}(?:\bsil\b|안전\s*무결성\s*수준)"
)
_INDEPENDENT_SIL_BASIS_PAT = re.compile(
    r"\bpfd(?:avg)?\b|\bpfh\b|\bhft\b|\bsff\b|proof\s*test|실증\s*시험|정기\s*기능\s*시험|"
    r"iec\s*61508|iec\s*61511|체계적\s*능력|systematic\s*capability|"
    r"고장률|failure\s*rate|다중화|voting|1oo2|2oo3|아키텍처\s*제약"
)
_SIL_NEGATION_PAT = re.compile(
    r"(?:충족|달성|만족|확보)(?:할\s*수\s*없|하지\s*못|하기\s*어렵|불가)|"
    r"만으로(?:는)?\s*(?:\bsil\b|안전\s*무결성).{0,20}(?:불가|부족|아니|안\s*됨|어렵|없)"
)


def is_unsupported_sil_self_diagnosis_claim(text: str) -> bool:
    """Return True when text claims SIL compliance from self-diagnosis alone."""
    norm = re.sub(
        r"\s+",
        " ",
        unicodedata.normalize("NFKC", str(text or "")).casefold(),
    ).strip()
    if not norm:
        return False
    if not (_SELF_DIAGNOSIS_PAT.search(norm) and _SIL_CLAIM_PAT.search(norm)):
        return False
    if _SIL_NEGATION_PAT.search(norm):
        return False
    if _INDEPENDENT_SIL_BASIS_PAT.search(norm):
        return False
    return True
