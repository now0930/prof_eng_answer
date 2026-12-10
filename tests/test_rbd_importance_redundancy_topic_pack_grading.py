"""Synthetic regression tests for reliability_block_diagram_importance_analysis_redundancy_design."""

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
TOPIC_ID = "reliability_block_diagram_importance_analysis_redundancy_design"
FSRM_TOPIC = "functional_safety_reliability_modeling_fta_markov_rbd_ccf_pfd_pfh"
FMEA_FTA_TOPIC = "instrumentation_fmea_fta_failure_analysis_procedure_application_differences"
PLC_DCS_TOPIC = "plc_dcs_scada_remote_io_architecture_redundancy_availability_reliability"
HAZOP_TOPIC = "hazop_lopa_ipl_risk_reduction_sil_target_allocation"

FULL_QUESTION = (
    "계장·제어시스템의 신뢰도 향상을 위한 RBD(신뢰성 블록도) 작성절차, 부품 중요도 분석 및 중복설계 적용방안을 설명하시오."
)
COMPACT_QUESTION = (
    "RBD 작성절차, 부품 중요도 분석, 중복설계 적용방안을 설명하시오."
)
ROLE_COMPARISON_QUESTION = (
    "신뢰성공학에서 FMEA·FTA·RBD·부품 중요도 분석의 역할과 차이점을 구분하고, RBD 기반 중요도 분석과 중복설계 적용방안을 설명하시오."
)
VOTING_QUESTION = (
    "RBD(신뢰성 블록도)와 부품 중요도 분석(Birnbaum·Criticality·Fussell-Vesely)을 활용한 취약 구성품 도출 및 Voting 중복설계 선정 시 고려사항을 설명하시오."
)

ALL_SEVEN_ANCHORS = {
    "rir_01_rbd_success_logic_and_construction_procedure",
    "rir_02_rbd_vs_fta_fmea_role_and_direction",
    "rir_03_function_mode_cause_effect_separation",
    "rir_04_component_importance_measures_and_metrics",
    "rir_05_improvement_priority_holistic_criteria",
    "rir_06_evidence_based_redundancy_and_voting_selection",
    "rir_07_redundancy_limits_ccf_and_verification_boundary",
}

FIVE_CORE_ANCHORS = {
    "rir_01_rbd_success_logic_and_construction_procedure",
    "rir_04_component_importance_measures_and_metrics",
    "rir_05_improvement_priority_holistic_criteria",
    "rir_06_evidence_based_redundancy_and_voting_selection",
    "rir_07_redundancy_limits_ccf_and_verification_boundary",
}


def _status_map(grade: dict) -> dict[str, str]:
    return {row["requirement_id"]: row["status"] for row in grade["requirements"]}


@pytest.mark.parametrize(
    "question,expected_anchors,allow_compound",
    [
        (FULL_QUESTION, ALL_SEVEN_ANCHORS, False),
        (COMPACT_QUESTION, FIVE_CORE_ANCHORS, False),
        (VOTING_QUESTION, FIVE_CORE_ANCHORS, False),
        (ROLE_COMPARISON_QUESTION, ALL_SEVEN_ANCHORS, True),
    ],
)
def test_rbd_importance_redundancy_questions_route_with_expected_anchors(
    question: str,
    expected_anchors: set[str],
    allow_compound: bool,
) -> None:
    route = route_question_topics(question)
    assert route["status"] == "ROUTED"
    assert route["primary_topic_id"] == TOPIC_ID
    if allow_compound:
        assert TOPIC_ID in route["topic_ids"]
    else:
        assert route["topic_ids"] == [TOPIC_ID]

    grade = grade_deterministically(
        question_text=question,
        answer_text="RBD는 성공 경로를 표현하는 성공 논리 모델이며 중요도 분석 결과에 따라 중복설계를 적용한다.",
        qualitative_de_mode="off",
    )
    assert grade["topic_id"] == TOPIC_ID
    if allow_compound:
        assert expected_anchors <= set(_status_map(grade))
    else:
        assert set(_status_map(grade)) == expected_anchors


@pytest.mark.parametrize(
    "nearby_question,expected_topic_id",
    [
        (
            "기능안전 시스템의 RBD, FTA와 Markov Model을 비교하고 적용 방법을 설명하시오.",
            FSRM_TOPIC,
        ),
        (
            "SIS의 PFDavg와 PFH를 demand mode에 따라 구분하여 설명하시오.",
            FSRM_TOPIC,
        ),
        (
            "1oo1, 1oo2, 2oo2, 2oo3 구조의 신뢰도 특성과 선정 시 고려사항을 설명하시오.",
            FSRM_TOPIC,
        ),
        (
            "계장 시스템 고장 원인 분석을 위한 FMEA와 FTA의 적용 절차 및 활용상 차이점을 설명하시오.",
            FMEA_FTA_TOPIC,
        ),
        (
            "PLC 또는 DCS 이중화 시스템의 대상, 구조, 진단, 절체조건과 유지보수를 설명하시오.",
            PLC_DCS_TOPIC,
        ),
        (
            "HAZOP과 LOPA에서 IPL의 독립성 요건과 Target SIL 할당 절차를 설명하시오.",
            HAZOP_TOPIC,
        ),
    ],
)
def test_nearby_reliability_fmea_plc_hazop_routing_remains_isolated(
    nearby_question: str,
    expected_topic_id: str,
) -> None:
    route = route_question_topics(nearby_question)
    assert route["primary_topic_id"] == expected_topic_id
    assert TOPIC_ID not in route["topic_ids"]


def test_clean_synthetic_answer_satisfies_all_seven_anchors_and_beats_flawed() -> None:
    clean_answer = (
        "1. RBD 작성절차 및 신뢰성 기법 역할 구분\n"
        "RBD(신뢰성 블록도)는 시스템이 기능을 수행하기 위한 성공 경로(Success Path)를 블록으로 연결하는 성공 논리 모델이다.\n"
        "작성 절차는 ① 시스템 경계·요구 기능·운전조건 및 성공/고장 기준 정의, ② 독립 기능 블록 분할, "
        "③ 직렬·병렬·k-out-of-n 성공 경로 연결 모델링, ④ 독립성·수리·CCF 가정을 반영한 시스템 신뢰도 계산(직렬 R_s=∏R_i, 능동 병렬 R_p=1-∏(1-R_i)) 및 모델 검증 순으로 수행한다.\n"
        "FMEA는 '무엇이 고장날 수 있는가?'의 귀납적(Bottom-Up) 기법이고, FTA는 '왜 시스템 실패가 발생하는가?'에서 출발해 Top Event 아래 AND/OR 게이트로 다수 원인 조합을 전개하는 연역적(Top-Down) 실패 논리 모델이며, "
        "RBD는 '어떻게 해야 시스템이 성공하는가?'를 표현하는 성공 논리 모델이고, 중요도 분석은 '어떤 부품을 우선 개선해야 하는가?'를 정량 평가해 우선순위를 정한다.\n"
        "2. 계장 고장 계층 구분과 부품 중요도 분석\n"
        "계측 루프에서 기능(Function)은 압력 측정·전송이고 4–20 mA는 신호 형식이며, 출력 고정·편향·드리프트·단절은 고장 형태(Failure Mode), "
        "도압관(impulse line) 막힘은 원인, 압력 고지시는 국부 영향(Local Effect), 압축기 트립(Compressor Trip)은 시스템 영향(System Effect)으로 구분한다. "
        "도압관 막힘 시 오차 방향은 막힘 위치와 공정조건에 따라 달라진다.\n"
        "부품 중요도 분석에는 Birnbaum 중요도(I_B), Criticality 중요도(I_CR), Fussell-Vesely 중요도(I_FV), RAW/RRW를 활용하며, "
        "직렬계에서는 신뢰도가 낮은 부품이 크게 나타나지만 병렬·복합 구조에서는 중복 경로보다 직렬 단일고장점(SPOF)의 민감도와 기여도가 더 클 수 있다.\n"
        "3. 개선 우선순위 결정 및 중복설계 적용방안\n"
        "실제 개선 우선순위는 단순 신뢰도 수치만이 아니라 RBD 구조, 고장 영향 심각도(안전·설비정지), 중요도 지표, CCF 취약성, 개선 비용과 유지보수성을 종합 비교해 결정한다.\n"
        "중복설계는 중요도 분석을 통한 취약 구성품·SPOF 식별 근거(왜) → 중복 대상 선정(무엇을) → 능동 병렬·대기 중복(Standby)·Voting 구조 선정(어떻게) 순으로 전개한다. "
        "1oo2는 안전성(위험고장 억제)에 유리하나 불필요 트립(Spurious Trip)이 증가하고, 2oo2는 가용성에 유리하나 단일 위험고장에 취약하며, "
        "2oo3은 안전성과 가용성 균형에 유리하지만 비용·복잡도가 커지므로 Fail-Safe, 불필요 트립 허용도, 비용·정비 조건에 따라 선정하는 상충 관계(Trade-off)를 고려한다.\n"
        "4. 중복설계의 한계와 종합 검증 경계\n"
        "병렬·중복설계는 독립성 가정에 의존하므로 공통원인고장(CCF)과 절체 스위치·보팅 로직의 단일고장점(SPOF)이 있으면 효과가 제한된다. "
        "따라서 물리적 분리, 독립 전원·배관, 이기종 다양성(Diversity), 독립 정비·교정으로 CCF를 저감하고 진단(DC)·정기 기능시험(Proof Test)·운영 고장 이력 피드백으로 종합 검증해야 하며, "
        "중복·Voting 구성만으로 신뢰도나 SIL이 자동 보장되지 않는다.\n"
    )
    flawed_answer = (
        "RBD는 실패 경로를 전개하는 그림이므로 FTA와 완전히 동일하고 단순 물리 배선도이다.\n"
        "FMEA는 원인만 찾는 연역적 Top-Down 기법이며 FTA는 단일 원인만 표현한다.\n"
        "4-20 mA 자체가 계측 기능이며 도압관이 막히면 무조건 Output High로만 고장난다.\n"
        "RBD 구조나 고장 영향·CCF·비용을 고려하지 않고 신뢰도 수치만으로 개선 우선순위를 확정한다.\n"
        "1oo2 구조는 조건과 무관하게 항상 최선이며 Voting을 적용하면 시스템 신뢰도와 SIL이 자동 보장된다.\n"
    )

    clean_grade = grade_deterministically(
        question_text=FULL_QUESTION,
        answer_text=clean_answer,
        qualitative_de_mode="off",
    )
    flawed_grade = grade_deterministically(
        question_text=FULL_QUESTION,
        answer_text=flawed_answer,
        qualitative_de_mode="off",
    )

    assert clean_grade["topic_id"] == TOPIC_ID
    assert _status_map(clean_grade) == {aid: "SATISFIED" for aid in ALL_SEVEN_ANCHORS}

    flawed_statuses = _status_map(flawed_grade)
    assert flawed_statuses["rir_01_rbd_success_logic_and_construction_procedure"] == "WRONG"
    assert flawed_statuses["rir_02_rbd_vs_fta_fmea_role_and_direction"] == "WRONG"
    assert flawed_statuses["rir_03_function_mode_cause_effect_separation"] == "WRONG"
    assert flawed_statuses["rir_05_improvement_priority_holistic_criteria"] == "WRONG"
    assert flawed_statuses["rir_06_evidence_based_redundancy_and_voting_selection"] == "WRONG"
    assert flawed_statuses["rir_07_redundancy_limits_ccf_and_verification_boundary"] == "WRONG"
    assert clean_grade["total_score"] > flawed_grade["total_score"]


@pytest.mark.parametrize(
    "claim,expected_anchor",
    [
        (
            "신뢰성 블록도는 단순 물리 배선도와 같다.",
            "rir_01_rbd_success_logic_and_construction_procedure",
        ),
        (
            "RBD와 FTA는 관점이 같은 동일한 그림이며 차이가 없다.",
            "rir_02_rbd_vs_fta_fmea_role_and_direction",
        ),
        (
            "FMEA는 최상위 사고에서 내려오는 연역적 Top-Down 기법이다.",
            "rir_02_rbd_vs_fta_fmea_role_and_direction",
        ),
        (
            "도압관 막힘이 발생하면 공정조건과 무관하게 무조건 Output High로 고장난다.",
            "rir_03_function_mode_cause_effect_separation",
        ),
        (
            "모든 시스템 구조에서 개별 신뢰도가 가장 낮은 부품이 항상 가장 중요하다.",
            "rir_04_component_importance_measures_and_metrics",
        ),
        (
            "고장 영향이나 CCF·비용을 고려하지 않고 신뢰도 수치만으로 개선 우선순위를 확정한다.",
            "rir_05_improvement_priority_holistic_criteria",
        ),
        (
            "1oo2 구조는 조건과 무관하게 항상 최선이다.",
            "rir_06_evidence_based_redundancy_and_voting_selection",
        ),
        (
            "중복설계와 Voting을 적용하면 시스템 신뢰도와 SIL이 자동 보장된다.",
            "rir_07_redundancy_limits_ccf_and_verification_boundary",
        ),
    ],
)
def test_rir_misconceptions_marked_wrong_with_spans(
    claim: str,
    expected_anchor: str,
) -> None:
    grade = grade_deterministically(
        question_text=FULL_QUESTION,
        answer_text=claim,
        qualitative_de_mode="off",
    )
    assert grade["topic_id"] == TOPIC_ID
    statuses = _status_map(grade)
    assert statuses[expected_anchor] == "WRONG"
    row = next(r for r in grade["requirements"] if r["requirement_id"] == expected_anchor)
    assert row["source_span"] is not None


def test_quoted_or_negated_misconceptions_duality_and_series_example_not_wrong() -> None:
    answer = (
        "RBD(신뢰성 블록도)는 성공 경로를 표현하는 성공 논리 모델이며, 정적 이진 가정에서는 FTA와 논리적 쌍대 변환이 가능하지만 RBD와 FTA를 같은 그림으로 취급하지 않는다.\n"
        "작성 절차는 시스템 경계·요구 기능 및 성공 기준 정의, 기능 블록 분할, 직렬·병렬·k-out-of-n 성공 경로 연결, 독립성·CCF·수리 가정을 반영한 신뢰도 계산 및 검증으로 진행한다.\n"
        "FMEA는 '무엇이 고장날 수 있는가?'를 다루는 귀납적(Bottom-Up) 기법이고, FTA는 '왜 실패하는가?'에서 출발해 AND/OR 게이트로 다수 원인 경로를 전개하는 연역적(Top-Down) 기법이다.\n"
        "4–20 mA는 신호 형식이지 기능 자체가 아니며, 도압관 막힘이면 무조건 Output High라고 단정할 수 없고 원인·고장 형태·국부 영향·시스템 영향을 구분해야 한다.\n"
        "단순 직렬 시스템 가정 예시(PT 0.99, PLC 0.60, Relay 0.99, Valve 0.99)에서는 PLC의 신뢰도가 가장 낮아 우선 검토 대상이 되지만, 실제 우선순위는 Birnbaum·Criticality·Fussell-Vesely·RAW/RRW 지표와 RBD 직렬·병렬·SPOF 구조, 고장 영향, CCF, 비용을 종합해 결정한다.\n"
        "중복설계는 중요도 분석 근거에 따라 대상과 방식을 선정하며 1oo2가 항상 최선은 아니므로 안전성과 불필요 트립(Spurious Trip) 가용성 상충을 비교해 1oo2·2oo2·2oo3을 선정한다.\n"
        "이중화·Voting 구성만으로 신뢰도와 SIL이 보장되는 것은 아니므로 물리적 분리·다양성으로 CCF를 저감하고 진단·Proof Test·운영 이력으로 종합 검증한다."
    )
    grade = grade_deterministically(
        question_text=FULL_QUESTION,
        answer_text=answer,
        qualitative_de_mode="off",
    )
    statuses = _status_map(grade)
    for aid, status in statuses.items():
        assert status != "WRONG", (aid, status)
    assert statuses["rir_01_rbd_success_logic_and_construction_procedure"] == "SATISFIED"
    assert statuses["rir_02_rbd_vs_fta_fmea_role_and_direction"] == "SATISFIED"
    assert statuses["rir_04_component_importance_measures_and_metrics"] == "SATISFIED"
    assert statuses["rir_06_evidence_based_redundancy_and_voting_selection"] == "SATISFIED"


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
