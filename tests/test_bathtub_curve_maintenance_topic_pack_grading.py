"""Synthetic regression tests for bathtub_curve_failure_rate_instrumentation_maintenance_strategy."""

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
TOPIC_ID = "bathtub_curve_failure_rate_instrumentation_maintenance_strategy"
TBM_CBM_TOPIC = "preventive_tbm_condition_based_cbm_maintenance_priority_selection"
OM_TOPIC = "control_system_operations_maintenance_calibration_inspection_spares_kpi"
RBD_TOPIC = "reliability_block_diagram_importance_analysis_redundancy_design"
FMEA_FTA_TOPIC = "instrumentation_fmea_fta_failure_analysis_procedure_application_differences"

MAIN_QUESTION = "욕조곡선을 설명하고, 계장시스템 유지보수 전략을 논하시오."
SPACING_VARIANT_QUESTION = "욕조곡선을 설명하고, 계장시스템 유지 보수 전략을 논하시오"
THREE_REGIONS_QUESTION = (
    "욕조곡선(Bathtub Curve)의 초기고장기·우발고장기·마모고장기별 고장 특성과 계장시스템 유지보수 전략을 설명하시오."
)
TBM_CBM_PREREQ_QUESTION = (
    "욕조곡선 구간별 고장 특성에 따른 계장설비 TBM과 CBM 적용 조건 및 유지보수 전략 선정 고려사항을 설명하시오."
)

ALL_SEVEN_ANCHORS = {
    "bt_01_bathtub_curve_three_regions_definition",
    "bt_02_early_failure_causes_and_burnin_commissioning",
    "bt_03_random_failure_characteristics_and_countermeasures",
    "bt_04_wearout_failure_tbm_cbm_and_renewal",
    "bt_05_cbm_tbm_observability_and_life_prerequisites",
    "bt_06_holistic_strategy_selection_and_ccf_constraints",
    "bt_07_operational_support_spares_obsolescence_and_feedback",
}


def _status_map(grade: dict) -> dict[str, str]:
    return {row["requirement_id"]: row["status"] for row in grade["requirements"]}


@pytest.mark.parametrize(
    "question,expected_anchors",
    [
        (MAIN_QUESTION, ALL_SEVEN_ANCHORS),
        (SPACING_VARIANT_QUESTION, ALL_SEVEN_ANCHORS),
        (
            THREE_REGIONS_QUESTION,
            ALL_SEVEN_ANCHORS - {"bt_07_operational_support_spares_obsolescence_and_feedback"},
        ),
        (
            TBM_CBM_PREREQ_QUESTION,
            {
                "bt_01_bathtub_curve_three_regions_definition",
                "bt_03_random_failure_characteristics_and_countermeasures",
                "bt_04_wearout_failure_tbm_cbm_and_renewal",
                "bt_05_cbm_tbm_observability_and_life_prerequisites",
                "bt_06_holistic_strategy_selection_and_ccf_constraints",
            },
        ),
    ],
)
def test_bathtub_questions_route_and_bind_expected_anchors(
    question: str,
    expected_anchors: set[str],
) -> None:
    route = route_question_topics(question)
    assert route["status"] == "ROUTED"
    assert route["primary_topic_id"] == TOPIC_ID
    assert TOPIC_ID in route["topic_ids"]
    if "TBM과 CBM" not in question:
        assert route["topic_ids"] == [TOPIC_ID]

    grade = grade_deterministically(
        question_text=question,
        answer_text="욕조곡선은 초기고장기, 우발고장기, 마모고장기로 구분된다.",
        qualitative_de_mode="off",
    )
    assert grade["topic_id"] == TOPIC_ID
    assert expected_anchors <= set(_status_map(grade))


def test_bathtub_strong_partial_and_misconception_grades() -> None:
    strong_answer = (
        "1. 개요\n"
        "욕조곡선(Bathtub Curve)은 운전시간에 따른 고장률 변화를 초기고장기(초기 높고 감소), 우발고장기(비교적 낮고 일정), 마모고장기(열화 누적으로 증가) 세 구간으로 구분한 신뢰성 모델이다.\n"
        "2. 초기고장기(Early Failure)\n"
        "초기고장은 설계 결함뿐 아니라 제조·조립·설치·배선·초기설정·시운전 오류에서도 발생하므로 Screening, Burn-in, FAT/SAT, 시운전 점검 및 고장원인분석(RCA)과 제조사 피드백으로 결함을 제거하고 중요 설비는 이중화와 예비품을 확보한다.\n"
        "3. 우발고장기(Random Failure)\n"
        "고장률이 비교적 일정하며 개별 발생 시점을 예측하기 어려운 무작위 고장 구간이므로 정기 기능시험과 자체진단으로 잠재고장을 확인하고 열화 징후가 있는 모드에 한해 CBM을 적용하며, 예측이 어려운 고장에는 이중화·예비품·고장 후 교체(Run-to-Failure)를 조합한다.\n"
        "4. 마모고장기(Wear-out Failure)\n"
        "노후화와 열화 누적으로 고장률이 상승하므로 수명-고장률 관계가 확인된 부품은 TBM 예방교체, 열화 추적이 가능한 설비는 CBM을 적용하고 실제 운전환경과 제조사 수명자료를 검토해 수리·설비갱신 및 단종 부품 예비품 확보를 병행한다.\n"
        "5. 선정 조건 및 고려사항\n"
        "CBM은 상태 측정과 열화 추적·예측이 가능할 때 성립하며, TBM은 수명과 고장률의 관계로 교체주기를 설정할 수 있을 때 적용해 각 구간을 단일 방식에 기계적으로 연결하지 않고 고장모드별로 선정한다.\n"
        "설비 중요도와 안전·환경·생산 영향, 유지보수 비용과 가용도, 이중화 시 공통원인고장(CCF) 회피를 종합 검토해 부품 및 고장모드별로 투자 우선순위를 결정한다.\n"
        "6. 현장 운영 지원\n"
        "제조사와의 협업, 고장 대응시간 단축, 부품별 교체 우선순위, 단종 및 예비품 관리, Cold/Warm Standby 대기운용을 통해 안전성과 가용도를 유지한다."
    )
    strong_grade = grade_deterministically(
        question_text=MAIN_QUESTION,
        answer_text=strong_answer,
        qualitative_de_mode="off",
    )
    assert strong_grade["total_score"] >= 18.0
    assert strong_grade["verdict"] in {"PASS", "PRACTICAL_TARGET", "HIGH_SCORE"}
    rows = _status_map(strong_grade)
    assert all(rows[a] == "SATISFIED" for a in ALL_SEVEN_ANCHORS)
    assert sum(1 for v in rows.values() if v == "WRONG") == 0

    partial_answer = (
        "욕조곡선은 초기에 고장률이 높다 낮아지고 중기에 일정하다 말기에 증가한다.\n"
        "초기고장은 가속노화시험과 제조사 피드백으로 대응하고 우발고장기는 예비품을 유지한다.\n"
        "마모고장기는 설계수명과 단종, 예비품 확보를 검토하고 교체 우선순위를 정한다."
    )
    partial_grade = grade_deterministically(
        question_text=MAIN_QUESTION,
        answer_text=partial_answer,
        qualitative_de_mode="off",
    )
    assert 8.0 <= partial_grade["total_score"] <= 16.0
    assert _status_map(partial_grade)["bt_05_cbm_tbm_observability_and_life_prerequisites"] == "MISSING"


@pytest.mark.parametrize(
    "wrong_sentence,target_anchor",
    [
        (
            "욕조곡선에서 초기고장기는 고장률이 계속 증가하고 마모고장기는 고장률이 감소한다.",
            "bt_01_bathtub_curve_three_regions_definition",
        ),
        (
            "초기고장은 오직 설계 결함에서만 발생하며 설치·배선·시운전과는 무관하다.",
            "bt_02_early_failure_causes_and_burnin_commissioning",
        ),
        (
            "우발고장기의 모든 우발고장은 열화 징후와 무관하게 CBM만으로 해결 가능하다.",
            "bt_03_random_failure_characteristics_and_countermeasures",
        ),
        (
            "수명과 고장률 관계가 없는 순수 무작위 고장에도 고정 주기 일괄 교체(TBM)가 최선이다.",
            "bt_04_wearout_failure_tbm_cbm_and_renewal",
        ),
        (
            "CBM 적용 여부는 상태 측정이나 열화 추적과 무관하게 설비 중요도만으로 결정된다.",
            "bt_05_cbm_tbm_observability_and_life_prerequisites",
        ),
    ],
)
def test_bathtub_misconceptions_flagged_wrong_unless_negated(
    wrong_sentence: str,
    target_anchor: str,
) -> None:
    bad_grade = grade_deterministically(
        question_text=MAIN_QUESTION,
        answer_text=wrong_sentence,
        qualitative_de_mode="off",
    )
    assert _status_map(bad_grade)[target_anchor] == "WRONG"

    negated = f"잘못된 주장 예시: '{wrong_sentence}' 라고 볼 수 없다."
    safe_grade = grade_deterministically(
        question_text=MAIN_QUESTION,
        answer_text=negated,
        qualitative_de_mode="off",
    )
    assert _status_map(safe_grade)[target_anchor] != "WRONG"


@pytest.mark.parametrize(
    "question,expected_topic_id",
    [
        (
            "예방보전(TBM)과 상태기반보전(CBM)의 차이점을 설명하고 적용 우선순위 선정방안을 논하시오.",
            TBM_CBM_TOPIC,
        ),
        (
            "계측제어시스템의 운영 및 유지보수 관리체계를 설명하시오.",
            OM_TOPIC,
        ),
        (
            "계장·제어시스템의 신뢰도 향상을 위한 RBD(신뢰성 블록도) 작성절차, 부품 중요도 분석 및 중복설계 적용방안을 설명하시오.",
            RBD_TOPIC,
        ),
        (
            "FMEA와 FTA의 절차와 적용상 차이점을 설명하시오.",
            FMEA_FTA_TOPIC,
        ),
    ],
)
def test_bathtub_aliases_preserve_nearby_topic_owners(
    question: str,
    expected_topic_id: str,
) -> None:
    route = route_question_topics(question)
    assert route["status"] == "ROUTED"
    assert route["primary_topic_id"] == expected_topic_id


def test_bathtub_anchors_have_zero_ontology_alias_collision() -> None:
    ont_idx = _ontology_anchor_alias_index()
    fa = json.loads((ROOT / "rubrics/topic_packs" / TOPIC_ID / "fact_anchor.json").read_text())
    collisions = [
        (anchor["anchor_id"], field, term)
        for anchor in fa["anchors"]
        for field in ("keywords", "core_terms")
        for term in anchor.get(field, [])
        if normalize_text(term) in ont_idx
    ]
    assert collisions == []
