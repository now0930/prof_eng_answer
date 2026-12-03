"""Stage 4 & 5 tests covering all 9 keyword mention/explanation verification cases."""

from grading.evidence.keyword_explanation_evaluator import (
    evaluate_anchor_keyword_explanation,
)
from grading.scoring.deterministic_score_evidence import evaluate_score_evidence
from grading.scoring.grade_output_summarizer import _build_payload, _render

V_MODEL_ANCHOR = {
    "anchor_id": "sw04_v_model_definition",
    "statement": (
        "V-Model은 좌측의 요구사항·설계·구현 단계와 우측의 대응 시험·확인 단계를 "
        "연결하고, 시험기준을 개발 초기에 준비하는 lifecycle 모델이다."
    ),
    "keywords": ["V-Model", "좌측 개발", "우측 시험", "대응관계", "계측제어 SW", "추적성"],
    "core_terms": ["V-Model", "좌측 개발", "우측 시험", "대응관계"],
    "accepted_explanations": [
        "V-Model은 좌측의 개발 단계와 우측의 대응 시험 단계를 연결한다.",
        "요구사항과 Acceptance 기준, 아키텍처와 통합시험, 상세설계와 단위시험을 대응시킨다.",
    ],
    "rejected_explanations": [
        "코딩이 모두 끝난 후 시험을 처음 계획하는 순차모델로만 설명한다.",
    ],
}


def test_synonym_or_compact_expression_recognized():
    res = evaluate_anchor_keyword_explanation(
        topic_id="sw_topic",
        anchor=V_MODEL_ANCHOR,
        answer_text="VModel은 좌측개발과 우측시험 단계를 연결하여 초기 시험기준을 준비한다.",
    )
    assert res["mention_status"] == "MENTIONED"
    assert res["explanation_status"] in {"DEFINITION", "PRINCIPLE"}


def test_score_evidence_attaches_ade_keyword_support_without_changing_scores():
    answer = (
        "1. 개요\n"
        "- V-Model은 좌측 개발 단계와 우측 시험 단계를 연결한다.\n"
        "2. 현장 적용 및 판단\n"
        "- 현장 설비 검증 기준을 개발 초기에 선정하여 적용하기 때문에 시험 누락을 방지한다.\n"
    )
    kw_item = evaluate_anchor_keyword_explanation(
        topic_id="sw_topic",
        anchor=V_MODEL_ANCHOR,
        answer_text=answer,
    )
    kw_eval = {"score_effect": "none", "items": [kw_item]}

    baseline = evaluate_score_evidence(answer)
    enriched = evaluate_score_evidence(answer, keyword_explanation_evaluation=kw_eval)

    # Regression check: A, D, E numeric scores must remain identical.
    assert baseline["structure"]["score"] == enriched["structure"]["score"]
    assert baseline["engineering_judgment"]["score"] == enriched["engineering_judgment"]["score"]
    assert baseline["linkage"]["score"] == enriched["linkage"]["score"]

    support = enriched["keyword_supporting_evidence"]
    assert support["score_effect"] == "none"
    assert support["A_structure"]["mentioned_anchor_count"] == 1
    assert support["duplicate_penalty_guard"]["ownership_rule"] == (
        "B_owns_mention_completeness_C_owns_explanation_accuracy"
    )


def test_summarizer_renders_keyword_diagnostic_only_when_present():
    base_grade = {
        "total_score": 16.0,
        "max_score": 25.0,
        "verdict": "PASS",
        "summary": "테스트 요약",
        "breakdown": [
            {"layer_id": "A", "item": "A_structure", "score": 2.0, "max_score": 3.0},
            {"layer_id": "B", "item": "B_requirement_completeness", "score": 4.0, "max_score": 6.0},
            {"layer_id": "C", "item": "C_fact_correctness", "score": 5.5, "max_score": 8.0},
            {"layer_id": "D", "item": "D_engineering_judgment", "score": 3.0, "max_score": 6.0},
            {"layer_id": "E", "item": "E_linkage", "score": 1.5, "max_score": 2.0},
        ],
    }
    grade_with_kw = {
        **base_grade,
        "keyword_explanation_evaluation": {
            "score_effect": "none",
            "items": [
                {
                    "requirement_id": "sw04_v_model_definition",
                    "mention_status": "MENTIONED",
                    "explanation_status": "MENTION_ONLY",
                    "matched_core_terms": ["V-Model"],
                }
            ],
        },
    }
    payload_plain = _build_payload(base_grade)
    payload_kw = _build_payload(grade_with_kw)

    rendered_plain = _render({"overall_summary": "요약"}, payload_plain)
    rendered_kw = _render({"overall_summary": "요약"}, payload_kw)

    assert "[키워드 제시·설명 진단]" not in rendered_plain
    assert "[키워드 제시·설명 진단]" in rendered_kw
    assert "sw04_v_model_definition" in rendered_kw
    assert "단순 언급(설명 부족)" in rendered_kw
