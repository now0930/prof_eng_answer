import json
from grading.qualitative.d_intent_evaluator import apply_d_intent_to_grade


def _sample_grade(d_score: float = 2.0, total_score: float = 14.0) -> dict:
    return {
        "topic_id": "fieldbus_serial_reliability_diagnostics",
        "total_score": total_score,
        "passing_score_allowed": True,
        "breakdown": [
            {"layer_id": "A", "item": "A_structure", "score": 3.0, "max_score": 3.0},
            {"layer_id": "B", "item": "B_requirement_completeness", "score": 4.5, "max_score": 6.0},
            {"layer_id": "C", "item": "C_fact_correctness", "score": 4.5, "max_score": 8.0},
            {"layer_id": "D", "item": "D_engineering_judgment", "score": d_score, "max_score": 6.0},
            {"layer_id": "E", "item": "E_linkage", "score": 1.5, "max_score": 2.0},
        ],
        "requirements": [
            {"requirement_id": "r1", "status": "WRONG", "evidence_text": "CAN 통신에 기반한 RS-485"},
        ],
    }


def test_d_intent_upward_adjustment_updates_only_d_and_total():
    answer = "종단저항 미설치 시 신호 반사가 발생하므로 현장 점검 시 최원단 종단저항과 실드 접지 상태를 우선 확인해야 한다."
    llm_fn = lambda _p: json.dumps({
        "adjustment": "상향",
        "proposed_d": 3.5,
        "delta": 1.5,
        "evidence_quotes": [
            {
                "intent_id": "INT_DIAGNOSIS_JUDGMENT",
                "quote": "종단저항 미설치 시 신호 반사가 발생하므로 현장 점검 시 최원단 종단저항과 실드 접지 상태를 우선 확인해야 한다.",
            }
        ],
        "reason": "원인-현장 진단 판단이 질문 의도에 부합함",
        "confidence": 0.9,
    })
    out = apply_d_intent_to_grade(
        _sample_grade(d_score=2.0, total_score=15.5),
        question_text="산업용 필드버스 신뢰성 요인과 장애 진단 방법을 설명하시오.",
        answer_text=answer,
        llm_call=llm_fn,
    )
    assert out["qualitative_d_intent_evaluation"]["status"] == "APPLIED"
    assert out["qualitative_d_intent_evaluation"]["d_effective"] == 3.5
    assert out["total_score"] == 17.0
    d_row = next(r for r in out["breakdown"] if r["layer_id"] == "D")
    a_row = next(r for r in out["breakdown"] if r["layer_id"] == "A")
    e_row = next(r for r in out["breakdown"] if r["layer_id"] == "E")
    assert d_row["score"] == 3.5
    assert a_row["score"] == 3.0
    assert e_row["score"] == 1.5


def test_d_intent_rejects_wrong_span_and_falls_back():
    answer = "CAN 통신에 기반한 RS-485 구성으로 현장 점검을 수행한다."
    llm_fn = lambda _p: json.dumps({
        "adjustment": "상향",
        "proposed_d": 4.0,
        "delta": 2.0,
        "evidence_quotes": [
            {
                "intent_id": "INT_DIAGNOSIS_JUDGMENT",
                "quote": "CAN 통신에 기반한 RS-485",
            }
        ],
        "reason": "잘못된 인용",
    })
    out = apply_d_intent_to_grade(
        _sample_grade(d_score=2.0, total_score=15.5),
        question_text="산업용 필드버스 신뢰성 요인과 장애 진단 방법을 설명하시오.",
        answer_text=answer,
        llm_call=llm_fn,
    )
    assert out["qualitative_d_intent_evaluation"]["status"] == "FALLBACK"
    assert out["qualitative_d_intent_evaluation"]["reason_code"] == "WRONG_SPAN_DISALLOWED"
    assert out["total_score"] == 15.5


def test_d_intent_extracts_fenced_json_and_skips_when_switch_unused():
    answer = "종단저항 점검 및 실드 접지 확인으로 신호 반사를 줄인다."
    fenced_llm = lambda _p: (
        "의도 검토 결과입니다.\n```json\n"
        + json.dumps({
            "adjustment": "상향",
            "proposed_d": 3.0,
            "delta": 1.0,
            "evidence_quotes": [{"intent_id": "INT_DIAGNOSIS_JUDGMENT", "quote": answer}],
            "reason": "진단 기준이 명확함",
            "confidence": 0.88,
        }, ensure_ascii=False)
        + "\n```\n부가 설명입니다."
    )
    applied = apply_d_intent_to_grade(
        _sample_grade(d_score=2.0, total_score=15.5),
        question_text="현장 장애 진단 방법을 설명하시오.",
        answer_text=answer,
        llm_call=fenced_llm,
        use_auto_switch=True,
    )
    assert applied["qualitative_d_intent_evaluation"]["status"] == "APPLIED"
    assert applied["total_score"] == 16.5

    calls = {"n": 0}

    def _unused_llm(_p: str) -> str:
        calls["n"] += 1
        return "{}"

    skipped = apply_d_intent_to_grade(
        _sample_grade(d_score=2.0, total_score=15.5),
        question_text="현장 장애 진단 방법을 설명하시오.",
        answer_text=answer,
        llm_call=_unused_llm,
        use_auto_switch=False,
    )
    assert calls["n"] == 0
    assert skipped["qualitative_d_intent_evaluation"]["status"] == "SKIPPED"
    assert skipped["total_score"] == 15.5


def test_d_intent_15pt_pass_line_and_off_intent_gain_suppression():
    aligned_answer = "종단저항 점검과 실드 접지 확인으로 현장 노이즈와 반사를 줄여 통신 신뢰성을 확보한다."
    captured_prompts = []

    def pass_llm(prompt: str) -> str:
        captured_prompts.append(prompt)
        return json.dumps({
            "adjustment": "상향",
            "proposed_d": 2.5,
            "delta": 0.5,
            "evidence_quotes": [{"intent_id": "INT_DIAGNOSIS_JUDGMENT", "quote": aligned_answer}],
            "reason": "출제 의도와 일치하는 현장 진단 판단으로 15.0점 기준선 충족",
            "confidence": 0.9,
        }, ensure_ascii=False)

    reached = apply_d_intent_to_grade(
        _sample_grade(d_score=2.0, total_score=14.5),
        question_text="현장 신뢰성 확보 및 장애 진단 방법을 설명하시오.",
        answer_text=aligned_answer,
        llm_call=pass_llm,
        use_auto_switch=True,
    )
    assert reached["qualitative_d_intent_evaluation"]["status"] == "APPLIED"
    assert reached["total_score"] == 15.0
    assert captured_prompts and "15.0/25.0" in captured_prompts[-1]

    off_intent_answer = "일반 네트워크 케이블 포설 개요만 간단히 언급한다."
    off_llm = lambda _p: json.dumps({
        "adjustment": "상향",
        "proposed_d": 3.5,
        "delta": 1.5,
        "evidence_quotes": [],
        "reason": "문항 핵심 의도와 다른 일반론 주장",
        "confidence": 0.7,
    }, ensure_ascii=False)
    suppressed = apply_d_intent_to_grade(
        _sample_grade(d_score=2.0, total_score=14.0),
        question_text="현장 신뢰성 확보 및 장애 진단 방법을 설명하시오.",
        answer_text=off_intent_answer,
        llm_call=off_llm,
        use_auto_switch=True,
    )
    assert suppressed["qualitative_d_intent_evaluation"]["status"] == "FALLBACK"
    assert suppressed["qualitative_d_intent_evaluation"]["delta"] == 0.0
    assert suppressed["total_score"] == 14.0


def test_d_intent_rejects_wrong_span_and_respects_disabled_auto_switch(monkeypatch):
    answer = "잘못된 종단저항 설명으로 현장 진단을 수행한다."
    grade_with_wrong = {
        **_sample_grade(d_score=2.0, total_score=15.0),
        "requirements": [
            {
                "requirement_id": "REQ_1",
                "status": "WRONG",
                "evidence_text": "잘못된 종단저항 설명",
            }
        ],
    }
    wrong_llm = lambda _p: json.dumps({
        "adjustment": "상향",
        "proposed_d": 3.0,
        "delta": 1.0,
        "evidence_quotes": [{"intent_id": "INT_DIAGNOSIS_JUDGMENT", "quote": "잘못된 종단저항 설명"}],
        "reason": "WRONG 구간 인용",
    }, ensure_ascii=False)
    blocked = apply_d_intent_to_grade(
        grade_with_wrong,
        question_text="현장 장애 진단 방법을 설명하시오.",
        answer_text=answer,
        llm_call=wrong_llm,
        use_auto_switch=True,
    )
    assert blocked["qualitative_d_intent_evaluation"]["status"] == "FALLBACK"
    assert blocked["qualitative_d_intent_evaluation"]["delta"] == 0.0
    assert blocked["total_score"] == 15.0

    monkeypatch.setenv("QUALITATIVE_D_INTENT_AUTO", "0")
    calls = {"n": 0}

    def _never_called(_p: str) -> str:
        calls["n"] += 1
        return "{}"

    skipped = apply_d_intent_to_grade(
        _sample_grade(d_score=2.0, total_score=15.0),
        question_text="현장 장애 진단 방법을 설명하시오.",
        answer_text=answer,
        llm_call=_never_called,
    )
    assert calls["n"] == 0
    assert skipped["qualitative_d_intent_evaluation"]["status"] == "SKIPPED"
    assert skipped["total_score"] == 15.0
