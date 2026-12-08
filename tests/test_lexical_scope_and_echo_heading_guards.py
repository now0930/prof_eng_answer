"""Synthetic regressions for generic lexical guards and derived anchor scope."""

from __future__ import annotations

from pathlib import Path

from grading.evidence.fact_anchor_evidence_adapter import (
    ROOT,
    _derived_anchor_scope,
    _strip_question_echo_headings,
    evaluate_fact_anchor_requirements,
)


FLOW_TOPIC = "flow_measurement_meter_principles_velocity_selection"


def test_question_echo_heading_alone_does_not_satisfy_lexical_anchor() -> None:
    question = (
        "유량계의 유체 상태와 물성, 유량범위, 측정량, 정확도와 응답, "
        "압력손실, 설치조건 및 유지관리 요구를 비교하시오."
    )
    echo_only_answer = (
        "본론: 유체 상태와 물성, 유량범위, 측정량, 정확도·응답, 압력손실, 설치조건, 유지관리 비교"
    )
    res_echo = evaluate_fact_anchor_requirements(
        question_text=question,
        answer_text=echo_only_answer,
        topic_ids=[FLOW_TOPIC],
    )
    by_id_echo = {row["requirement_id"]: row for row in res_echo["requirements"]}
    assert by_id_echo["flow_meter_selection_tradeoffs"]["status"] == "MISSING"

    explanatory_answer = (
        "유량계 선정 시에는 유체 상태와 물성, 유량범위, 측정량, 정확도·응답, "
        "압력손실, 설치 조건, 출력 및 유지관리 요구를 종합적으로 비교해야 한다."
    )
    res_body = evaluate_fact_anchor_requirements(
        question_text=question,
        answer_text=explanatory_answer,
        topic_ids=[FLOW_TOPIC],
    )
    by_id_body = {row["requirement_id"]: row for row in res_body["requirements"]}
    assert by_id_body["flow_meter_selection_tradeoffs"]["status"] == "SATISFIED"


def test_compact_korean_spacing_matches_lexical_anchor_tokens() -> None:
    question = "공정 조건에 적합한 유량계 선정 기준과 현장 오차 대책을 설명하시오."
    spaced_answer = (
        "유량계 선정 기준으로는 유체 상태와 물성, 유량 범위, 정확도와 응답, "
        "압력 손실, 설치 조건, 유지 관리 요구를 함께 검토한다."
    )
    res = evaluate_fact_anchor_requirements(
        question_text=question,
        answer_text=spaced_answer,
        topic_ids=[FLOW_TOPIC],
    )
    by_id = {row["requirement_id"]: row for row in res["requirements"]}
    matched_tokens = by_id["flow_meter_selection_tradeoffs"]["matched_tokens"] if "matched_tokens" in by_id["flow_meter_selection_tradeoffs"] else by_id["flow_meter_selection_tradeoffs"]["matched_concept_tokens"]
    assert "설치조건" in matched_tokens
    assert "유량범위" in matched_tokens
    assert "압력손실" in matched_tokens
    assert by_id["flow_meter_selection_tradeoffs"]["status"] == "SATISFIED"


def test_derived_anchor_scope_preserves_ontology_owned_anchor() -> None:
    question = "오리피스 유량계에서 유체 물성, 설치조건, 압력손실, 유지관리 및 정확도를 설명하시오."
    topic_path = Path(ROOT) / "rubrics" / "topic_packs" / FLOW_TOPIC
    selected_ids, meta = _derived_anchor_scope(topic_path, question)
    assert meta["mode"] == "derived_question_contract"
    assert "flow_dp_primary_element_conditions" in selected_ids


def test_impulse_blockage_diagnosis_stays_unresolved_and_held() -> None:
    question = "차압식 유량계에서 도압관 막힘으로 발생하는 이상 및 진단 방법을 설명하라."
    res = evaluate_fact_anchor_requirements(
        question_text=question,
        answer_text="도압관이 막히면 지시가 고정되거나 지연된다.",
        topic_ids=[FLOW_TOPIC],
    )
    assert res["question_contract_selections"][0]["mode"] == "scope_unresolved"
    assert res["question_scope_diagnostics"][0]["evidence_status"] == "HOLD"


def test_short_section_headings_preserved_while_long_prompt_echo_stripped() -> None:
    question = (
        "운영 중인 제어시스템에 변경을 적용할 때 Release·Backup·Rollback·Regression "
        "검증 방법과 적용 후 운영·유지관리 기준을 설명하시오."
    )
    answer = (
        "3. Release·Backup·Restore\n"
        "본론: Release Backup Rollback Regression 검증 방법과 적용 후 운영 유지관리 기준\n"
        "변경 전 백업을 확보한다."
    )
    filtered = _strip_question_echo_headings(answer, question)
    assert "3. Release·Backup·Restore" in filtered
    assert "본론: Release Backup Rollback Regression" not in filtered
    assert "변경 전 백업을 확보한다." in filtered
