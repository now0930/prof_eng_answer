from __future__ import annotations

import hashlib
import json
import os
import re
from typing import Any, Callable

from grading.scoring.judgment_guardrails import is_unsupported_sil_self_diagnosis_claim

D_MIN_SCORE = 0.0
D_MAX_SCORE = 6.0
D_SCORE_STEP = 0.5
VERSION = "qualitative_d_intent_v1"
MARKER = "QUALITATIVE_D_INTENT_V1"


def _round_to_step(value: float, step: float = D_SCORE_STEP) -> float:
    clamped = max(D_MIN_SCORE, min(D_MAX_SCORE, float(value)))
    snapped = round(clamped / step) * step
    return round(max(D_MIN_SCORE, min(D_MAX_SCORE, snapped)), 2)


def _normalize_text(value: str) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def is_llm_api_key_error(exc: Exception) -> bool:
    """Return True if an LLM transport exception indicates an API key/auth failure."""
    code = getattr(exc, "code", None)
    if code in {401, 403}:
        return True
    detail = str(exc).casefold()
    return any(
        token in detail
        for token in (
            "api_key_invalid",
            "api key not valid",
            "invalid api key",
            "invalid_api_key",
            "missing_api_key",
            "unauthorized",
            "unauthenticated",
            "permission_denied",
            "authentication",
            "http error 401",
            "http error 403",
        )
    )


def build_question_intent_contract(
    question_text: str,
    *,
    topic_id: str | None = None,
    topic_ids: list[str] | None = None,
    requirements: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Build a question-level intent contract prior to answer evaluation."""
    q = _normalize_text(question_text)
    req_rows = [r for r in (requirements or []) if isinstance(r, dict)]

    allowed_req_ids: list[str] = []
    allowed_anchor_ids: list[str] = []
    wrong_spans: list[str] = []

    for row in req_rows:
        rid = str(row.get("requirement_id") or "").strip()
        aid = str(row.get("anchor_id") or row.get("id") or "").strip()
        if rid:
            allowed_req_ids.append(rid)
        if aid:
            allowed_anchor_ids.append(aid)
        status = str(row.get("status") or "").strip().upper()
        ev_text = str(row.get("evidence_text") or "").strip()
        if status == "WRONG" and ev_text:
            wrong_spans.append(ev_text)

    intents: list[dict[str, Any]] = []
    if any(k in q for k in ("진단", "원인", "대책", "조치", "신뢰성")):
        intents.append({
            "intent_id": "INT_DIAGNOSIS_JUDGMENT",
            "description": "문제 상황의 원인·영향 요인을 짚고 현장 맥락에 맞는 진단·대응·판단 기준을 제시한다.",
            "expected_actions": ["원인/요인 분석", "조건·기준 검토", "현장 적용/조치 판단"],
            "importance": "core",
            "allowed_requirement_ids": allowed_req_ids,
            "allowed_anchor_ids": allowed_anchor_ids,
        })
    if any(k in q for k in ("비교", "선정", "차이", "장단점", "선택")):
        intents.append({
            "intent_id": "INT_COMPARATIVE_SELECTION",
            "description": "비교 기준과 적용 조건을 바탕으로 대안·방식의 적합성을 판단한다.",
            "expected_actions": ["비교축 설정", "장단점·트레이드오프 검토", "적용 조건 명시"],
            "importance": "core",
            "allowed_requirement_ids": allowed_req_ids,
            "allowed_anchor_ids": allowed_anchor_ids,
        })
    if not intents:
        intents.append({
            "intent_id": "INT_CORE_PROBLEM_JUDGMENT",
            "description": "질문이 요구하는 핵심 쟁점에 대해 근거와 조건을 갖춘 현장 판단을 제시한다.",
            "expected_actions": ["핵심 쟁점 대응", "조건·한계 명시", "실무 적용 연결"],
            "importance": "core",
            "allowed_requirement_ids": allowed_req_ids,
            "allowed_anchor_ids": allowed_anchor_ids,
        })

    contract_payload = {
        "question_text": q,
        "topic_id": topic_id,
        "topic_ids": list(topic_ids or []),
        "intents": intents,
    }
    contract_id = "ic_" + hashlib.sha256(
        json.dumps(contract_payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()[:12]

    return {
        "contract_id": contract_id,
        "version": VERSION,
        "question_text": q,
        "topic_id": topic_id,
        "topic_ids": list(topic_ids or []),
        "intents": intents,
        "allowed_requirement_ids": allowed_req_ids,
        "allowed_anchor_ids": allowed_anchor_ids,
        "disallowed_wrong_spans": wrong_spans,
    }


def _default_d_prompt(
    intent_contract: dict[str, Any],
    answer_text: str,
    abc_breakdown: dict[str, Any],
    d_baseline: float,
) -> str:
    return json.dumps(
        {
            "task": "evaluate_d_engineering_judgment_against_question_intent",
            "rules": [
                "Only propose adjustment for D_engineering_judgment (0.0 to 6.0, step 0.5).",
                "Do not propose changes to A, B, C, E, total_score, or pass/fail.",
                "Every evidence quote must appear verbatim inside answer_text and must not come from WRONG spans.",
                "Use 15.0/25.0 as the passing reference line and reward only facts/judgments aligned with the question intent and answer claim (ignore off-intent items).",
                "Evaluate D conservatively: reward concrete application conditions, operational countermeasures, and justified maintenance rationale; never award credit for claiming SIL compliance from self-diagnosis alone.",
                "Reserve D >= 4.0/6.0 for answers that substantiate engineering judgments with quantitative criteria (e.g., THD/TDD %, cost/loss comparisons), structured tradeoff tables/diagrams, or explicit verification bounds; keep concise prose-only answers without those artifacts in 2.5~3.5/6.0.",
            ],
            "intent_contract": intent_contract,
            "d_baseline": d_baseline,
            "abc_breakdown": abc_breakdown,
            "answer_text": answer_text,
        },
        ensure_ascii=False,
    )


def _extract_json_object(raw_text: str) -> dict[str, Any]:
    """Extract a JSON object from raw LLM text, fenced code blocks, or mixed prose."""
    content = str(raw_text or "").strip()
    if not content:
        raise ValueError("empty_llm_response")

    try:
        parsed = json.loads(content)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass

    fenced_matches = re.findall(r"```(?:json)?\s*([\s\S]*?)```", content, flags=re.IGNORECASE)
    for block in fenced_matches:
        candidate = block.strip()
        if not candidate:
            continue
        try:
            parsed = json.loads(candidate)
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            continue

    decoder = json.JSONDecoder()
    for idx, ch in enumerate(content):
        if ch != "{":
            continue
        try:
            parsed, _end = decoder.raw_decode(content[idx:])
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            continue

    raise ValueError("no_valid_json_object_in_llm_response")


def is_d_intent_auto_switch_enabled() -> bool:
    """Return True only when QUALITATIVE_D_INTENT_AUTO is explicitly enabled and not off."""
    raw = (os.getenv("QUALITATIVE_D_INTENT_AUTO") or "").strip().lower()
    mode = (os.getenv("QUALITATIVE_D_INTENT_MODE") or "").strip().lower()
    off_tokens = {"0", "false", "no", "off", "disabled"}
    if mode in off_tokens or raw in off_tokens:
        return False
    return raw in {"1", "true", "yes", "on"}

def evaluate_d_intent_adjustment(
    *,
    question_text: str,
    answer_text: str,
    d_baseline: float,
    abc_breakdown: dict[str, Any],
    topic_id: str | None = None,
    topic_ids: list[str] | None = None,
    requirements: list[dict[str, Any]] | None = None,
    llm_call: Callable[[str], str] | None = None,
    provider: str | None = None,
    model_id: str | None = None,
    prompt_version: str = "d_intent_v1",
    use_auto_switch: bool | None = None,
) -> dict[str, Any]:
    """Propose and deterministically validate a D_engineering_judgment adjustment."""
    baseline = _round_to_step(d_baseline)
    contract = build_question_intent_contract(
        question_text,
        topic_id=topic_id,
        topic_ids=topic_ids,
        requirements=requirements,
    )
    input_hash = hashlib.sha256(
        json.dumps(
            {
                "contract_id": contract["contract_id"],
                "answer_text": answer_text,
                "d_baseline": baseline,
                "abc_breakdown": abc_breakdown,
            },
            ensure_ascii=False,
            sort_keys=True,
        ).encode("utf-8")
    ).hexdigest()

    base_meta: dict[str, Any] = {
        "version": VERSION,
        "marker": MARKER,
        "status": "FALLBACK",
        "score_effect": "none",
        "provider": provider,
        "model_id": model_id,
        "prompt_version": prompt_version,
        "input_hash": input_hash,
        "request_hash": None,
        "intent_contract_id": contract["contract_id"],
        "intent_items": [i["intent_id"] for i in contract["intents"]],
        "d_baseline": baseline,
        "proposed_d": None,
        "d_effective": baseline,
        "delta": 0.0,
        "adjustment": "유지",
        "evidence_quotes": [],
        "intent_evaluations": [],
        "reason": "",
        "reason_code": None,
        "confidence": None,
    }

    if not contract["intents"]:
        base_meta["reason_code"] = "INTENT_CONTRACT_EMPTY"
        base_meta["reason"] = "문항 의도 계약이 확정되지 않아 기존 D 점수를 유지합니다."
        return base_meta

    if use_auto_switch is False:
        base_meta["status"] = "SKIPPED"
        base_meta["reason_code"] = "AUTO_SWITCH_DISABLED"
        base_meta["reason"] = "자동 연결 스위치가 비활성화되어 D 의도 채점을 실행하지 않았습니다."
        return base_meta

    if not callable(llm_call):
        base_meta["status"] = "SKIPPED"
        base_meta["reason_code"] = "LLM_CALL_NOT_USED"
        base_meta["reason"] = "사용 중인 LLM 호출기가 없어 D 의도 채점을 실행하지 않았습니다."
        return base_meta

    if use_auto_switch is None and os.getenv("QUALITATIVE_D_INTENT_AUTO") is not None and not is_d_intent_auto_switch_enabled():
        base_meta["status"] = "SKIPPED"
        base_meta["reason_code"] = "AUTO_SWITCH_DISABLED"
        base_meta["reason"] = "자동 연결 스위치가 꺼져 있어 D 의도 채점을 실행하지 않았습니다."
        return base_meta

    prompt = _default_d_prompt(contract, answer_text, abc_breakdown, baseline)
    request_hash = hashlib.sha256(prompt.encode("utf-8")).hexdigest()
    base_meta["request_hash"] = request_hash

    try:
        raw_response = llm_call(prompt)
        parsed = _extract_json_object(raw_response)
    except Exception as exc:
        if is_llm_api_key_error(exc):
            base_meta["reason_code"] = "LLM_API_KEY_ERROR"
            base_meta["reason"] = "LLM API 키 인증 오류로 의도 기반 평가를 실행하지 못했습니다."
            return base_meta
        base_meta["reason_code"] = f"LLM_ERROR:{type(exc).__name__}"
        base_meta["reason"] = "LLM 호출 또는 JSON 파싱 실패로 기존 D 점수를 유지합니다."
        return base_meta

    if not isinstance(parsed, dict):
        base_meta["reason_code"] = "INVALID_PROPOSAL_SCHEMA"
        base_meta["reason"] = "LLM 제안 형식이 올바르지 않아 기존 D 점수를 유지합니다."
        return base_meta

    adjustment = str(parsed.get("adjustment") or "").strip()
    if adjustment not in {"상향", "하향", "유지"}:
        base_meta["reason_code"] = "INVALID_ADJUSTMENT_DIRECTION"
        base_meta["reason"] = "허용되지 않은 D 보정 방향이어서 기존 D 점수를 유지합니다."
        return base_meta

    try:
        proposed_d = float(parsed.get("proposed_d"))
        claimed_delta = float(parsed.get("delta", round(proposed_d - baseline, 2)))
    except (TypeError, ValueError):
        base_meta["reason_code"] = "INVALID_NUMERIC_D"
        base_meta["reason"] = "D 점수 또는 delta 수치 검증에 실패해 기존 D 점수를 유지합니다."
        return base_meta

    if not (D_MIN_SCORE <= proposed_d <= D_MAX_SCORE):
        base_meta["reason_code"] = "D_OUT_OF_RANGE"
        base_meta["reason"] = "보정 D 점수가 허용 범위(0.0~6.0)를 벗어나 기존 D 점수를 유지합니다."
        return base_meta

    snapped_d = _round_to_step(proposed_d)
    actual_delta = round(snapped_d - baseline, 2)
    if abs(actual_delta - round(claimed_delta, 2)) > 1e-6:
        base_meta["reason_code"] = "DELTA_MISMATCH"
        base_meta["reason"] = "제안 delta가 기준 점수와 보정 점수의 차이와 일치하지 않아 폴백합니다."
        return base_meta

    if adjustment == "상향" and actual_delta < 0:
        base_meta["reason_code"] = "DIRECTION_DELTA_CONFLICT"
        base_meta["reason"] = "상향 보정 방향과 음수 delta가 충돌해 폴백합니다."
        return base_meta
    if adjustment == "하향" and actual_delta > 0:
        base_meta["reason_code"] = "DIRECTION_DELTA_CONFLICT"
        base_meta["reason"] = "하향 보정 방향과 양수 delta가 충돌해 폴백합니다."
        return base_meta

    valid_intent_ids = {i["intent_id"] for i in contract["intents"]}
    raw_quotes = parsed.get("evidence_quotes") or []
    if not isinstance(raw_quotes, list):
        base_meta["reason_code"] = "INVALID_EVIDENCE_QUOTES"
        base_meta["reason"] = "근거 인용 목록 형식이 올바르지 않아 폴백합니다."
        return base_meta

    verified_quotes: list[dict[str, Any]] = []
    disallowed_wrong = [_normalize_text(s) for s in contract["disallowed_wrong_spans"] if s.strip()]

    for q_row in raw_quotes:
        if not isinstance(q_row, dict):
            continue
        quote = str(q_row.get("quote") or "")
        intent_id = str(q_row.get("intent_id") or "").strip()
        if not quote or quote not in answer_text:
            base_meta["reason_code"] = "QUOTE_NOT_IN_ANSWER"
            base_meta["reason"] = "답안 원문에 없는 인용구가 포함되어 폴백합니다."
            return base_meta
        if intent_id and intent_id not in valid_intent_ids:
            base_meta["reason_code"] = "UNKNOWN_INTENT_ID"
            base_meta["reason"] = "의도 계약에 없는 intent_id가 포함되어 폴백합니다."
            return base_meta
        norm_q = _normalize_text(quote)
        if any(w and (w in norm_q or norm_q in w) for w in disallowed_wrong):
            base_meta["reason_code"] = "WRONG_SPAN_DISALLOWED"
            base_meta["reason"] = "WRONG 판정 근거 구간이 포함되어 폴백합니다."
            return base_meta
        if actual_delta > 0 and is_unsupported_sil_self_diagnosis_claim(quote):
            base_meta["reason_code"] = "UNSUPPORTED_SIL_SELF_DIAGNOSIS_CLAIM"
            base_meta["reason"] = "자가진단만으로 SIL 충족을 주장하는 근거는 D 가점에 사용할 수 없어 폴백합니다."
            return base_meta
        start = answer_text.find(quote)
        verified_quotes.append({
            "intent_id": intent_id or contract["intents"][0]["intent_id"],
            "quote": quote,
            "start": start,
            "end": start + len(quote),
        })

    if adjustment == "상향" and actual_delta > 0 and not verified_quotes:
        base_meta["reason_code"] = "MISSING_UPWARD_EVIDENCE"
        base_meta["reason"] = "D 상향 보정에 필요한 답안 근거 인용이 없어 폴백합니다."
        return base_meta

    reason = str(parsed.get("reason") or "").strip() or "문제 의도 부합도에 따라 D 점수를 보정했습니다."
    confidence = parsed.get("confidence")

    base_meta.update({
        "status": "APPLIED" if actual_delta != 0.0 else "UNCHANGED",
        "score_effect": "adjust_d_only" if actual_delta != 0.0 else "none",
        "proposed_d": snapped_d,
        "d_effective": snapped_d,
        "delta": actual_delta,
        "adjustment": adjustment,
        "evidence_quotes": verified_quotes,
        "intent_evaluations": parsed.get("intent_evaluations") if isinstance(parsed.get("intent_evaluations"), list) else [],
        "reason": reason,
        "reason_code": "OK",
        "confidence": confidence,
    })
    return base_meta


def apply_d_intent_to_grade(
    grade: dict[str, Any],
    *,
    question_text: str,
    answer_text: str,
    llm_call: Callable[[str], str] | None = None,
    provider: str | None = None,
    model_id: str | None = None,
    use_auto_switch: bool | None = None,
) -> dict[str, Any]:
    """Apply validated D adjustment without altering A/B/C/E, caps, or pass/fail flags."""
    if not isinstance(grade, dict):
        return grade

    out = dict(grade)
    breakdown_rows = out.get("breakdown")
    d_baseline = 0.0
    if isinstance(breakdown_rows, list):
        for row in breakdown_rows:
            if isinstance(row, dict) and (
                row.get("layer_id") == "D" or row.get("item") == "D_engineering_judgment"
            ):
                try:
                    d_baseline = float(row.get("score", 0.0))
                except (TypeError, ValueError):
                    d_baseline = 0.0
                break

    abc_summary = {
        row.get("item") or row.get("layer_id"): row.get("score")
        for row in (breakdown_rows or [])
        if isinstance(row, dict) and row.get("layer_id") in {"A", "B", "C", "E"}
    }

    eval_meta = evaluate_d_intent_adjustment(
        question_text=question_text,
        answer_text=answer_text,
        d_baseline=d_baseline,
        abc_breakdown=abc_summary,
        topic_id=out.get("topic_id"),
        topic_ids=out.get("topic_ids") if isinstance(out.get("topic_ids"), list) else None,
        requirements=out.get("requirements") if isinstance(out.get("requirements"), list) else None,
        llm_call=llm_call,
        provider=provider or os.getenv("QUALITATIVE_D_INTENT_PROVIDER"),
        model_id=model_id,
        use_auto_switch=use_auto_switch,
    )

    out["qualitative_d_intent_evaluation"] = eval_meta
    delta = float(eval_meta.get("delta") or 0.0)
    d_effective = float(eval_meta.get("d_effective") if eval_meta.get("d_effective") is not None else d_baseline)

    det_meta = out.get("deterministic_score")
    if isinstance(det_meta, dict) and delta > 0.0:
        cap_raw = det_meta.get("d_depth_cap_value")
        if (
            isinstance(cap_raw, (int, float))
            and not isinstance(cap_raw, bool)
            and d_effective > float(cap_raw)
        ):
            d_effective = max(d_baseline, float(cap_raw))
            delta = round(d_effective - d_baseline, 2)
            eval_meta["d_effective"] = d_effective
            eval_meta["delta"] = delta
            if delta == 0.0:
                eval_meta["status"] = "UNCHANGED"
                eval_meta["score_effect"] = "none"
            out["qualitative_d_intent_evaluation"] = eval_meta

    if delta != 0.0 and isinstance(breakdown_rows, list):
        new_breakdown = []
        for row in breakdown_rows:
            if isinstance(row, dict) and (
                row.get("layer_id") == "D" or row.get("item") == "D_engineering_judgment"
            ):
                updated_row = dict(row)
                updated_row["score"] = d_effective
                new_breakdown.append(updated_row)
            else:
                new_breakdown.append(row)
        out["breakdown"] = new_breakdown

        if isinstance(out.get("deterministic_score"), dict):
            det = dict(out["deterministic_score"])
            if isinstance(det.get("score_breakdown"), dict):
                sb = dict(det["score_breakdown"])
                sb["D_engineering_judgment"] = d_effective
                det["score_breakdown"] = sb
            if isinstance(det.get("total_score"), (int, float)):
                det["total_score"] = round(max(0.0, float(det["total_score"]) + delta), 2)
            out["deterministic_score"] = det

        if isinstance(out.get("total_score"), (int, float)):
            out["total_score"] = round(max(0.0, float(out["total_score"]) + delta), 2)

    return out
