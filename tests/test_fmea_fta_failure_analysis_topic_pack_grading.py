"""Synthetic regression tests for instrumentation_fmea_fta_failure_analysis_procedure_application_differences."""

from __future__ import annotations

import pytest

from grading.routing.deterministic_topic_router import route_question_topics
from grading.scoring.deterministic_primary_grader import grade_deterministically

TOPIC_ID = "instrumentation_fmea_fta_failure_analysis_procedure_application_differences"
FSRM_TOPIC = "functional_safety_reliability_modeling_fta_markov_rbd_ccf_pfd_pfh"
HAZOP_TOPIC = "hazop_lopa_ipl_risk_reduction_sil_target_allocation"

FULL_QUESTION = (
    "계장 시스템 고장 원인 분석을 위한 FMEA와 FTA의 적용 절차 및 활용상 차이점을 설명하시오."
)
COMPACT_QUESTION = (
    "계장 시스템 고장 원인 분석을 위한 FMEA, FTA 적용 절차, 활용상 차이점"
)
OCR_TYPO_QUESTION = (
    "계장 시스템 고장 원인 분석을 위한 FMEA, FTA 적중 절차, 활용상 차이점"
)

ALL_SEVEN_ANCHORS = {
    "ff_01_fmea_definition_inductive_bottom_up",
    "ff_02_fmea_procedure_boundary_mode_effect_action",
    "ff_03_function_signal_mode_cause_boundary",
    "ff_04_fta_definition_deductive_top_down_gates",
    "ff_05_fta_procedure_top_event_tree_evaluation",
    "ff_06_fmea_fta_application_differences",
    "ff_07_complementary_use_and_lifecycle_reliability_boundary",
}


def _status_map(grade: dict) -> dict[str, str]:
    return {row["requirement_id"]: row["status"] for row in grade["requirements"]}


@pytest.mark.parametrize("question", [FULL_QUESTION, COMPACT_QUESTION, OCR_TYPO_QUESTION])
def test_fmea_fta_questions_route_with_seven_anchor_contract(question: str) -> None:
    route = route_question_topics(question)
    assert route["status"] == "ROUTED"
    assert route["primary_topic_id"] == TOPIC_ID
    assert route["topic_ids"] == [TOPIC_ID]

    grade = grade_deterministically(
        question_text=question,
        answer_text="FMEA는 귀납적 고장모드 영향분석이고 FTA는 연역적 Top Event 분석이다.",
        qualitative_de_mode="off",
    )
    assert grade["topic_id"] == TOPIC_ID
    assert set(_status_map(grade)) == ALL_SEVEN_ANCHORS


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
            "HAZOP과 LOPA에서 IPL의 독립성 요건과 Target SIL 할당 절차를 설명하시오.",
            HAZOP_TOPIC,
        ),
    ],
)
def test_nearby_reliability_and_hazop_routing_remains_isolated(
    nearby_question: str,
    expected_topic_id: str,
) -> None:
    route = route_question_topics(nearby_question)
    assert route["primary_topic_id"] == expected_topic_id
    assert TOPIC_ID not in route["topic_ids"]


def test_clean_synthetic_answer_satisfies_all_seven_anchors_and_beats_flawed() -> None:
    clean_answer = (
        "1. FMEA 정의 및 적용 절차\n"
        "FMEA는 부품 또는 기능 단위에서 출발해 잠재 고장모드(Failure Mode)를 식별하고 "
        "그 원인, 국부·상위·최종 시스템 영향(Effect) 및 검출·완화 조치를 평가하는 귀납적(Bottom-Up) 기법이다.\n"
        "적용 절차는 분석 범위와 시스템 경계·기능 기준 정의, 고장모드 식별, 영향과 원인 분석, "
        "기존 예방·검출 수단 확인 및 심각도·발생도 기반 위험도 평가(FMECA/RPN), 개선조치 도출과 문서화 순으로 수행한다.\n"
        "2. 계장 루프 기능·신호·고장모드·원인 경계\n"
        "압력전송기의 기능은 압력을 정확하게 측정해 전달하는 것이며 4–20 mA는 신호 범위이지 기능 자체가 아니다. "
        "고장모드는 출력 고정, 편향, 드리프트, 단절, 응답 지연 등이며 도압관(impulse line) 막힘은 분석 수준과 경계에 따라 "
        "도압관의 고장모드 또는 측정 루프의 원인으로 구분하며 막힘 위치와 공정조건에 따라 오차 방향이 달라진다.\n"
        "3. FTA 정의 및 적용 절차\n"
        "FTA는 정의된 하나의 Top Event에서 출발해 중간사건과 기본사건을 AND/OR 게이트로 하향 전개하는 연역적(Top-Down) 기법으로 "
        "단일 Top Event 아래 여러 갈래의 복합 원인 경로를 표현한다. AND 게이트는 모든 입력 사건이 동시에 성립할 때, "
        "OR 게이트는 하나 이상의 입력 사건이 성립할 때 상위 사건이 발생한다.\n"
        "절차는 시스템 경계·운전조건을 반영해 불필요한 오동작 정지 vs 정지 요구 시 정지 실패처럼 모호하지 않은 Top Event를 정의하고 "
        "AND/OR 결함수를 작성한 뒤 Minimal Cut Set 정성 평가와 필요 시 기본사건 확률·공통원인고장(CCF)을 반영한 정량 평가로 개선대책을 검증한다.\n"
        "4. 활용상 차이점 및 수명주기 상호 보완\n"
        "FMEA는 귀납적(Bottom-Up)으로 잠재 고장모드와 영향을 망라적으로 식별하나 복수 사건 조합 표현이 어렵고, "
        "FTA는 연역적(Top-Down)으로 특정 사고 경로의 AND/OR 조합과 정량화에 강점이 있으나 Top Event와 경계가 부정확하면 경로를 누락할 수 있다.\n"
        "설계·운전 수명주기에서는 FMEA로 고장모드 후보를 정리하고 중요 시나리오를 FTA로 상세화해 상호 보완하며, "
        "단순 중복·Voting 구성이나 분석 기법만으로 신뢰도·SIL이 자동 보장되지 않으므로 CCF·진단·시험·V&V와 함께 종합 검증한다.\n"
    )
    flawed_answer = (
        "FMEA는 고장이나 영향을 표기하지 않고 원인만 찾는 연역적 Top-Down 기법이다.\n"
        "FTA는 하나의 원인만 표현할 수 있으며 AND 게이트는 하나만 발생해도 성립한다.\n"
        "4-20 mA는 계측 기능 자체이며 도압관 막힘 시 무조건 Output High로 고장난다.\n"
        "FMEA와 FTA를 수행하고 Voting 구조를 적용하면 SIL이 자동 보장된다.\n"
    )

    clean_grade = grade_deterministically(
        question_text=COMPACT_QUESTION,
        answer_text=clean_answer,
        qualitative_de_mode="off",
    )
    flawed_grade = grade_deterministically(
        question_text=COMPACT_QUESTION,
        answer_text=flawed_answer,
        qualitative_de_mode="off",
    )

    assert clean_grade["topic_id"] == TOPIC_ID
    assert _status_map(clean_grade) == {aid: "SATISFIED" for aid in ALL_SEVEN_ANCHORS}

    flawed_statuses = _status_map(flawed_grade)
    assert flawed_statuses["ff_01_fmea_definition_inductive_bottom_up"] == "WRONG"
    assert flawed_statuses["ff_03_function_signal_mode_cause_boundary"] == "WRONG"
    assert flawed_statuses["ff_04_fta_definition_deductive_top_down_gates"] == "WRONG"
    assert flawed_statuses["ff_07_complementary_use_and_lifecycle_reliability_boundary"] == "WRONG"
    assert clean_grade["total_score"] > flawed_grade["total_score"]


@pytest.mark.parametrize(
    "claim,expected_anchor",
    [
        (
            "FMEA는 최상위 사고에서 내려오는 연역적 Top-Down 분석이다.",
            "ff_01_fmea_definition_inductive_bottom_up",
        ),
        (
            "FMEA는 고장이나 영향을 표기하지 않고 원인만 나열하는 절차이다.",
            "ff_01_fmea_definition_inductive_bottom_up",
        ),
        (
            "FTA의 AND 게이트는 입력 사건 중 하나만 발생해도 상위 사건이 성립한다.",
            "ff_04_fta_definition_deductive_top_down_gates",
        ),
        (
            "FTA는 구조상 하나의 원인만 표현할 수 있어 복합 원인 조합을 나타낼 수 없다.",
            "ff_04_fta_definition_deductive_top_down_gates",
        ),
        (
            "도압관 막힘이 발생하면 공정조건과 무관하게 무조건 Output High로 출력된다.",
            "ff_03_function_signal_mode_cause_boundary",
        ),
        (
            "FMEA와 FTA는 목적과 방향이 완전히 동일한 같은 기법이다.",
            "ff_06_fmea_fta_application_differences",
        ),
        (
            "이중화 Voting 구성만으로 시스템 신뢰도와 SIL 등급이 자동 보장된다.",
            "ff_07_complementary_use_and_lifecycle_reliability_boundary",
        ),
    ],
)
def test_ff_misconceptions_marked_wrong_with_spans(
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


def test_quoted_or_negated_misconceptions_and_single_top_event_note_not_wrong() -> None:
    answer = (
        "FMEA는 단순 원인 찾기 기법이 아니며 부품·기능 단위에서 고장모드와 영향을 식별하는 귀납적(Bottom-Up) 기법이다.\n"
        "4–20 mA는 신호 범위이지 기능 자체가 아니며, 도압관 막힘이면 무조건 Output High라고 단정할 수 없고 "
        "막힘 위치와 공정조건·분석 수준에 따라 고장모드 또는 원인으로 구분한다.\n"
        "FTA는 하나의 Top Event(root)를 중심으로 전개하므로 서로 다른 여러 상위 사건을 한 트리에 동시에 표현하기 어렵지만, "
        "하나의 Top Event 아래에 여러 갈래의 중간사건·기본사건과 AND/OR 논리 게이트를 전개하는 연역적(Top-Down) 기법이다.\n"
        "AND 게이트는 모든 입력 사건이 동시에 성립할 때, OR 게이트는 하나 이상의 입력 사건이 성립할 때 발생한다.\n"
        "FMEA와 FTA는 방향과 목적이 동일한 기법이 아니며, Voting 중복 구성만으로 신뢰도와 SIL이 보장되는 것은 아니다."
    )
    grade = grade_deterministically(
        question_text=FULL_QUESTION,
        answer_text=answer,
        qualitative_de_mode="off",
    )
    statuses = _status_map(grade)
    for aid, status in statuses.items():
        assert status != "WRONG", (aid, status)
    assert statuses["ff_01_fmea_definition_inductive_bottom_up"] == "SATISFIED"
    assert statuses["ff_04_fta_definition_deductive_top_down_gates"] == "SATISFIED"
