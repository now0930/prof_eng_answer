"""Synthetic regression tests for reusing IIoT Smart Factory pack on Korean overview questions."""

from __future__ import annotations

import pytest

from grading.evidence.fact_anchor_evidence_adapter import evaluate_fact_anchor_requirements
from grading.evidence.iiot_smart_factory_anchor_policy import (
    IIOT_SMART_FACTORY_TOPIC_ID,
    SMART_FACTORY_OVERVIEW_ANCHORS,
    evaluate_iiot_smart_factory_evidence,
)
from grading.routing.deterministic_topic_router import route_question_topics
from grading.scoring.deterministic_primary_grader import grade_deterministically

SMART_FACTORY_QUESTION = (
    "스마트 팩토리의 개념과 구성요소를 설명하고, 산업계측제어 관점에서 적용 시 문제점과 개선방안을 논하시오."
)


def test_smart_factory_overview_routes_and_scopes_to_eligible_anchors() -> None:
    route = route_question_topics(SMART_FACTORY_QUESTION)
    assert route["status"] == "ROUTED"
    assert route["primary_topic_id"] == IIOT_SMART_FACTORY_TOPIC_ID
    assert route["topic_ids"] == [IIOT_SMART_FACTORY_TOPIC_ID]

    ev = evaluate_fact_anchor_requirements(
        topic_ids=[IIOT_SMART_FACTORY_TOPIC_ID],
        question_text=SMART_FACTORY_QUESTION,
        answer_text="초기 테스트 문장입니다.",
    )
    assert {r["requirement_id"] for r in ev["requirements"]} == SMART_FACTORY_OVERVIEW_ANCHORS


def test_smart_factory_strong_and_sparse_synthetic_answers() -> None:
    strong_answer = (
        "1. 개념 및 구성요소\n"
        "스마트 팩토리는 현장의 센서·계측기·PLC/DCS 설비 데이터를 IIoT 네트워크와 플랫폼 및 AI·디지털 트윈으로 연결해 실시간으로 파악하고 품질과 설비 예지보전 및 에너지를 최적화하는 공장이다.\n"
        "계층 아키텍처는 필드 센서·구동기 및 PLC/DCS 디바이스 계층, 엣지 게이트웨이 수집 계층, 클라우드·MES/ERP 데이터 플랫폼·애플리케이션 계층으로 구성된다.\n"
        "2. 산업계측제어 관점의 문제점과 개선방안\n"
        "실시간 제어와 인터락 및 SIS 안전 기능은 클라우드 네트워크 지연이나 단절에 영향을 받지 않도록 OT 제어 경계를 분리·보존하고 로컬 폐루프에서 수행해야 한다.\n"
        "현장 측정 데이터의 노이즈와 검교정 불일치로 인한 데이터 품질 저하를 막기 위해 타임스탬프 시간 동기화, 단위, 품질 코드를 포함한 표준 메타데이터 체계를 구축한다.\n"
        "OT/IT 연계 시 사이버 보안 위협을 차단하기 위해 IEC 62443 기반 망분리, DMZ 방화벽, 인증 및 최소권한 접근 통제를 적용한다.\n"
        "기존 노후 레거시 설비의 이종 프로토콜 문제는 OPC UA 기반 게이트웨이와 어댑터를 통해 파일럿 라인부터 단계적·점진적으로 전환하여 생산 중단을 최소화한다.\n"
        "도입 시 기술 자체보다 가동률 향상, 다운타임 감소, 추적성 및 KPI 기반 ROI 검증을 우선순위로 두고 단계별 개선방안을 검증한다."
    )
    grade = grade_deterministically(
        question_text=SMART_FACTORY_QUESTION,
        answer_text=strong_answer,
        qualitative_de_mode="off",
    )
    assert grade["topic_id"] == IIOT_SMART_FACTORY_TOPIC_ID
    assert grade["total_score"] >= 18.0
    assert grade["verdict"] in {"PASS", "PRACTICAL_TARGET", "HIGH_SCORE"}
    rows = {r["requirement_id"]: r["status"] for r in grade["requirements"]}
    satisfied = sum(1 for v in rows.values() if v == "SATISFIED")
    assert satisfied >= 6
    assert sum(1 for v in rows.values() if v == "WRONG") == 0

    sparse_grade = grade_deterministically(
        question_text=SMART_FACTORY_QUESTION,
        answer_text="스마트 팩토리는 센서와 클라우드를 연결한 자동화 공장이다.",
        qualitative_de_mode="off",
    )
    assert sparse_grade["verdict"] == "FAIL"
    assert sparse_grade["total_score"] < 12.0
    assert (
        evaluate_iiot_smart_factory_evidence(
            "iiot_security_zero_trust_least_privilege",
            "보안이 중요하다.",
            "MISSING",
        )
        is None
    )


@pytest.mark.parametrize(
    "question,expected_topic_id",
    [
        (
            "스마트 MCC의 전동기 감시·진단 기능과 기존 MCC 대비 장점을 설명하시오.",
            "smart_mcc_intelligent_motor_control_center_diagnostics",
        ),
        (
            "스마트 포지셔너의 밸브 시그니처 진단과 예지보전 활용 방안을 설명하시오.",
            "smart_positioner_diagnostics_valve_signature_predictive_maintenance",
        ),
        (
            "제조현장 Historian과 MES 연동 시 타임스탬프·품질코드 및 IT/OT 데이터 통합 방안을 설명하시오.",
            "historian_mes_it_ot_integration_industrial_data_quality_realtime_processing",
        ),
    ],
)
def test_smart_factory_aliases_do_not_hijack_nearby_topics(
    question: str,
    expected_topic_id: str,
) -> None:
    route = route_question_topics(question)
    assert route["status"] == "ROUTED"
    assert route["primary_topic_id"] == expected_topic_id
