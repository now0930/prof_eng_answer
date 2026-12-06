"""Regression tests for dcs_plc_process_automation_distributed_control Topic Pack."""

from __future__ import annotations

import pytest

from grading.scoring.deterministic_primary_grader import grade_deterministically

TOPIC_ID = "dcs_plc_process_automation_distributed_control"
LEGACY_SCADA_TOPIC_ID = "plc_dcs_scada_remote_io_architecture_redundancy_availability_reliability"
QUESTION = (
    "공정제어 시스템에서 PLC와 DCS의 차이를 설명하고, "
    "공정 자동화에서 DCS가 널리 사용되는 이유를 설명하시오."
)


def _status_map(grade: dict) -> dict[str, str]:
    return {row["requirement_id"]: row["status"] for row in grade["requirements"]}


def test_question_routes_to_dcs_plc_topic_pack_without_breaking_scada_owner() -> None:
    full_grade = grade_deterministically(
        question_text=QUESTION,
        answer_text="PLC와 DCS는 아키텍처와 제어 분산 정도에 따라 역할을 구분한다.",
    )
    assert full_grade["topic_id"] == TOPIC_ID
    assert len(full_grade["requirements"]) == 8

    scada_grade = grade_deterministically(
        question_text="SCADA, PC 기반 제어 및 Remote I/O 아키텍처의 가용도와 신뢰도 구조를 설명하시오.",
        answer_text="SCADA는 광역 감시와 데이터 수집 계층이며 Remote I/O와 제어기 장애 영향을 구분한다.",
    )
    assert scada_grade["topic_id"] == LEGACY_SCADA_TOPIC_ID


def test_complete_dcs_plc_answer_satisfies_all_eight_anchors() -> None:
    answer = (
        "1. PLC와 DCS의 정의 및 비교\n"
        "PLC는 입력 신호를 프로그램에 따라 처리해 출력을 제어하는 범용 제어기로 시퀀스·이산제어에 강점이 있고, "
        "DCS는 여러 제어 노드에 제어 기능을 분산하고 네트워크로 연결해 연속공정 전체의 다중 PID 루프와 통합 운전·감시를 수행한다. "
        "'PLC는 PID 제어가 불가능하다'거나 'DCS는 시퀀스 제어가 불가능하다'는 단정은 오개념이다.\n"
        "2. PLC 및 DCS 시스템 구성\n"
        "PLC는 Input Module, CPU, Memory, Output Module, Communication Interface와 Programming Device로 구성되며 "
        "릴레이 제어를 대체해 하드와이어링 변경 없이 재프로그래밍으로 타이머·카운터·인터록 및 모터 기동·정지를 제어한다.\n"
        "DCS는 Field Instrument, I/O Module, Controller, Control Network, Operator Workstation, "
        "Engineering Workstation과 Historian/Alarm 기능을 통합한다.\n"
        "3. 분산제어 구조와 이중화\n"
        "DCS 분산제어는 여러 제어 노드가 담당 제어 루프를 독립 실행하여 단일 고장점(SPOF) 영향을 완화하고 "
        "장애 영향 국소화 및 배선 거리 감소를 달성한다.\n"
        "Controller, Control Network, I/O, Power Supply에 주·대기 이중화와 상태 진단·절체 기능을 적용해 "
        "운전 연속성과 가용성을 높이며, 이중화만으로 무정지 운전이나 안전 무결성이 절대 보장되는 것은 아니다.\n"
        "4. 공정 자동화 적용 이유\n"
        "정유·석유화학·발전 등 연속공정에서 다중 PID 루프를 분산 실행하면서도 중앙 운전실 통합 감시, "
        "알람 시간 기록 및 이력 분석을 일관되게 제공하기 위해 DCS가 널리 사용된다.\n"
        "5. PLC·DCS 기능 중첩, 선정 기준 및 SIS 구분\n"
        "현대 PLC와 DCS는 Fieldbus 현장 기능 블록 분산과 네트워크 이중화로 기능 중첩이 커지고 있어 "
        "공정 특성, 가용성, 유지보수성, 생애주기 비용을 종합 고려해 선정 기준을 수립한다.\n"
        "DCS는 정상 운전용 BPCS이며 위험 시 안전 상태로 유도하는 SIS와 독립성을 유지하고, "
        "SIL은 별도 위험 분석과 안전 인증 기준으로 구분해야 한다.\n"
    )
    grade = grade_deterministically(question_text=QUESTION, answer_text=answer)
    assert grade["topic_id"] == TOPIC_ID
    statuses = _status_map(grade)
    assert statuses == {
        "dpl_01_plc_dcs_definition_comparison": "SATISFIED",
        "dpl_02_plc_system_architecture": "SATISFIED",
        "dpl_03_dcs_system_architecture": "SATISFIED",
        "dpl_04_dcs_distributed_control_spof": "SATISFIED",
        "dpl_05_dcs_redundancy_availability": "SATISFIED",
        "dpl_06_dcs_process_automation_rationale": "SATISFIED",
        "dpl_07_plc_dcs_convergence_selection": "SATISFIED",
        "dpl_08_dcs_sis_sil_boundary": "SATISFIED",
    }


@pytest.mark.parametrize(
    "claim,expected_anchor",
    [
        ("PLC는 PID 제어가 불가능하다.", "dpl_01_plc_dcs_definition_comparison"),
        ("DCS는 시퀀스 제어가 불가능하다.", "dpl_01_plc_dcs_definition_comparison"),
        ("PLC는 FA에만 사용되고 DCS는 PA에만 사용된다.", "dpl_01_plc_dcs_definition_comparison"),
        ("분산제어는 제어기를 여러 대 설치하는 것만을 의미한다.", "dpl_04_dcs_distributed_control_spof"),
        ("모든 DCS는 CPU·통신·I/O가 기본 이중화되어 있다.", "dpl_05_dcs_redundancy_availability"),
        ("DCS 이중화만으로 Fail-safe가 보장된다.", "dpl_05_dcs_redundancy_availability"),
        ("DCS를 사용하면 공정 중단이 발생하지 않는다.", "dpl_05_dcs_redundancy_availability"),
        ("DCS 자체가 SIL을 보장한다.", "dpl_08_dcs_sis_sil_boundary"),
    ],
)
def test_dpl_e001_to_e008_misconceptions_marked_wrong(
    claim: str,
    expected_anchor: str,
) -> None:
    grade = grade_deterministically(question_text=QUESTION, answer_text=claim)
    assert grade["topic_id"] == TOPIC_ID
    statuses = _status_map(grade)
    assert statuses[expected_anchor] == "WRONG"
    row = next(r for r in grade["requirements"] if r["requirement_id"] == expected_anchor)
    assert row["source_span"] is not None


def test_quoted_or_negated_dcs_misconceptions_are_not_marked_wrong() -> None:
    answer = (
        "'DCS 자체가 SIL을 보장한다'는 주장은 잘못된 표현이며, "
        "BPCS(DCS)와 독립된 SIS를 구분해 위험 분석에 따라 SIL을 설계해야 한다."
    )
    grade = grade_deterministically(question_text=QUESTION, answer_text=answer)
    assert _status_map(grade)["dpl_08_dcs_sis_sil_boundary"] == "SATISFIED"


def test_evidence_spans_prefer_body_sentences_and_never_empty_on_non_missing() -> None:
    answer = (
        "1. 분산제어 구조\n"
        "DCS는 여러 제어 노드에 제어 루프를 분산 실행하고 단일 고장점(SPOF) 영향을 완화한다.\n"
        "2. 통합 및 선정 기준\n"
        "공정 특성과 유지보수성을 종합 고려해 적합한 시스템을 선택한다.\n"
    )
    grade = grade_deterministically(question_text=QUESTION, answer_text=answer)
    by_id = {row["requirement_id"]: row for row in grade["requirements"]}
    assert by_id["dpl_04_dcs_distributed_control_spof"]["status"] == "SATISFIED"
    assert not by_id["dpl_04_dcs_distributed_control_spof"]["evidence_text"].startswith("1. ")
    assert by_id["dpl_07_plc_dcs_convergence_selection"]["status"] == "PARTIAL"
    assert by_id["dpl_07_plc_dcs_convergence_selection"]["source_span"] is not None
    assert "공정 특성" in by_id["dpl_07_plc_dcs_convergence_selection"]["evidence_text"]
    for row in grade["requirements"]:
        if row["status"] != "MISSING":
            assert row["source_span"] is not None
            assert row["evidence_text"].strip()

