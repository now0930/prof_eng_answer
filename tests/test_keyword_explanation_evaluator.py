"""Unit tests for diagnostic keyword mention vs. explanation separation."""

from grading.evidence.keyword_explanation_evaluator import (
    evaluate_anchor_keyword_explanation,
)

V_MODEL_ANCHOR = {
    "anchor_id": "sw04_v_model_definition",
    "statement": (
        "V-Model은 좌측의 요구사항·설계·구현 단계와 우측의 대응 시험·확인 단계를 "
        "연결하고, 시험기준을 개발 초기에 준비하는 lifecycle 모델이다."
    ),
    "keywords": [
        "V-Model", "좌측 개발", "우측 시험", "대응관계", "계측제어 SW", "추적성",
    ],
    "core_terms": ["V-Model", "좌측 개발", "우측 시험", "대응관계"],
    "accepted_explanations": [
        "V-Model은 좌측의 개발 단계와 우측의 대응 시험 단계를 연결한다.",
        "요구사항과 Acceptance 기준, 아키텍처와 통합시험, 상세설계와 단위시험을 대응시킨다.",
    ],
    "rejected_explanations": [
        "코딩이 모두 끝난 후 시험을 처음 계획하는 순차모델로만 설명한다.",
    ],
}


def test_keyword_listing_only_is_mention_only():
    res = evaluate_anchor_keyword_explanation(
        topic_id="sw_topic",
        anchor=V_MODEL_ANCHOR,
        answer_text="V-Model, 좌측 개발, 우측 시험, 대응관계, 추적성",
    )
    assert res["mention_status"] == "MENTIONED"
    assert res["explanation_status"] == "MENTION_ONLY"
    assert res["score_effect"] == "none"


def test_keyword_with_basic_definition():
    res = evaluate_anchor_keyword_explanation(
        topic_id="sw_topic",
        anchor=V_MODEL_ANCHOR,
        answer_text="V-Model은 좌측 개발 단계와 우측 시험 단계를 연결하는 모델이다.",
    )
    assert res["mention_status"] == "MENTIONED"
    assert res["explanation_status"] in {"DEFINITION", "PRINCIPLE"}


def test_keyword_with_principle_and_mapping():
    res = evaluate_anchor_keyword_explanation(
        topic_id="sw_topic",
        anchor=V_MODEL_ANCHOR,
        answer_text=(
            "V-Model은 좌측 개발 단계와 우측 시험 단계를 연결하며, "
            "요구사항과 Acceptance 기준, 아키텍처와 통합시험, 상세설계와 단위시험을 "
            "대응시키고 시험기준을 개발 초기에 준비한다."
        ),
    )
    assert res["mention_status"] == "MENTIONED"
    assert res["explanation_status"] == "PRINCIPLE"


def test_keyword_with_rejected_explanation_separates_mention_from_error():
    res = evaluate_anchor_keyword_explanation(
        topic_id="sw_topic",
        anchor=V_MODEL_ANCHOR,
        answer_text="V-Model은 코딩이 모두 끝난 후 시험을 처음 계획하는 순차모델이다.",
    )
    assert res["mention_status"] == "MENTIONED"
    assert res["explanation_status"] == "REJECTED"
    assert res["rejected_explanation_matched"] is True


def test_accurate_explanation_without_exact_core_terms_is_implicit_concept():
    res = evaluate_anchor_keyword_explanation(
        topic_id="sw_topic",
        anchor=V_MODEL_ANCHOR,
        answer_text=(
            "요구사항과 Acceptance 기준, 아키텍처와 통합시험, 상세설계와 단위시험을 "
            "서로 대응시키고 시험기준을 개발 초기에 준비한다."
        ),
    )
    assert res["mention_status"] == "IMPLICIT_CONCEPT"
    assert res["explanation_status"] == "PRINCIPLE"


def test_irrelevant_answer_gets_no_credit():
    res = evaluate_anchor_keyword_explanation(
        topic_id="sw_topic",
        anchor=V_MODEL_ANCHOR,
        answer_text="차압식 유량계는 오리피스 전후 차압의 제곱근에 비례하여 유량을 측정한다.",
    )
    assert res["mention_status"] == "NOT_MENTIONED"
    assert res["explanation_status"] == "NONE"
