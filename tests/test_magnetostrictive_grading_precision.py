"""Synthetic regression tests for Magnetostrictive grading precision and D guardrails."""

from __future__ import annotations

import json

import pytest

import bot
from grading.qualitative.d_intent_evaluator import evaluate_d_intent_adjustment
from grading.qualitative.de_shadow import evaluate_qualitative_de
from grading.scoring.deterministic_primary_grader import (
    DeterministicPrimaryError,
    _resolve_d_intent_llm_fn,
    grade_deterministically,
)
from grading.scoring.deterministic_score_evidence import evaluate_score_evidence
from grading.scoring.judgment_guardrails import is_unsupported_sil_self_diagnosis_claim

QUESTION = "Magneto Strictive 레벨 측정기 측정 원리, 특징 설명. GWR 방식 비교 장점/한계점"
TOPIC_ID = "magnetostrictive_level_transmitter_principle_ullage"


def _status_map(grade: dict) -> dict[str, str]:
    return {row["requirement_id"]: row["status"] for row in grade["requirements"]}


def test_incomplete_colloquial_answer_avoids_false_missing_overclassification() -> None:
    answer = (
        "1. 개요\n"
        "레벨 측정 방식에는 GWR, 초음파, Magnetostrictive 등이 있다.\n"
        "2. 원리 및 비교\n"
        "자기장에 전류를 통과시켜 힘을 발생시키고 float를 guide에 끼워 interface 높이에 따라 이동시킨다.\n"
        "하부로 가는 힘은 damper가 처리하고 상부에서 시간차와 속도로 거리와 ullage를 측정한다.\n"
        "GWR은 프로브에 레이더를 발사해 시간차로 측정하며 상대유전율 εr을 알아야 한다.\n"
        "힘의 전달 속도가 늦어 저가 전자회로도 대응 가능하고 interface 처리가 쉽다.\n"
        "한계점으로 float가 guide에 유격을 두고 움직여야 해 고정과 상태·위치 점검, 유지보수가 필요하다.\n"
    )
    grade = grade_deterministically(question_text=QUESTION, answer_text=answer)
    assert grade["topic_id"] == TOPIC_ID
    statuses = _status_map(grade)
    assert statuses == {
        "ms_principle_torsional_wave_tof": "PARTIAL",
        "ms_wave_velocity_and_medium_stability": "PARTIAL",
        "ms_dual_float_interface_and_gwr_comparison": "PARTIAL",
        "ms_mechanical_interference_binding_limit": "PARTIAL",
    }
    assert all(row["source_span"] is not None for row in grade["requirements"])


def test_timer_resolution_misconception_is_wrong_and_precision_word_does_not_match_density() -> None:
    answer = (
        "1. 측정 원리\n"
        "Magnetic Float와 Waveguide를 설치하고 Interrogation Pulse를 인가하면 자계 상호작용으로 "
        "Torsional Stress Wave가 발생하며 Sensing Head에서 Time of Flight를 측정해 액위를 계산한다.\n"
        "2. 특징\n"
        "높은 정밀도와 반복성을 가지며 파동 속도가 전자파보다 느리므로 전자회로의 시간측정 분해능이 향상되어 정확도가 높아진다.\n"
        "3. Interface 및 GWR 비교\n"
        "Light Float는 Total Level, Heavy Float는 Interface Level을 검출한다. "
        "GWR은 전자파 Echo 반사와 εr 영향을 받는다.\n"
        "4. 한계\n"
        "Float와 Waveguide 사이의 기계적 간섭이 한계이며 Sludge, Fouling, Suspended Solids가 쌓이면 "
        "Float Binding으로 액위 추종 불량이 발생한다.\n"
    )
    grade = grade_deterministically(question_text=QUESTION, answer_text=answer)
    statuses = _status_map(grade)
    assert statuses["ms_principle_torsional_wave_tof"] == "SATISFIED"
    assert statuses["ms_wave_velocity_and_medium_stability"] == "WRONG"
    assert statuses["ms_mechanical_interference_binding_limit"] == "SATISFIED"
    # "높은 정밀도" must not be misread as Float density selection condition.
    assert statuses["ms_dual_float_interface_and_gwr_comparison"] == "PARTIAL"


def test_complete_answer_with_gwr_reflection_float_density_and_binding_satisfies_all() -> None:
    answer = (
        "1. 측정 원리\n"
        "Waveguide에 Interrogation Pulse(전류 펄스)를 인가하면 Magnetic Float 영구자석 자기장과의 "
        "비접촉 상호작용으로 Torsional Stress Pulse(비틀림 탄성파)가 발생한다. "
        "하부 파동은 Dampener가 흡수하고 상부 Sensing Head가 Time of Flight(Δt)를 검출해 Ullage와 액위를 산출한다.\n"
        "2. 전파 속도 및 매질 안정성\n"
        "금속 Waveguide 내 비틀림파 전파 속도(~2,850 m/s)는 전자파보다 크게 느려 동일 Δt에서 "
        "거리 환산 오차(Δd = v × Δt)가 작고 실효 공간 분해능에 유리하며, 동일 금속 매질을 전파해 "
        "유체 조성 변화 영향이 작고 교정 안정성이 높다.\n"
        "3. GWR 비교 및 Float 밀도 선정\n"
        "GWR은 전자파 반사를 이용하므로 상·하층 유체의 상대유전율(εr)과 유전율 차에 따른 계면 반사 조건 및 감쇠 해석이 필요하다. "
        "반면 자기변형식은 상층·하층 액체 밀도 사이에 맞춘 Float 밀도 선정(Light Float/Heavy Float)으로 계면을 직접 검출하되, "
        "가동부로 인한 기계적 Binding 한계가 존재한다.\n"
        "4. 한계 및 운전·유지보수 대책\n"
        "Sludge, Fouling, Suspended Solids 축적 시 Float–Waveguide 간극에서 기계적 간섭과 Float Binding/Sticking이 발생하므로 "
        "청정 유체 적용 조건을 검토하고 정기적인 오염 점검·세정 절차를 수립한다.\n"
    )
    grade = grade_deterministically(question_text=QUESTION, answer_text=answer)
    statuses = _status_map(grade)
    assert statuses == {
        "ms_principle_torsional_wave_tof": "SATISFIED",
        "ms_wave_velocity_and_medium_stability": "SATISFIED",
        "ms_dual_float_interface_and_gwr_comparison": "SATISFIED",
        "ms_mechanical_interference_binding_limit": "SATISFIED",
    }


def test_quoted_or_corrected_misconceptions_are_not_marked_wrong() -> None:
    answer = (
        "1. 오개념 교정\n"
        "'파동 속도가 느려 타이머의 시간 분해능이 향상된다'는 주장은 오개념이며, "
        "실제로는 동일 Δt에서 거리 환산 오차(Δd = v × Δt)가 줄어 실효 공간 분해능이 유리해진다.\n"
        "동일 금속 Waveguide 매질을 전파해 유체 조성 영향이 작고 교정 안정성이 높다.\n"
    )
    grade = grade_deterministically(question_text=QUESTION, answer_text=answer)
    assert _status_map(grade)["ms_wave_velocity_and_medium_stability"] == "SATISFIED"


def test_explicit_torque_tube_and_no_binding_claims_are_wrong_and_offtopic_is_missing() -> None:
    wrong_answer = (
        "Float가 Waveguide에 기계적으로 연결되어 토크를 직접 전달하는 토크튜브 방식이다.\n"
        "슬러지나 고형물 축적으로 인한 Float 고착은 발생하지 않는다.\n"
    )
    wrong_grade = grade_deterministically(question_text=QUESTION, answer_text=wrong_answer)
    wrong_statuses = _status_map(wrong_grade)
    assert wrong_statuses["ms_principle_torsional_wave_tof"] == "WRONG"
    assert wrong_statuses["ms_mechanical_interference_binding_limit"] == "WRONG"

    offtopic_grade = grade_deterministically(
        question_text=QUESTION,
        answer_text="본 문서는 일반 안전 관리 절차의 개요만 간단히 나열한다.",
    )
    assert all(status == "MISSING" for status in _status_map(offtopic_grade).values())


def test_self_diagnosis_alone_claiming_sil_is_blocked_across_d_evaluators() -> None:
    unsafe_clause = "자가 진단(self diagnosis) 되는 기기 선정, 주기적 점검 필요. 나아가 SIL 등급까지 충족할 수 있음."
    safe_negated = "자가진단만으로는 SIL 등급을 충족할 수 없으며 PFDavg, HFT, Proof Test 검증이 필요하다."
    safe_grounded = "자가진단과 IEC 61508 기반 PFDavg·HFT·Proof Test 검증을 병행하여 SIL 2를 충족한다."

    assert is_unsupported_sil_self_diagnosis_claim(unsafe_clause) is True
    assert is_unsupported_sil_self_diagnosis_claim(safe_negated) is False
    assert is_unsupported_sil_self_diagnosis_claim(safe_grounded) is False

    # 1. Deterministic D evidence must not credit the unsafe SIL claim clause.
    det = evaluate_score_evidence(unsafe_clause)
    assert det["engineering_judgment"]["score"] == 0.0

    # 2. Qualitative de_shadow must reject positive D credit quoting the unsafe SIL claim.
    answer = f"유지보수 검토: {unsafe_clause}"
    start = answer.index(unsafe_clause)
    end = start + len(unsafe_clause)
    abc_result = {
        "score_breakdown": {
            "A_structure": 2.0,
            "B_requirement_completeness": 3.0,
            "C_fact_correctness": 4.0,
        },
        "requirements": [
            {
                "requirement_id": "ms_mechanical_interference_binding_limit",
                "owner_topic_id": TOPIC_ID,
                "status": "PARTIAL",
                "source_span": {"start": 0, "end": len(answer)},
                "source_spans": [{"start": 0, "end": len(answer)}],
            }
        ],
    }
    topic_context = {
        "topic_ids": [TOPIC_ID],
        "verified_facts": [
            {
                "topic_id": TOPIC_ID,
                "verification_status": "verified",
                "text": "Float Binding 및 오염 점검 필요",
            }
        ],
    }
    bad_proposal = json.dumps(
        {
            "criteria": [
                {
                    "criterion_id": "D1",
                    "score": 1.0,
                    "reason": "자가진단으로 SIL 충족을 언급함",
                    "topic_id": TOPIC_ID,
                    "quote": unsafe_clause,
                    "start": start,
                    "end": end,
                },
                {"criterion_id": "D2", "score": 0.0, "reason": "없음", "topic_id": TOPIC_ID, "quote": None, "start": None, "end": None},
                {"criterion_id": "D3", "score": 0.0, "reason": "없음", "topic_id": TOPIC_ID, "quote": None, "start": None, "end": None},
                {"criterion_id": "E1", "score": 0.0, "reason": "없음", "topic_id": TOPIC_ID, "quote": None, "start": None, "end": None},
                {"criterion_id": "E2", "score": 0.0, "reason": "없음", "topic_id": TOPIC_ID, "quote": None, "start": None, "end": None},
            ],
            "interview_questions": [],
            "abc_observations": [],
        },
        ensure_ascii=False,
    )
    shadow = evaluate_qualitative_de(
        QUESTION,
        answer,
        abc_result,
        topic_context,
        llm_call=lambda _prompt: bad_proposal,
    )
    assert shadow["status"] == "UNEVALUATED"
    assert shadow["reason_code"] == "unsafe_sil_self_diagnosis_claim"

    # 3. Qualitative d_intent_evaluator must also fall back on upward D credit from unsafe SIL quote.
    d_intent = evaluate_d_intent_adjustment(
        question_text=QUESTION,
        answer_text=answer,
        d_baseline=1.0,
        abc_breakdown=abc_result["score_breakdown"],
        topic_id=TOPIC_ID,
        topic_ids=[TOPIC_ID],
        requirements=abc_result["requirements"],
        llm_call=lambda _prompt: json.dumps(
            {
                "proposed_d": 2.5,
                "adjustment": "상향",
                "reason": "자가진단 기반 SIL 언급",
                "evidence_quotes": [{"intent_id": "INT_COMPARATIVE_SELECTION", "quote": unsafe_clause}],
                "intent_evaluations": [],
                "confidence": 0.8,
            },
            ensure_ascii=False,
        ),
        use_auto_switch=True,
    )
    assert d_intent["status"] == "FALLBACK"
    assert d_intent["reason_code"] == "UNSUPPORTED_SIL_SELF_DIAGNOSIS_CLAIM"
    assert d_intent["d_effective"] == 1.0


def test_d_intent_llm_runs_independently_of_qualitative_de_mode(monkeypatch) -> None:
    monkeypatch.setenv("QUALITATIVE_DE_MODE", "off")
    monkeypatch.delenv("QUALITATIVE_D_INTENT_MODE", raising=False)
    monkeypatch.delenv("QUALITATIVE_D_INTENT_AUTO", raising=False)
    monkeypatch.delenv("QUALITATIVE_D_INTENT_PROVIDER", raising=False)
    monkeypatch.delenv("VALIDATION_LIVE_API", raising=False)
    monkeypatch.setenv("GEMINI_API_KEY", "test-dummy-key")

    fn, provider, model_id, active = _resolve_d_intent_llm_fn(None, de_mode="off")
    assert active is True
    assert callable(fn)
    assert provider == "argon"
    assert model_id

    # Explicit opt-out remains honored.
    monkeypatch.setenv("QUALITATIVE_D_INTENT_MODE", "off")
    fn_off, _, _, active_off = _resolve_d_intent_llm_fn(None, de_mode="off")
    assert active_off is False
    assert fn_off is None

    # End-to-end grade_deterministically runs D-intent evaluation even with QUALITATIVE_DE_MODE=off.
    monkeypatch.delenv("QUALITATIVE_D_INTENT_MODE", raising=False)
    quote = "청정 유체 적용 조건을 검토하고 정기적인 오염 점검과 세정 대책을 수립한다."
    answer = (
        "1. 원리 및 비교\n"
        "Waveguide에 Interrogation Pulse를 인가해 Float 자계와 상호작용시켜 Torsional Stress Pulse와 Time of Flight로 측정한다.\n"
        "GWR은 상대유전율(εr)과 계면 반사 조건에 의존하고, 자기변형식은 Float 밀도 선정과 기계적 Binding 한계를 비교해야 한다.\n"
        f"2. 운전 및 유지보수\n{quote}\n"
    )
    grade = grade_deterministically(
        question_text=QUESTION,
        answer_text=answer,
        qualitative_de_mode="off",
        d_intent_llm_fn=lambda _prompt: json.dumps(
            {
                "proposed_d": 3.5,
                "adjustment": "상향",
                "reason": "적용 조건과 유지보수 대책이 질문 의도에 부합함",
                "evidence_quotes": [{"intent_id": "INT_COMPARATIVE_SELECTION", "quote": quote}],
                "intent_evaluations": [],
                "confidence": 0.9,
            },
            ensure_ascii=False,
        ),
    )
    assert grade["qualitative_de_evaluation"]["status"] == "OFF"
    assert grade["qualitative_d_intent_evaluation"]["status"] == "APPLIED"
    assert grade["qualitative_d_intent_evaluation"]["d_effective"] == 3.5
    d_row = next(row for row in grade["breakdown"] if row["layer_id"] == "D")
    assert d_row["score"] == 3.5


def test_missing_or_invalid_llm_api_key_stops_grading_and_notifies_user(
    monkeypatch,
    tmp_path,
) -> None:
    monkeypatch.setenv("QUALITATIVE_DE_MODE", "off")
    monkeypatch.delenv("QUALITATIVE_D_INTENT_MODE", raising=False)
    monkeypatch.delenv("QUALITATIVE_D_INTENT_AUTO", raising=False)
    monkeypatch.delenv("QUALITATIVE_D_INTENT_PROVIDER", raising=False)
    monkeypatch.delenv("VALIDATION_LIVE_API", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("CLOVA_API_KEY", raising=False)

    answer = (
        "1. 원리\n"
        "Waveguide에 Interrogation Pulse를 인가해 Float 자계와 상호작용시켜 Torsional Stress Pulse와 Time of Flight로 측정한다.\n"
    )

    # 1. Missing API key stops grading immediately when require_d_intent_llm=True.
    with pytest.raises(DeterministicPrimaryError) as missing_exc:
        grade_deterministically(
            question_text=QUESTION,
            answer_text=answer,
            qualitative_de_mode="off",
            require_d_intent_llm=True,
        )
    assert missing_exc.value.failure_stage == "llm_api_key_error"
    assert (missing_exc.value.failure_context or {}).get("reason") == "missing_api_key"

    # 2. Invalid API key / 401 auth failure also stops grading immediately.
    def _auth_fail(_prompt: str) -> str:
        raise RuntimeError("HTTP Error 401: API_KEY_INVALID")

    with pytest.raises(DeterministicPrimaryError) as auth_exc:
        grade_deterministically(
            question_text=QUESTION,
            answer_text=answer,
            qualitative_de_mode="off",
            d_intent_llm_fn=_auth_fail,
            require_d_intent_llm=True,
        )
    assert auth_exc.value.failure_stage == "llm_api_key_error"
    assert (auth_exc.value.failure_context or {}).get("reason") == "llm_key_auth_failed"

    # 3. Bot notification sends clear Korean message to the user on llm_key_error.
    session_dir = tmp_path / "sid_key_err"
    session_dir.mkdir()
    failure_path = session_dir / "grading_failure.json"
    failure_path.write_text(json.dumps({"failure_stage": "llm_api_key_error"}), encoding="utf-8")
    sent: list[tuple[str, str]] = []
    monkeypatch.setattr(bot, "SESSIONS_DIR", tmp_path)
    monkeypatch.setattr(bot, "send_message", lambda cid, msg: sent.append((str(cid), str(msg))))

    handled = bot._notify_llm_key_error(
        "12345",
        "sid_key_err",
        {"llm_key_error": True, "error_reason": "missing_api_key"},
    )
    assert handled is True
    assert len(sent) == 1
    assert "API 키" in sent[0][1]
    assert "채점을 중단했습니다" in sent[0][1]
    saved = json.loads(failure_path.read_text(encoding="utf-8"))
    assert saved["telegram_notification"]["status"] == "sent"
