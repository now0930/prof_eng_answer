"""Synthetic regression tests for preventive_tbm_condition_based_cbm_maintenance_priority_selection."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from grading.routing.deterministic_topic_router import (
    _ontology_anchor_alias_index,
    normalize_text,
    route_question_topics,
)
from grading.scoring.deterministic_primary_grader import grade_deterministically

ROOT = Path(__file__).resolve().parents[1]
TOPIC_ID = "preventive_tbm_condition_based_cbm_maintenance_priority_selection"
OM_TOPIC = "control_system_operations_maintenance_calibration_inspection_spares_kpi"
SMART_POS_TOPIC = "smart_positioner_diagnostics_valve_signature_predictive_maintenance"
INDUSTRIAL_AI_TOPIC = "industrial_ai_machine_learning_anomaly_predictive_maintenance_model_lifecycle"
VALVE_MAINT_TOPIC = "control_valve_maintenance_inspection_troubleshooting_overhaul_reassembly_testing"
RBD_TOPIC = "reliability_block_diagram_importance_analysis_redundancy_design"
FMEA_FTA_TOPIC = "instrumentation_fmea_fta_failure_analysis_procedure_application_differences"

FULL_QUESTION = (
    "예방보전(TBM)과 상태기반보전(CBM)의 차이점을 설명하고 적용 우선순위 선정방안을 논하시오."
)
SPACING_VARIANT_QUESTION = (
    "예방 보전과 상태 기반 보전 차이점, 적용 우선 순위 선정 방안"
)
PATTERN_PF_QUESTION = (
    "시간기반보전(TBM)과 상태기반보전(CBM)의 고장 패턴(P-F 구간)·비용 구조 차이와 설비 중요도 기반 적용 우선순위 결정 절차를 설명하시오."
)
DECISION_FEEDBACK_QUESTION = (
    "중요 설비의 상태 측정·열화 추적 가능성에 따른 CBM과 TBM 선정 기준 및 적용 후 모니터링·피드백 방안을 설명하시오."
)

ALL_SEVEN_ANCHORS = {
    "tbm_cbm_01_tbm_cbm_definition_and_trigger_basis",
    "tbm_cbm_02_failure_pattern_pf_interval_and_applicability",
    "tbm_cbm_03_cost_structure_tradeoff_and_risk_comparison",
    "tbm_cbm_04_asset_criticality_and_consequence_first_screening",
    "tbm_cbm_05_measurability_degradation_predictability_decision_logic",
    "tbm_cbm_06_priority_selection_procedure_and_evaluation_matrix",
    "tbm_cbm_07_dynamic_feedback_monitoring_and_strategy_transition",
}

PF_AND_PROCEDURE_ANCHORS = ALL_SEVEN_ANCHORS - {
    "tbm_cbm_07_dynamic_feedback_monitoring_and_strategy_transition",
}

DECISION_FEEDBACK_ANCHORS = {
    "tbm_cbm_01_tbm_cbm_definition_and_trigger_basis",
    "tbm_cbm_04_asset_criticality_and_consequence_first_screening",
    "tbm_cbm_05_measurability_degradation_predictability_decision_logic",
    "tbm_cbm_06_priority_selection_procedure_and_evaluation_matrix",
    "tbm_cbm_07_dynamic_feedback_monitoring_and_strategy_transition",
}


def _status_map(grade: dict) -> dict[str, str]:
    return {row["requirement_id"]: row["status"] for row in grade["requirements"]}


@pytest.mark.parametrize(
    "question,expected_anchors",
    [
        (FULL_QUESTION, ALL_SEVEN_ANCHORS),
        (SPACING_VARIANT_QUESTION, ALL_SEVEN_ANCHORS),
        (PATTERN_PF_QUESTION, PF_AND_PROCEDURE_ANCHORS),
        (DECISION_FEEDBACK_QUESTION, DECISION_FEEDBACK_ANCHORS),
    ],
)
def test_tbm_cbm_questions_route_with_expected_anchors(
    question: str,
    expected_anchors: set[str],
) -> None:
    route = route_question_topics(question)
    assert route["status"] == "ROUTED"
    assert route["primary_topic_id"] == TOPIC_ID
    assert route["topic_ids"] == [TOPIC_ID]

    grade = grade_deterministically(
        question_text=question,
        answer_text=(
            "예방보전(TBM)은 운전시간과 주기 기준이고 상태기반보전(CBM)은 상태 감시와 열화 징후 기준이다."
        ),
        qualitative_de_mode="off",
    )
    assert grade["topic_id"] == TOPIC_ID
    assert expected_anchors <= set(_status_map(grade))


@pytest.mark.parametrize(
    "nearby_question,expected_topic_id",
    [
        (
            "제어시스템 예방정비와 상태기반·예지정비의 적용기준을 설명하시오.",
            OM_TOPIC,
        ),
        (
            "계측제어시스템의 운영 및 유지보수 관리체계를 설명하시오.",
            OM_TOPIC,
        ),
        (
            "계측제어 예비품의 Critical Spare 선정과 재고관리 방법을 설명하시오.",
            OM_TOPIC,
        ),
        (
            "Time-based, condition-based와 predictive maintenance를 비교하고 적용 기준을 제시하시오.",
            SMART_POS_TOPIC,
        ),
        (
            "스마트 포지셔너 진단 및 밸브 시그니처를 활용한 예지보전 방안을 설명하시오.",
            SMART_POS_TOPIC,
        ),
        (
            "예지보전과 Remaining Useful Life Model의 구축 및 평가방안을 설명하시오.",
            INDUSTRIAL_AI_TOPIC,
        ),
        (
            "제어밸브의 안전격리부터 as-found 검사, 고장진단, 분해·정비·재조립, 시험 및 복구까지 절차를 설명하시오.",
            VALVE_MAINT_TOPIC,
        ),
        (
            "계장·제어시스템의 신뢰도 향상을 위한 RBD(신뢰성 블록도) 작성절차, 부품 중요도 분석 및 중복설계 적용방안을 설명하시오.",
            RBD_TOPIC,
        ),
        (
            "계장 시스템 고장 원인 분석을 위한 FMEA와 FTA의 적용 절차 및 활용상 차이점을 설명하시오.",
            FMEA_FTA_TOPIC,
        ),
    ],
)
def test_nearby_maintenance_and_reliability_routing_remains_isolated(
    nearby_question: str,
    expected_topic_id: str,
) -> None:
    route = route_question_topics(nearby_question)
    assert route["primary_topic_id"] == expected_topic_id
    assert TOPIC_ID not in route["topic_ids"]


def test_clean_synthetic_answer_satisfies_all_seven_anchors_and_beats_flawed() -> None:
    clean_answer = (
        "1. 예방보전(TBM)과 상태기반보전(CBM)의 개념 및 차이점\n"
        "예방보전 중 TBM(Time-Based Maintenance)은 경과 시간·운전시간 등 정해진 일정 주기를 기준으로 계획 교체를 수행하는 기법이고, "
        "CBM(Condition-Based Maintenance)은 진동·온도·전류·윤활유 등 설비의 물리적 상태 지표를 모니터링하여 이상 징후·기준치 초과 시 조기 대응하는 보전이다. "
        "두 기법 모두 고장 후 복구하는 사후보전(CM)과 구분되며, 감시 이력이 축적되면 잔존수명 예측 기반 예지보전(PdM)으로 발전한다.\n"
        "고장 패턴 측면에서 TBM은 마모·노후 등 연령 의존형(Wear-out) 고장 패턴에 적합하며 무작위 고장에 맹목 적용 시 과잉정비와 작업유발고장이 증가한다. "
        "반면 CBM은 잠재고장(P)에서 기능고장(F)으로 진행하는 P-F 구간이 존재하고 감시 주기를 P-F/2 이하로 충분히 짧게 유지해 열화 징후를 포착할 수 있을 때 성립한다.\n"
        "비용 구조에서 TBM은 초기 센서·진단 투자비가 적지만 잔존수명이 남은 건전 부품의 과잉교체 비용이 발생하고, "
        "CBM은 불필요한 교체를 줄여 수행비용과 비계획 다운타임을 낮추지만 센서·데이터 수집·진단 모델 구축의 초기 투자비(CAPEX)가 들므로 생애주기비용(LCC)으로 비교한다.\n"
        "2. 적용 우선순위 선정 기준 및 의사결정 분기\n"
        "우선순위 선정에서는 먼저 설비 중요도와 고장 결과(안전·환경 영향, Plant Shutdown, 예상 다운타임, 예비품 리드타임)를 평가한다. "
        "고장 영향이 경미하고 온라인 전환·교체가 가능한 비중요·단순 설비는 사후보전(CM/Run-to-Failure)으로 분류해 보전 비용을 최소화한다.\n"
        "핵심 설비 내부에서는 상태 측정 가능성과 열화 추적 가능성으로 전략을 분기한다. "
        "진동·온도·전류 등 상태 측정이 가능하고 열화 추세(P-F 구간)를 추적·예측할 수 있으면 CBM을 우선 적용한다. "
        "열화 징후 추적이 어렵더라도 통계적 마모 수명 모델(R(t), MTBF)이 존재하면 고장 전 선제적 교체를 위해 TBM을 선정한다. "
        "열화 예측도 어렵고 급작스러운 파단·무작위 고장 또는 숨은고장이 지배적이면 이중화·재설계 또는 고장탐지시험(Proof Test)을 검토한다.\n"
        "3. 단계적 우선순위 선정 절차\n"
        "① 중요 설비 선별 및 Plant Shutdown·예상 다운타임 평가 → ② 고장 패턴·열화 추적 가능성(P-F 구간)·수명 모델(R(t)) 판별 → "
        "③ 예비품 보유·리드타임, 교체·수리 소요시간, 정비창 및 LCC/ROI 검토 → ④ 중요도×추적성 매트릭스(RCM 논리)로 CBM·TBM·CM·이중화 우선순위를 배정한다.\n"
        "4. 적용 후 모니터링 및 피드백 전환\n"
        "선정된 TBM·CBM 전략은 고정하지 않고 고장 이력, 알람 적중률, 부품 수급·가격, R(t) 정확도, 조치시간과 기대효과·비용 실적을 정기 모니터링해 피드백한다. "
        "효과가 낮거나 비용이 과다하면 보전 기법을 전환(TBM→CBM 등)하여 설비 가동률 향상·유지 목표에 맞춘 PDCA 개선을 지속한다.\n"
    )
    flawed_answer = (
        "TBM은 설비의 진동과 온도 상태를 감시해 보전하며 CBM은 고장 발생 후 수리하는 사후보전과 같다.\n"
        "열화 징후와 P-F 구간이 전혀 없는 갑작스러운 파단도 CBM만으로 완벽히 사전 포착해 예방할 수 있다.\n"
        "CBM은 초기 투자비나 설비 중요도와 무관하게 모든 설비에 무조건 가장 저렴하고 항상 우월하다.\n"
        "고장 영향이나 설비 중요도와 무관하게 설비 단가와 센서 수만으로 CBM 우선순위가 결정된다.\n"
        "신뢰도·수명 모델 R(t)을 알 수 없거나 적용이 어렵다면 TBM으로 전환하는 것이 적합하다.\n"
        "초기에 선정한 TBM과 CBM 전략은 절대 변경하지 않고 영구 고정해 운영한다.\n"
    )

    clean_grade = grade_deterministically(
        question_text=SPACING_VARIANT_QUESTION,
        answer_text=clean_answer,
        qualitative_de_mode="off",
    )
    flawed_grade = grade_deterministically(
        question_text=SPACING_VARIANT_QUESTION,
        answer_text=flawed_answer,
        qualitative_de_mode="off",
    )

    assert clean_grade["topic_id"] == TOPIC_ID
    assert _status_map(clean_grade) == {aid: "SATISFIED" for aid in ALL_SEVEN_ANCHORS}

    flawed_statuses = _status_map(flawed_grade)
    assert flawed_statuses["tbm_cbm_01_tbm_cbm_definition_and_trigger_basis"] == "WRONG"
    assert flawed_statuses["tbm_cbm_02_failure_pattern_pf_interval_and_applicability"] == "WRONG"
    assert flawed_statuses["tbm_cbm_03_cost_structure_tradeoff_and_risk_comparison"] == "WRONG"
    assert flawed_statuses["tbm_cbm_04_asset_criticality_and_consequence_first_screening"] == "WRONG"
    assert flawed_statuses["tbm_cbm_05_measurability_degradation_predictability_decision_logic"] == "WRONG"
    assert flawed_statuses["tbm_cbm_07_dynamic_feedback_monitoring_and_strategy_transition"] == "WRONG"
    assert clean_grade["total_score"] > flawed_grade["total_score"]


def test_coaching_decision_logic_case_satisfies_criticality_and_branching() -> None:
    answer = (
        "설비 중요도 평가에서 고장 시 Plant Shutdown이 발생하는 중요 설비를 우선 대상으로 선별하고, "
        "고장 영향이 경미한 비중요 설비는 사후보전(CM/Run-to-Failure)으로 관리한다.\n"
        "중요 설비 중 설비 A처럼 진동·온도·전류 측정이 가능하고 열화 추적을 할 수 있으면 CBM을 우선 적용한다.\n"
        "반면 설비 B처럼 열화 징후 추적이 어렵고 갑작스러운 파단이 우려되더라도 신뢰할 수 있는 마모 수명 모델(R(t)·MTBF)이 존재하면 선제적 교체(TBM)를 선정하며, "
        "열화 추적도 수명 모델도 없는 순수 무작위 고장에는 이중화·재설계와 Proof Test를 병행한다.\n"
    )
    grade = grade_deterministically(
        question_text=FULL_QUESTION,
        answer_text=answer,
        qualitative_de_mode="off",
    )
    statuses = _status_map(grade)
    assert statuses["tbm_cbm_04_asset_criticality_and_consequence_first_screening"] == "SATISFIED"
    assert statuses["tbm_cbm_05_measurability_degradation_predictability_decision_logic"] == "SATISFIED"
    assert all(status != "WRONG" for status in statuses.values())


def test_keyword_only_shallow_mention_never_achieves_satisfied() -> None:
    shallow_answer = "예방보전 TBM 상태기반보전 CBM 비용 효과 예측모델 중요설비 우선순위 모니터링 피드백"
    grade = grade_deterministically(
        question_text=FULL_QUESTION,
        answer_text=shallow_answer,
        qualitative_de_mode="off",
    )
    statuses = _status_map(grade)
    assert all(status in {"PARTIAL", "MISSING"} for status in statuses.values()), statuses


def test_quoted_or_negated_misconceptions_and_valid_cost_note_not_wrong() -> None:
    answer = (
        "TBM은 시간·사용량 주기를 기준으로 보전하고, CBM은 진동·온도 등 물리적 상태 감시 기준을 적용하며 사후보전(CM)과 동일하지 않다.\n"
        "CBM이 불필요한 교체를 줄여 수행비용이 낮을 수 있지만 초기 센서·진단 투자비를 고려해야 하므로 모든 설비에 무조건 가장 저렴하다고 볼 수 없다.\n"
        "단순히 설비 단가나 설치된 센서 수만으로 우선순위를 정할 수 없으며, 설비 중요도와 Plant Shutdown 영향이 큰 핵심 설비를 먼저 골라야 한다.\n"
        "신뢰도·수명 모델 R(t)을 모를 때 TBM으로 전환한다는 것은 잘못된 주장이며, 열화 추적이 어렵고 마모형 수명 모델(R(t))이 있을 때 선제적 TBM이 유효하고 "
        "열화 징후가 없는 갑작스러운 파단을 CBM으로 예방할 수 있다고 단정하지 않는다.\n"
        "한 번 정한 TBM/CBM 전략은 고정할 수 없으며 실적·비용 피드백으로 보전 기법을 수정·전환해 설비 가동률을 높인다."
    )
    grade = grade_deterministically(
        question_text=FULL_QUESTION,
        answer_text=answer,
        qualitative_de_mode="off",
    )
    statuses = _status_map(grade)
    for aid, status in statuses.items():
        assert status != "WRONG", (aid, status)


def test_new_topic_pack_terms_do_not_collide_with_ontology_alias_index() -> None:
    concepts_payload = json.loads((ROOT / "grading_ontology/engineering_concepts.json").read_text())
    alias_keys = {
        normalize_text(str(alias))
        for concept in concepts_payload.get("concepts", [])
        for alias in concept.get("aliases", [])
        if len(normalize_text(str(alias))) >= 4
    }
    fact_pack = json.loads(
        (ROOT / "rubrics/topic_packs" / TOPIC_ID / "fact_anchor.json").read_text()
    )
    for anchor in fact_pack["anchors"]:
        for field in ("keywords", "core_terms"):
            for term in anchor.get(field, []):
                assert normalize_text(str(term)) not in alias_keys, (
                    anchor["anchor_id"],
                    field,
                    term,
                )
    idx = _ontology_anchor_alias_index()
    assert all(
        owner["topic_id"] != TOPIC_ID
        for owners in idx.values()
        for owner in owners
    )
