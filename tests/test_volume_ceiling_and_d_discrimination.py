"""Tests for tiered volume ceilings, D depth-evidence cap, and summary consistency."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

import bot
from grading.qualitative.d_intent_evaluator import apply_d_intent_to_grade
from grading.scoring.deterministic_primary_grader import grade_deterministically
from grading.scoring.deterministic_score_evidence import evaluate_score_evidence

ROOT = Path(__file__).resolve().parents[1]
MAIN_QUESTION = (
    "산업용 유도 전동기 인버터 구동 시 발생하는 고조파, "
    "전자파 간섭 발생 원인 및 설비에 미치는 영향, 저감 대책 설명"
)

IMHE_COMPRESSED_BASE = (
    "1. 발생 원인\n"
    "입력 6-펄스 다이오드 정류기의 비선형 전류(6k±1: 5차, 7차, 11차)와 "
    "출력 구형파/PWM 스위칭 전압(푸리에급수 고차 고조파)에서 고조파가 발생한다.\n"
    "IGBT 고속 스위칭의 높은 dv/dt·di/dt, 기생 LC 공진 링잉, "
    "공통모드 전압(vcm≠0)이 전도성·방사성 EMI를 유발한다.\n"
    "2. 결합경로 및 설비 영향\n"
    "간섭원–결합경로–피해설비 구조에서 전도·유도성(자계)·용량성(전계)·방사성 결합 및 "
    "평행 배선 누화(crosstalk)로 전달된다.\n"
    "전동기와 전력계통에는 추가 동손·철손 발열, 토크 리플·진동·소음, 진상 콘덴서 공진, "
    "장거리 케이블 반사파 절연 스트레스, 축전압·베어링 방전전류(EDM) 손상이 나타난다.\n"
    "통신·계장에서는 센서 신호 왜곡, CRC 오류와 재전송 증가로 네트워크 점유율이 상승하고 "
    "제어 오동작·불요 트립 급정거가 발생한다.\n"
    "3. 저감 대책\n"
    "SPWM·SVPWM·SHE 변조로 저차 고조파를 줄이고 반송파 주변 고조파에는 입력 AC/DC 리액터, "
    "12펄스/AFE 정류, 능동 고조파 필터(AHF)·EMC 라인 필터·dv/dt 정현파 필터를 공간·비용 조건에 맞춰 적용한다.\n"
    "EMC 적합 기기(EMI/EMS) 선정, 고주파 VFD 노이즈에는 360° 양단 본딩"
    "(저주파 ground loop 방지 한쪽 접지와 구분), 트레이 분리·금속 세퍼레이터·90° 직각 교차 및 "
    "보호접지(PE) 유지를 준수한다.\n"
    "4. 규격 기준\n"
    "고조파는 IEEE 519(PCC 기준 THD/TDD), EMC는 IEC 61800-3(범주 C1~C4), "
    "전동기 절연은 IEC 60034-17/25 기준으로 검증한다."
)


def _mock_argon_de(target_scores: dict[str, float]):
    """Build a valid quote-bound Argon D/E JSON response using distinct supported spans."""

    def _call(prompt: str) -> str:
        data = json.loads(prompt)
        answer = data["answer"]
        supported = [
            row for row in data["requirements"] if row["status"] in {"SATISFIED", "PARTIAL"}
        ]
        used_spans: list[tuple[int, int]] = []

        def _pick_span(idx: int) -> tuple[int, int, str, str]:
            for row in supported[idx:] + supported[:idx]:
                span = row.get("source_span") or {}
                start, end = span.get("start"), span.get("end")
                if (
                    isinstance(start, int)
                    and isinstance(end, int)
                    and 0 <= start < end <= len(answer)
                    and end - start >= 8
                    and (start, end) not in used_spans
                ):
                    used_spans.append((start, end))
                    return start, end, answer[start:end], row["owner_topic_id"]
            # Fall back to disjoint sub-slices within supported spans.
            for row in supported:
                span = row.get("source_span") or {}
                s0, e0 = span.get("start"), span.get("end")
                if isinstance(s0, int) and isinstance(e0, int) and e0 - s0 >= 40:
                    for offset in range(0, e0 - s0 - 15, 16):
                        st, en = s0 + offset, s0 + offset + 12
                        if (st, en) not in used_spans:
                            used_spans.append((st, en))
                            return st, en, answer[st:en], row["owner_topic_id"]
            raise AssertionError("not enough distinct supported spans in synthetic answer")

        topic = data["approved_topic_ids"][0]
        criteria = []
        questions = []
        for idx, cid in enumerate(("D1", "D2", "D3", "E1", "E2")):
            sc = float(target_scores.get(cid, 0.0))
            if sc > 0:
                st, en, quote, span_topic = _pick_span(idx)
                criteria.append(
                    {
                        "criterion_id": cid,
                        "score": sc,
                        "reason": f"{cid} 근거 인용",
                        "topic_id": span_topic,
                        "quote": quote,
                        "start": st,
                        "end": en,
                    }
                )
                if cid == "E1":
                    questions.append(
                        {
                            "question_id": "q1",
                            "question": "현장 검증 시 측정 지점과 판정 기준을 어떻게 정하십니까?",
                            "topic_id": span_topic,
                            "reason": "후속 검증 역량 확인",
                            "expected_elements": ["측정 지점", "허용 한계"],
                            "quote": quote,
                            "start": st,
                            "end": en,
                        }
                    )
            else:
                criteria.append(
                    {
                        "criterion_id": cid,
                        "score": 0.0,
                        "reason": "근거 부족",
                        "topic_id": topic,
                        "quote": None,
                        "start": None,
                        "end": None,
                    }
                )
        return json.dumps(
            {
                "criteria": criteria,
                "interview_questions": questions,
                "abc_observations": [],
            },
            ensure_ascii=False,
        )

    return _call


def test_short_answer_keeps_18_5_volume_ceiling():
    ev = evaluate_score_evidence("1. 원리\n- 현장 조건을 확인한다.\n2. 결론")
    elig = ev["high_score_eligibility"]
    assert elig["eligible"] is False
    assert elig["tier"] == "short_under_1p"
    assert elig["ceiling_when_ineligible"] == 18.5


def test_tiered_volume_ceiling_scales_with_depth_evidence():
    # Pad prose to 1000-1400 ASCII units without triggering depth cues.
    prose_base = ("인버터 구동 설비에서 고조파와 전자파 노이즈의 기본 원리와 시공 유의사항을 정리한다. " * 14).strip()
    ev_0 = evaluate_score_evidence(prose_base)
    assert 900 <= ev_0["volume"]["ascii_equivalent_count"] < 1700
    assert ev_0["depth_evidence"]["evidence_count"] == 0
    assert ev_0["high_score_eligibility"]["ceiling_when_ineligible"] == 18.5

    one_cue = prose_base + "\nPCC 기준 THD 5% 이하로 관리한다."
    ev_1 = evaluate_score_evidence(one_cue)
    assert ev_1["depth_evidence"]["has_quantitative_criteria"] is True
    assert ev_1["depth_evidence"]["evidence_count"] == 1
    assert ev_1["high_score_eligibility"]["ceiling_when_ineligible"] == 20.5

    two_cues = (
        one_cue
        + "\n| 대책 | 비용 | 효과 |\n| --- | --- | --- |\n| 리액터 | 낮음 | 저감 |\n"
    )
    ev_2 = evaluate_score_evidence(two_cues)
    assert ev_2["depth_evidence"]["has_table"] is True
    assert ev_2["depth_evidence"]["has_quantitative_criteria"] is True
    assert ev_2["depth_evidence"]["evidence_count"] == 2
    assert ev_2["high_score_eligibility"]["ceiling_when_ineligible"] == 21.5

    full = prose_base * 2
    ev_full = evaluate_score_evidence(full)
    assert ev_full["volume"]["ascii_equivalent_count"] >= 1700
    assert ev_full["high_score_eligibility"]["eligible"] is True
    assert ev_full["high_score_eligibility"]["tier"] == "full_depth"


def test_diagram_detection_ignores_inline_prose_arrows():
    ev_prose = evaluate_score_evidence(
        "선정은 Zone→EPL→Ex 표시→가스·온도·주위환경 순으로 판단한다."
    )
    assert ev_prose["depth_evidence"]["has_diagram"] is False

    ev_block = evaluate_score_evidence(
        "계통 구성: [정류부] → [DC링크] → [인버터] → [전동기]"
    )
    assert ev_block["depth_evidence"]["has_diagram"] is True


def test_golden_pass_answers_have_zero_depth_evidence_and_stay_under_high_band():
    golden_rows = [
        json.loads(line)
        for line in (ROOT / "calibration/expert_accuracy_golden.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    target_ids = {
        "qtype_qg-cs-pass-01",
        "qtype_qg-ie-pass-01",
        "qtype_qg-pi-pass-01",
        "risk_fsrm_demand_mode_normal_01",
    }
    by_id = {row["case_id"]: row for row in golden_rows if row["case_id"] in target_ids}
    assert set(by_id) == target_ids
    for case_id, row in by_id.items():
        source = row["source"]
        payload = json.loads((ROOT / source["path"]).read_text(encoding="utf-8"))
        if source.get("source_case_id"):
            payload = next(c for c in payload["cases"] if c["case_id"] == source["source_case_id"])
        question = payload["question"]
        answer = payload.get("answer") or payload["original_answer"]
        grade = grade_deterministically(
            question_text=question,
            answer_text=answer,
            qualitative_de_mode="off",
        )
        ev = grade["deterministic_score"]["score_evidence"]
        assert ev["depth_evidence"]["evidence_count"] == 0, (case_id, ev["depth_evidence"])
        assert grade["total_score"] <= 18.5, (case_id, grade["total_score"])
        assert grade["high_score_met"] is False, case_id


def test_imhe_compressed_baseline_relaxes_ceiling_and_calibrates_d():
    # Plain compressed prose: SATISFIED 8, WRONG 0, MISSING 0, Argon proposes D=4.0, E=2.0.
    grade = grade_deterministically(
        question_text=MAIN_QUESTION,
        answer_text=IMHE_COMPRESSED_BASE,
        qualitative_de_mode="argon",
        qualitative_de_llm_fn=_mock_argon_de({"D1": 1.5, "D2": 1.5, "D3": 1.0, "E1": 1.0, "E2": 1.0}),
    )
    assert grade["requirement_summary"]["SATISFIED"] == 8
    assert grade["requirement_summary"]["WRONG"] == 0
    assert grade["requirement_summary"]["MISSING"] == 0
    det = grade["deterministic_score"]
    # ASCII count is ~1,082 (900..1499) with 0 depth cues -> D calibrated to 3.5/6.0; E=2.0; A+B+C=17.0 -> raw 22.5, ceiling 21.0.
    assert det["d_depth_cap_applied"] is True
    assert det["score_breakdown"]["D_engineering_judgment"] == 3.5
    assert det["d_score_before_depth_cap"] == 4.0
    assert det["raw_score"] == 22.5
    assert det["volume_ceiling_relaxation_applied"] is True
    assert det["applied_ceiling"] == 21.0
    assert grade["total_score"] == 21.0
    assert "A/B/C evidence로 18.5" not in grade["summary"]
    assert "A/B/C evidence로 21" not in grade["summary"]
    assert "원점수는 22.5/25.0점" in grade["summary"]
    assert "21/25.0점" in grade["summary"]
    assert "1700자" in grade["summary"]
    assert "ASCII 환산" in grade["summary"]

    rendered = bot.format_result(grade)
    assert "원점수(항목 합계): 22.5점 | 적용 상한: 21점 | 최종 점수: 21점" in rendered
    assert "분량 고득점 증거 미충족: ASCII 환산" in rendered
    assert "미포함: 표/비교표·도식/블록도·정량 근거" in rendered

    # Adding comparison table + quantitative THD/cost figures lifts D cap and raises ceiling to 22.0.
    enriched = (
        IMHE_COMPRESSED_BASE
        + "\n5. 대책 비교표\n"
        + "| 방식 | 투자비 | THD 기준 |\n"
        + "| --- | --- | --- |\n"
        + "| 리액터 | 낮음 | THD 12% 이하 |\n"
        + "| AHF | 높음 | THD 5% 이하 |\n"
    )
    grade_rich = grade_deterministically(
        question_text=MAIN_QUESTION,
        answer_text=enriched,
        qualitative_de_mode="argon",
        qualitative_de_llm_fn=_mock_argon_de({"D1": 1.5, "D2": 1.5, "D3": 1.0, "E1": 1.0, "E2": 1.0}),
    )
    det_rich = grade_rich["deterministic_score"]
    assert det_rich["score_evidence"]["depth_evidence"]["evidence_count"] == 2
    assert det_rich["d_depth_cap_applied"] is False
    assert det_rich["score_breakdown"]["D_engineering_judgment"] == 4.0
    assert det_rich["applied_ceiling"] == 22.0
    assert grade_rich["total_score"] == 22.0


def test_imhe_1500_defect_free_and_1700_full_depth_lift_caps():
    # 1500..1699 ASCII defect-free comprehensive answer lifts the volume ceiling completely.
    pad_1550 = (
        IMHE_COMPRESSED_BASE
        + "\n"
        + ("현장 운전 조건과 설비 보전 절차를 함께 검토하여 안정적인 구동 품질을 유지한다. " * 8)
    )
    grade_mid = grade_deterministically(
        question_text=MAIN_QUESTION,
        answer_text=pad_1550,
        qualitative_de_mode="argon",
        qualitative_de_llm_fn=_mock_argon_de({"D1": 1.5, "D2": 1.5, "D3": 1.0, "E1": 1.0, "E2": 1.0}),
    )
    det_mid = grade_mid["deterministic_score"]
    mid_ascii = det_mid["score_evidence"]["volume"]["ascii_equivalent_count"]
    assert 1500 <= mid_ascii < 1700
    assert det_mid["volume_ceiling_relaxation_applied"] is True
    assert det_mid["score_evidence"]["high_score_eligibility"]["eligible"] is True
    assert det_mid["applied_ceiling"] == 24.0
    assert grade_mid["total_score"] == 22.5

    # >= 1700 ASCII lifts BOTH volume ceiling and d_depth_cap (Option 2-A).
    pad_1750 = (
        IMHE_COMPRESSED_BASE
        + "\n"
        + ("현장 운전 조건과 설비 보전 절차를 함께 검토하여 안정적인 구동 품질을 유지한다. " * 11)
    )
    grade_full = grade_deterministically(
        question_text=MAIN_QUESTION,
        answer_text=pad_1750,
        qualitative_de_mode="argon",
        qualitative_de_llm_fn=_mock_argon_de({"D1": 1.5, "D2": 1.5, "D3": 1.0, "E1": 1.0, "E2": 1.0}),
    )
    det_full = grade_full["deterministic_score"]
    full_ascii = det_full["score_evidence"]["volume"]["ascii_equivalent_count"]
    assert full_ascii >= 1700
    assert det_full["score_evidence"]["high_score_eligibility"]["eligible"] is True
    assert det_full["d_depth_cap_applied"] is False
    assert det_full["score_breakdown"]["D_engineering_judgment"] == 4.0
    assert det_full["applied_ceiling"] == 24.0
    assert grade_full["total_score"] == 23.0


def test_imhe_wrong_3_regression_unchanged():
    mixed_answer = (
        "1. 발생 원인\n"
        "IGBT 고속 스위칭과 Commutation 과정에서 I = C \\frac{dv}{dt}로 과도 전류가 흐른다.\n"
        "AC 전원을 만드는 과정에서 5, 6, 11, 13의 고조파가 문제이다.\n"
        "2. 설비 영향\n"
        "유도전동기에는 동손과 철손이 발생한다.\n"
        "정상 고조파는 6n+1의 차수를 갖으며 목표 속도보다 빠르게 설비를 구동시킨다.\n"
        "역상 고조파는 6n-1의 차수로 역방향 토크와 발열을 유발한다.\n"
        "평행 배선 crosstalk, FEXT, NEXT와 반사파로 통신 채널 노이즈가 증가한다.\n"
        "유선 채널에서 CRC와 재시도 증가로 채널 사용률이 상승해 CAN 통신의 결정론적 통신 시간 미확보가 발생한다.\n"
        "3. 저감 대책\n"
        "구형파 대신 삼각파와 정현파로 PWM을 적용하고 선택적 고조파 소거(SHE)를 검토한다.\n"
        "인버터 입력단에 외부 고조파 유입 방지 위해 리액터와 LPF를 적용한다.\n"
        "EMI는 거리에 따라 줄어드므로 일정 거리 이격 시공한다.\n"
        "4. 상황에 맞는 대안 비교\n"
        "투자 비용, 적용 환경, 보전성, 공간 등 여러 관점에서 비교한다."
    )
    grade = grade_deterministically(
        question_text=MAIN_QUESTION,
        answer_text=mixed_answer,
        qualitative_de_mode="off",
    )
    assert grade["requirement_summary"]["WRONG"] == 3
    assert grade["deterministic_score"]["applied_ceiling"] == pytest.approx(14.5)
    assert 11.0 <= grade["total_score"] <= 12.5


def test_d_intent_respects_d_depth_cap_value():
    answer = "현장 점검 시 종단저항과 실드 접지 상태를 우선 확인하여 신호 반사를 진단한다."
    grade = {
        "topic_id": "fieldbus_serial_reliability_diagnostics",
        "total_score": 16.5,
        "passing_score_allowed": True,
        "deterministic_score": {
            "d_depth_cap_applied": True,
            "d_depth_cap_value": 3.5,
            "total_score": 16.5,
            "score_breakdown": {
                "A_structure": 3.0,
                "B_requirement_completeness": 5.0,
                "C_fact_correctness": 6.0,
                "D_engineering_judgment": 2.0,
                "E_linkage": 0.5,
            },
        },
        "breakdown": [
            {"layer_id": "A", "item": "A_structure", "score": 3.0, "max_score": 3.0},
            {"layer_id": "B", "item": "B_requirement_completeness", "score": 5.0, "max_score": 6.0},
            {"layer_id": "C", "item": "C_fact_correctness", "score": 6.0, "max_score": 8.0},
            {"layer_id": "D", "item": "D_engineering_judgment", "score": 2.0, "max_score": 6.0},
            {"layer_id": "E", "item": "E_linkage", "score": 0.5, "max_score": 2.0},
        ],
        "requirements": [],
    }
    llm_fn = lambda _p: json.dumps(
        {
            "adjustment": "상향",
            "proposed_d": 4.5,
            "delta": 2.5,
            "evidence_quotes": [{"intent_id": "INT_DIAGNOSIS_JUDGMENT", "quote": answer}],
            "reason": "진단 판단 근거 우수",
            "confidence": 0.9,
        },
        ensure_ascii=False,
    )
    out = apply_d_intent_to_grade(
        grade,
        question_text="산업용 필드버스 장애 진단 방법을 설명하시오.",
        answer_text=answer,
        llm_call=llm_fn,
        use_auto_switch=True,
    )
    assert out["qualitative_d_intent_evaluation"]["d_effective"] == 3.5
    assert out["qualitative_d_intent_evaluation"]["delta"] == 1.5
    assert out["deterministic_score"]["score_breakdown"]["D_engineering_judgment"] == 3.5
    assert out["total_score"] == 18.0
