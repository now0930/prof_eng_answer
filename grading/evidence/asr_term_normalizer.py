"""ASR/STT normalization candidate extractor with raw-text preservation.

Extracts candidate corrections (e.g. "중복 석계" -> "중복설계",
"신뢰성 블럭도" -> "신뢰성 블록도", "kout of n" -> "k-out-of-n",
contextual "1002" -> "1oo2") without mutating the original answer text.
Each candidate records its exact original span, confidence, decision
("accepted", "rejected", or "held"), rationale, and scoring usage.
"""

from __future__ import annotations

import hashlib
import re
import unicodedata
from typing import Any

VERSION = "asr_term_normalizer_v1"
RBD_TOPIC_ID = "reliability_block_diagram_importance_analysis_redundancy_design"

_STANDARD_RULES: tuple[tuple[str, re.Pattern[str], str, float, str], ...] = (
    (
        "orthographic_rbd_korean",
        re.compile(r"신뢰성\s*블럭도|신뢰도\s*블럭도|신뢰성블럭도"),
        "신뢰성 블록도",
        0.95,
        "표준 외래어 표기/띄어쓰기 변형('블럭도'→'블록도')으로 높은 신뢰도 후보 채택",
    ),
    (
        "orthographic_k_out_of_n",
        re.compile(
            r"(?<![a-zA-Z])(?:kout\s*of\s*n|k\s+out\s+of\s+n|koutofn|케이\s*아웃\s*오브\s*엔)(?![a-zA-Z])",
            re.IGNORECASE,
        ),
        "k-out-of-n",
        0.92,
        "표준 Voting 표기('k-out-of-n')의 음성인식/띄어쓰기 변형으로 후보 채택",
    ),
    (
        "orthographic_ccf_korean",
        re.compile(r"공통\s+원인\s*고장|공통원인\s+고장"),
        "공통원인고장",
        0.93,
        "공통원인고장 띄어쓰기 변형으로 후보 채택",
    ),
    (
        "phonetic_ccf_korean",
        re.compile(r"씨씨에프"),
        "CCF",
        0.90,
        "음성인식 한글 음차('씨씨에프'→'CCF') 후보 채택",
    ),
    (
        "ocr_shot_down",
        re.compile(r"shot\s*down", re.IGNORECASE),
        "shutdown",
        0.92,
        "영문 필기/OCR 오인식('Shot down'→'shutdown') 후보 채택",
    ),
    (
        "ocr_rmg_bus",
        re.compile(r"rmg\s*bus", re.IGNORECASE),
        "ring bus",
        0.90,
        "영문 필기/OCR 오인식('Rmg bus'→'ring bus') 후보 채택",
    ),
    (
        "ocr_self_dragonize",
        re.compile(r"self\s*dragoniz(?:e|ing|ation)?", re.IGNORECASE),
        "self diagnosis",
        0.92,
        "영문 필기/OCR 오인식('Self dragonize'→'self diagnosis') 후보 채택",
    ),
    (
        "ocr_bath_tube",
        re.compile(r"bath\s*tube", re.IGNORECASE),
        "bathtub",
        0.93,
        "영문 표기 변형('bath tube'→'bathtub') 후보 채택",
    ),
    (
        "ocr_weak_link_boan",
        re.compile(r"weak\s*link\s*보안", re.IGNORECASE),
        "weak link 보완",
        0.91,
        "한영 혼용 오타/OCR 변형('Weak Link 보안'→'weak link 보완') 후보 채택",
    ),
    (
        "ocr_sinroedo_hangsang",
        re.compile(r"신뢰도\s*항상"),
        "신뢰도 향상",
        0.90,
        "오타/OCR 변형('신뢰도 항상'→'신뢰도 향상') 후보 채택",
    ),
)

_PHONETIC_REDUNDANCY_PAT = re.compile(
    r"중복\s*석계|중복\s*성계|중복\s*설게|중복설게|이중\s*석계"
)
_BARE_SEOKGYE_PAT = re.compile(r"(?<!중복\s)(?<!중복)(?<!이중\s)(?<!이중)석계")
_OCR_SANGJUNGHWA_PAT = re.compile(r"상중화")
_REDUNDANCY_CONTEXT_PAT = re.compile(
    r"이중화|중복|redundancy|voting|보팅|구조|전환",
    re.IGNORECASE,
)
_OCR_X00_PAT = re.compile(r"(?<![0-9a-zA-Z])x00(?![0-9a-zA-Z])", re.IGNORECASE)

_NUMERIC_VOTING_PAT = re.compile(
    r"(?<![0-9a-zA-Z])(1002|2003|2002|1003)(?![0-9a-zA-Z])"
)
_NUMERIC_VOTING_MAP = {
    "1002": "1oo2",
    "2003": "2oo3",
    "2002": "2oo2",
    "1003": "1oo3",
}
_NON_VOTING_SUFFIX_PAT = re.compile(
    r"^(?:\s*(?:년|월|일|원|개|명|번|호|회|시간|분|초|℃|°c|bar|kpa|mpa|ma|hz|%|mm|cm|m(?![a-z]))|[./-]\d)",
    re.IGNORECASE,
)
_DOMAIN_CONTEXT_PAT = re.compile(
    r"rbd|신뢰성\s*블[록럭]도|신뢰도|부품\s*중요도|중요도|voting|보팅|"
    r"redundancy|중복|이중화|삼중화|석계|설계",
    re.IGNORECASE,
)
_VOTING_CONTEXT_PAT = re.compile(
    r"voting|보팅|중복|이중화|삼중화|redundancy|구조|방식|채널|트립|trip|"
    r"k[\s-]*out[\s-]*of[\s-]*n|kout|1oo2|2oo3|2oo2|신뢰도|안전|가용|다수결|고장|(?:중복|이중)\s*석계",
    re.IGNORECASE,
)


def _norm(value: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", value).casefold()).strip()


def _line_bounds_at(text: str, pos: int) -> tuple[int, int]:
    line_start = text.rfind("\n", 0, pos)
    line_start = 0 if line_start == -1 else line_start + 1
    line_end = text.find("\n", pos)
    if line_end == -1:
        line_end = len(text)
    return line_start, line_end


def extract_asr_normalization_candidates(
    answer_text: str,
    *,
    topic_id: str | None = None,
) -> dict[str, Any]:
    """Extract ASR/orthographic normalization candidates without mutating raw text."""
    text = str(answer_text or "")
    raw_sha256 = hashlib.sha256(text.encode("utf-8")).hexdigest()
    if topic_id is not None and topic_id != RBD_TOPIC_ID:
        return {
            "version": VERSION,
            "topic_id": topic_id,
            "raw_text_preserved": True,
            "raw_sha256": raw_sha256,
            "score_effect": "candidate_evidence_only",
            "candidates": [],
            "summary": {"total": 0, "accepted": 0, "rejected": 0, "held": 0},
        }

    candidates: list[dict[str, Any]] = []
    occupied_spans: list[tuple[int, int]] = []

    def _overlaps(start: int, end: int) -> bool:
        return any(not (end <= s or start >= e) for s, e in occupied_spans)

    for rule_id, pattern, canonical, confidence, reason in _STANDARD_RULES:
        for match in pattern.finditer(text):
            start, end = match.start(), match.end()
            if _overlaps(start, end):
                continue
            raw_slice = text[start:end]
            if raw_slice == canonical:
                continue
            occupied_spans.append((start, end))
            candidates.append({
                "rule_id": rule_id,
                "source_span": {"start": start, "end": end},
                "raw_text": raw_slice,
                "normalized_candidate": canonical,
                "confidence": confidence,
                "decision": "accepted",
                "reason": reason,
                "used_in_scoring": True,
                "scoring_evidence": f"원문('{raw_slice}') 보존 + 표준 용어('{canonical}') 후보 매칭",
                "max_evidence_level_alone": None,
            })

    has_domain_context = bool(_DOMAIN_CONTEXT_PAT.search(text)) or topic_id == RBD_TOPIC_ID
    for match in _PHONETIC_REDUNDANCY_PAT.finditer(text):
        start, end = match.start(), match.end()
        if _overlaps(start, end):
            continue
        raw_slice = text[start:end]
        occupied_spans.append((start, end))
        if has_domain_context:
            candidates.append({
                "rule_id": "phonetic_redundancy_design",
                "source_span": {"start": start, "end": end},
                "raw_text": raw_slice,
                "normalized_candidate": "중복설계",
                "confidence": 0.85,
                "decision": "accepted",
                "reason": "문맥상 신뢰도·중복설계 주제와 일치하는 음성인식 음차 오류 후보로 제한 채택",
                "used_in_scoring": True,
                "scoring_evidence": "원문 보존 + 문맥 확인 후 제한적 근거 후보(단독 SATISFIED 불가)",
                "max_evidence_level_alone": "MENTION",
            })
        else:
            candidates.append({
                "rule_id": "phonetic_redundancy_design",
                "source_span": {"start": start, "end": end},
                "raw_text": raw_slice,
                "normalized_candidate": "중복설계",
                "confidence": 0.45,
                "decision": "held",
                "reason": "주변 신뢰도·중복설계 문맥이 부족하여 불확실 후보로 보류",
                "used_in_scoring": False,
                "scoring_evidence": "",
                "max_evidence_level_alone": "MENTION",
            })

    for match in _BARE_SEOKGYE_PAT.finditer(text):
        start, end = match.start(), match.end()
        if _overlaps(start, end):
            continue
        raw_slice = text[start:end]
        occupied_spans.append((start, end))
        candidates.append({
            "rule_id": "phonetic_bare_seokgye_held",
            "source_span": {"start": start, "end": end},
            "raw_text": raw_slice,
            "normalized_candidate": "중복설계",
            "confidence": 0.35,
            "decision": "held",
            "reason": "단독 '석계' 표현은 중복설계로 확정할 문맥 근거가 불충분하여 보류(점수 미반영)",
            "used_in_scoring": False,
            "scoring_evidence": "",
            "max_evidence_level_alone": "MENTION",
        })

    for match in _NUMERIC_VOTING_PAT.finditer(text):
        start, end = match.start(), match.end()
        if _overlaps(start, end):
            continue
        raw_slice = match.group(1)
        canonical = _NUMERIC_VOTING_MAP[raw_slice]
        trailing = text[end : end + 16]
        if _NON_VOTING_SUFFIX_PAT.match(trailing):
            occupied_spans.append((start, end))
            candidates.append({
                "rule_id": "numeric_voting_ocr_asr",
                "source_span": {"start": start, "end": end},
                "raw_text": raw_slice,
                "normalized_candidate": canonical,
                "confidence": 0.15,
                "decision": "rejected",
                "reason": "연도·단위·일반 수치 표기 문맥이므로 Voting 구조 후보 기각",
                "used_in_scoring": False,
                "scoring_evidence": "",
                "max_evidence_level_alone": "MENTION",
            })
            continue

        line_start, line_end = _line_bounds_at(text, start)
        win_start = min(line_start, max(0, start - 45))
        win_end = max(line_end, min(len(text), end + 45))
        context_window = text[win_start:start] + " " + text[end:win_end]
        occupied_spans.append((start, end))
        if _VOTING_CONTEXT_PAT.search(context_window):
            candidates.append({
                "rule_id": "numeric_voting_ocr_asr",
                "source_span": {"start": start, "end": end},
                "raw_text": raw_slice,
                "normalized_candidate": canonical,
                "confidence": 0.82,
                "decision": "accepted",
                "reason": f"주변 Voting·중복설계 문맥이 확인되어 '{raw_slice}'→'{canonical}' 후보 제한 채택",
                "used_in_scoring": True,
                "scoring_evidence": "원문 숫자 오인식 구간 보존 + Voting/중복설계 문맥 확인(단독 SATISFIED 불가)",
                "max_evidence_level_alone": "MENTION",
            })
        else:
            candidates.append({
                "rule_id": "numeric_voting_ocr_asr",
                "source_span": {"start": start, "end": end},
                "raw_text": raw_slice,
                "normalized_candidate": canonical,
                "confidence": 0.40,
                "decision": "held",
                "reason": "주변 Voting·중복설계 문맥이 부족해 불확실 후보로 보류(임의 확정 및 점수 부여 금지)",
                "used_in_scoring": False,
                "scoring_evidence": "",
                "max_evidence_level_alone": "MENTION",
            })

    for match in _OCR_SANGJUNGHWA_PAT.finditer(text):
        start, end = match.start(), match.end()
        if _overlaps(start, end):
            continue
        raw_slice = text[start:end]
        line_start, line_end = _line_bounds_at(text, start)
        win_start = min(line_start, max(0, start - 45))
        win_end = max(line_end, min(len(text), end + 45))
        context_window = text[win_start:start] + " " + text[end:win_end]
        occupied_spans.append((start, end))
        if _REDUNDANCY_CONTEXT_PAT.search(context_window):
            candidates.append({
                "rule_id": "ocr_sangjunghwa_samjunghwa",
                "source_span": {"start": start, "end": end},
                "raw_text": raw_slice,
                "normalized_candidate": "삼중화",
                "confidence": 0.84,
                "decision": "accepted",
                "reason": "주변 이중화·중복설계 문맥이 확인되어 '상중화'→'삼중화' 후보 제한 채택",
                "used_in_scoring": True,
                "scoring_evidence": "원문('상중화') 보존 + 중복설계 문맥 확인 후 제한적 근거 후보(단독 SATISFIED 불가)",
                "max_evidence_level_alone": "MENTION",
            })
        else:
            candidates.append({
                "rule_id": "ocr_sangjunghwa_samjunghwa",
                "source_span": {"start": start, "end": end},
                "raw_text": raw_slice,
                "normalized_candidate": "삼중화",
                "confidence": 0.40,
                "decision": "held",
                "reason": "주변 이중화·중복설계 문맥이 부족해 '상중화' 후보 보류(점수 미반영)",
                "used_in_scoring": False,
                "scoring_evidence": "",
                "max_evidence_level_alone": "MENTION",
            })

    for match in _OCR_X00_PAT.finditer(text):
        start, end = match.start(), match.end()
        if _overlaps(start, end):
            continue
        raw_slice = text[start:end]
        line_start, line_end = _line_bounds_at(text, start)
        win_start = min(line_start, max(0, start - 45))
        win_end = max(line_end, min(len(text), end + 45))
        context_window = text[win_start:start] + " " + text[end:win_end]
        occupied_spans.append((start, end))
        if _VOTING_CONTEXT_PAT.search(context_window):
            candidates.append({
                "rule_id": "ocr_x00_k_out_of_n",
                "source_span": {"start": start, "end": end},
                "raw_text": raw_slice,
                "normalized_candidate": "k-out-of-n",
                "confidence": 0.80,
                "decision": "accepted",
                "reason": "주변 Voting·중복설계 문맥이 확인되어 'x00'→'k-out-of-n' 후보 제한 채택",
                "used_in_scoring": True,
                "scoring_evidence": "원문('x00') 보존 + Voting/중복설계 문맥 확인(단독 SATISFIED 불가)",
                "max_evidence_level_alone": "MENTION",
            })
        else:
            candidates.append({
                "rule_id": "ocr_x00_k_out_of_n",
                "source_span": {"start": start, "end": end},
                "raw_text": raw_slice,
                "normalized_candidate": "k-out-of-n",
                "confidence": 0.38,
                "decision": "held",
                "reason": "주변 Voting·중복설계 문맥이 부족해 'x00' 후보 보류(점수 미반영)",
                "used_in_scoring": False,
                "scoring_evidence": "",
                "max_evidence_level_alone": "MENTION",
            })

    candidates.sort(key=lambda item: (item["source_span"]["start"], item["source_span"]["end"]))
    return {
        "version": VERSION,
        "topic_id": topic_id,
        "raw_text_preserved": True,
        "raw_sha256": raw_sha256,
        "score_effect": "candidate_evidence_only",
        "candidates": candidates,
        "summary": {
            "total": len(candidates),
            "accepted": sum(c["decision"] == "accepted" for c in candidates),
            "rejected": sum(c["decision"] == "rejected" for c in candidates),
            "held": sum(c["decision"] == "held" for c in candidates),
        },
    }


def build_candidate_normalized_lines(
    answer_text: str,
    audit: dict[str, Any],
) -> list[tuple[int, int, str, str, list[dict[str, Any]]]]:
    """Build per-line normalized view with only accepted candidates applied.

    Returns tuples of `(start, end, raw_line, normalized_line, accepted_candidates_on_line)`.
    Original `answer_text` and `(start, end)` offsets are never mutated.
    """
    accepted = [
        c for c in audit.get("candidates", [])
        if c.get("decision") == "accepted"
    ]
    rows: list[tuple[int, int, str, str, list[dict[str, Any]]]] = []
    start = 0
    for raw_line in answer_text.splitlines(keepends=True):
        raw_content = raw_line.rstrip("\r\n")
        end = start + len(raw_content)
        line_cands = [
            c for c in accepted
            if c["source_span"]["start"] >= start and c["source_span"]["end"] <= end
        ]
        candidate_text = raw_content
        for cand in sorted(
            line_cands,
            key=lambda c: c["source_span"]["start"],
            reverse=True,
        ):
            rel_start = cand["source_span"]["start"] - start
            rel_end = cand["source_span"]["end"] - start
            candidate_text = (
                candidate_text[:rel_start]
                + str(cand["normalized_candidate"])
                + candidate_text[rel_end:]
            )
        norm = _norm(candidate_text)
        if norm:
            rows.append((start, end, raw_content, norm, line_cands))
        start += len(raw_line)
    return rows
