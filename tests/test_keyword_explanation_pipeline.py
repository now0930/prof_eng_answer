"""Integration tests for Stage 3 keyword mention/explanation wiring."""

from grading.evidence.fact_anchor_evidence_adapter import (
    evaluate_fact_anchor_requirements,
)
from grading.scoring.evaluation_ledger import attach_canonical_evaluation_ledger

V_MODEL_TOPIC = (
    "instrumentation_control_software_lifecycle_v_model_traceability_verification_validation"
)


def test_fact_anchor_adapter_emits_keyword_explanation_and_links_claims():
    question = "계측제어 소프트웨어 개발에서 V-Model의 개념과 특징을 설명하시오."
    answer = (
        "V-Model은 좌측 개발 단계와 우측 시험 단계를 연결하고, "
        "요구사항과 Acceptance 기준, 아키텍처와 통합시험, 상세설계와 단위시험을 "
        "대응시키며 시험기준을 개발 초기에 준비한다."
    )
    claims = [
        {
            "claim_id": "claim_v_model_01",
            "polarity": "positive",
            "assertion_context": "asserted",
            "requirement_refs": ["sw04_v_model_definition"],
        }
    ]
    result = evaluate_fact_anchor_requirements(
        answer_text=answer,
        topic_ids=[V_MODEL_TOPIC],
        question_text=question,
        claims=claims,
    )
    kw_block = result["keyword_explanation_evaluation"]
    assert kw_block["score_effect"] == "none"
    assert kw_block["authority"] == "diagnostic_only"

    v_row = next(
        row for row in kw_block["items"]
        if row["requirement_id"] == "sw04_v_model_definition"
    )
    assert v_row["mention_status"] == "MENTIONED"
    assert v_row["explanation_status"] == "PRINCIPLE"
    assert "claim_v_model_01" in v_row["linked_claim_ids"]


def test_ledger_preserves_keyword_explanation_diagnostic_without_score_change():
    grade = {
        "total_score": 16.5,
        "score_breakdown": {
            "A_structure": 2.0,
            "B_requirement_completeness": 4.0,
            "C_fact_correctness": 5.5,
            "D_engineering_judgment": 3.5,
            "E_linkage": 1.5,
        },
        "keyword_explanation_evaluation": {
            "score_effect": "none",
            "authority": "diagnostic_only",
            "items": [
                {
                    "owner_topic_id": V_MODEL_TOPIC,
                    "requirement_id": "sw04_v_model_definition",
                    "mention_status": "MENTIONED",
                    "explanation_status": "MENTION_ONLY",
                    "score_effect": "none",
                }
            ],
            "summary": {"total_anchors": 1},
        },
    }
    attached = attach_canonical_evaluation_ledger(
        grade, question_text="V-Model의 개념과 추적성을 설명하시오."
    )
    ledger = attached["canonical_evaluation_ledger"]
    assert ledger["score_effect"] == "none"
    assert ledger["keyword_explanation_diagnostic"]["summary"]["total_anchors"] == 1
    assert attached["total_score"] == 16.5
