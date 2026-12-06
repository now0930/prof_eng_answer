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


_BARE_NEED_ONLY_PAT = re.compile(
    r"^(?:[-*•]\s*)?(?:[a-z0-9가-힣/()·+\s]{1,28})\s*(?:기법|방식|방법|기술|적용|도입)?\s*(?:필요|사용|적용|고려|중요|있음|등)\s*\.?$"
)
_ENGINEERING_ACTION_PAT = re.compile(
    r"선정|결정|비교|절충|검증|교정|점검|관리|계산|환산|보상|측정|설치|유지|최소화|확보|방지|저감|진단|분리|확인|적용하|고려하|수립|평가"
)
_ENUMERATION_DELIM_PAT = re.compile(r"[,/·]")


def is_bare_term_enumeration_clause(text: str) -> bool:
    """Return True when a clause merely lists technical terms without engineering rationale."""
    norm = re.sub(
        r"\s+",
        " ",
        unicodedata.normalize("NFKC", str(text or "")).casefold(),
    ).strip()
    if not norm:
        return True
    if _BARE_NEED_ONLY_PAT.match(norm) and not _ENGINEERING_ACTION_PAT.search(norm):
        return True
    # Comma/slash-separated term list with no engineering action/condition verb
    if len(_ENUMERATION_DELIM_PAT.findall(norm)) >= 2 and not _ENGINEERING_ACTION_PAT.search(norm):
        return True
    return False
