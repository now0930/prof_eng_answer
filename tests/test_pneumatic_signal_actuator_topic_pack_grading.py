"""Regression tests for pneumatic_signal_actuator_hybrid_control_hart_dcs Topic Pack."""

from __future__ import annotations

import pytest

from grading.scoring.deterministic_primary_grader import grade_deterministically

TOPIC_ID = "pneumatic_signal_actuator_hybrid_control_hart_dcs"
FULL_QUESTION = (
    "4–20 mA·HART·DCS 시대에 공압 신호와 공압 액추에이터를 구분하고, "
    "공압 액추에이터가 계속 사용되는 이유와 전동식 대안 및 선정 기준을 설명하시오."
)
HYBRID_FAILSAFE_QUESTION = (
    "3–15 psig 공압 신호의 변화와 DCS 4–20 mA·HART–디지털 포지셔너–공압 액추에이터 "
    "하이브리드 루프 구조, 스프링 리턴 Fail-safe 원리 및 고장 모드 검증 사항을 설명하시오."
)


def _status_map(grade: dict) -> dict[str, str]:
    return {row["requirement_id"]: row["status"] for row in grade["requirements"]}


def test_question_routes_to_pneumatic_signal_actuator_and_preserves_nearby_owners() -> None:
    full_grade = grade_deterministically(
        question_text=FULL_QUESTION,
        answer_text="제어 신호와 구동 에너지를 분리해 공압 액추에이터를 평가한다.",
    )
    assert full_grade["topic_id"] == TOPIC_ID
    assert len(full_grade["requirements"]) == 8

    scoped_grade = grade_deterministically(
        question_text=HYBRID_FAILSAFE_QUESTION,
        answer_text="DCS 4-20 mA·HART 출력이 디지털 포지셔너를 거쳐 공압 액추에이터를 구동한다.",
    )
    assert scoped_grade["topic_id"] == TOPIC_ID
    assert len(scoped_grade["requirements"]) == 5

    natural_grade = grade_deterministically(
        question_text="4-20 mA HART DCS 시대의 공압 제어에서 공압 신호와 공압 액추에이터를 구분해 비교 설명하시오.",
        answer_text="3-15 psig 신호가 줄었어도 공압 액추에이터 구동은 유지된다.",
    )
    assert natural_grade["topic_id"] == TOPIC_ID


@pytest.mark.parametrize(
    "non_spoiler_question",
    [
        "공압식 전송신호가 대부분 4~20mA 전자식으로 대체되었음에도 현재까지 공압 기술이 완전히 사라지지 않는 이유를 설명하시오.",
        "공압식 전송신호가 대부분 4~20mA 전자식으로 대체, 현재까지 공압 기술이 완전히 사라지지 않는 이유",
    ],
)
def test_non_spoiler_exam_question_routes_with_seven_anchor_contract(
    non_spoiler_question: str,
) -> None:
    grade = grade_deterministically(
        question_text=non_spoiler_question,
        answer_text="제어 신호와 구동 에너지를 분리하면 공압 구동이 유지된다.",
    )
    assert grade["topic_id"] == TOPIC_ID
    assert set(_status_map(grade)) == {
        "psa_01_signal_vs_actuation_energy_separation",
        "psa_02_dcs_hart_positioner_hybrid_loop",
        "psa_03_spring_return_stored_energy_failsafe",
        "psa_04_pneumatic_thrust_force_balance_limits",
        "psa_05_hazardous_area_protection_non_exclusivity",
        "psa_06_brownfield_modernization_and_utility_tradeoffs",
        "psa_07_electric_fail_to_position_and_holistic_selection",
    }


@pytest.mark.parametrize(
    "nearby_question,expected_topic_id",
    [
        (
            "4–20 mA command부터 I/P, positioner, actuator와 travel feedback까지 signal chain을 설명하시오.",
            "control_valve_positioner_ip_converter_booster_accessories_calibration",
        ),
        (
            "공압식 전송신호 3~15 psi의 I/P 변환기 교정 방법을 설명하시오.",
            "control_valve_positioner_ip_converter_booster_accessories_calibration",
        ),
        (
            "제어밸브의 유체 불평형력과 유효 압력면적을 설명하시오.",
            "control_valve_fluid_forces_unbalance_friction_actuator_sizing_fail_safe",
        ),
        (
            "Sliding-stem valve와 rotary valve의 구조, 장단점과 적용 조건을 비교하시오.",
            "control_valve_types_globe_rotary_body_actuator_selection",
        ),
        (
            "4–20 mA 전류루프의 원리와 live zero를 설명하시오.",
            "analog_current_loop_4_20ma_two_wire_active_passive_troubleshooting",
        ),
        (
            "위험장소의 Zone 분류와 EPL을 설명하고 계측기기의 방폭 선정 절차를 제시하시오.",
            "hazardous_area_explosion_protection_intrinsic_safety_equipment_selection",
        ),
        (
            "SIF에서 Final Element의 역할과 구성, subsystem boundary를 설명하시오.",
            "final_control_element_sil_sis_esd_valve_partial_stroke_test",
        ),
        (
            "공기압축기, air receiver, dryer 및 FRL의 기능과 공압 운전 시 고려사항을 설명하시오.",
            "fluid_power_hydraulic_pneumatic_systems_circuit_principles_selection",
        ),
        (
            "공정제어 시스템에서 PLC와 DCS의 차이를 설명하고, 공정 자동화에서 DCS가 널리 사용되는 이유를 설명하시오.",
            "dcs_plc_process_automation_distributed_control",
        ),
    ],
)
def test_nearby_topic_routing_remains_isolated(
    nearby_question: str,
    expected_topic_id: str,
) -> None:
    grade = grade_deterministically(
        question_text=nearby_question,
        answer_text="각 계장 설계 기준과 원리를 구분해 설명한다.",
    )
    assert grade["topic_id"] == expected_topic_id


def test_complete_answer_satisfies_all_eight_anchors() -> None:
    answer = (
        "1. 정보·명령 신호와 구동 에너지의 분리\n"
        "계장 루프에서 정보·명령 신호(3–15 psig, 4–20 mA, HART)와 구동 에너지(계기용 공기, 전동기 전원)는 분리해야 한다. "
        "신호의 중심은 3–15 psig에서 4–20 mA·디지털 통신으로 이동했으나 공압 액추에이터는 계속 사용되며, "
        "3–15 psig 공압 신호가 모든 현장에서 완전히 사라진 것은 아니다.\n"
        "2. 4–20 mA·HART·DCS 하이브리드 루프 구조\n"
        "DCS 아날로그 출력(4–20 mA, HART)은 디지털 밸브 포지셔너(I/P 변환 기능 내장 가능)로 전달되고, "
        "계기용 공기가 포지셔너·공압 릴레이를 거쳐 액추에이터 챔버를 구동한다. "
        "HART 진단은 현장기기뿐 아니라 DCS 입력 모듈·통신 경로·호스트/AMS의 지원과 설정이 있어야 활용 가능하다.\n"
        "3. 스프링 리턴 Fail-safe와 고장 사건 구분\n"
        "스프링 리턴 공압 액추에이터는 공기 상실 시 공기압이 아니라 스프링에 저장된 기계에너지로 설계된 Fail Position(Fail-Open/Close)으로 이동한다. "
        "신호 단절, 전원 상실, 공기 상실, 챔버 누설, 솔레노이드 탈전은 서로 다른 사건이며 복동형은 리시버·축압기·lock-up 회로 구성에 따라 동작이 달라진다.\n"
        "4. 공압 추력과 순 가용 추력 검토\n"
        "기본 공압력 Fair ≈ Pgauge × Aeffective로 다이어프램·피스톤 유효면적에 압력을 가해 큰 추력을 얻으나, "
        "실제 순 가용 추력은 스프링 반력, 패킹·기계 마찰, 공급압력 저하, 유체력·시트 하중을 반영해 제조사 힘-스트로크 곡선과 비교해야 한다.\n"
        "5. 방폭의 비독점성과 전기 부속품 방폭 검토\n"
        "공압 액추에이터 본체가 스파크 구동원이 아니지만 위험지역 전기기기도 인증 보호방식(본질안전 Intrinsic Safety는 저전력 보호방식 중 하나)으로 적용 가능하며, "
        "공압 계통도 포지셔너·솔레노이드·리미트 스위치의 방폭 적합성을 별도 확인해야 한다.\n"
        "6. Brownfield 개조와 공기 유틸리티 한계\n"
        "Brownfield에서는 기존 밸브·공압 배관을 유지한 채 DCS 출력과 디지털 포지셔너를 단계적 개조할 수 있으나, "
        "계기용 공기는 무한하거나 무고장 유틸리티가 아니므로 공급 용량·품질·누설·동결·부식·소음·에너지 비용을 함께 평가한다.\n"
        "7. 전동식 fail-to-position 대안 및 종합 선정 기준\n"
        "전동 액추에이터도 배터리·커패시터·스프링·전기유압식 저장 에너지를 통해 전원 상실 시 fail-to-position 구현이 가능하므로, "
        "요구 추력·토크, 스트로크 시간, 동작 빈도, fail 위치, 유틸리티, 방폭 인증, 유지보수 및 생애주기 비용으로 선정한다.\n"
        "8. SIS/ESD 및 SIL 검증 경계\n"
        "스프링 리턴 구조만으로 SIS/ESD 안전기능이나 SIL 달성이 입증되는 것은 아니며, 공정 위험 분석과 별도 안전 설계 기준에 따라 솔레노이드·공압 회로·고장 모드를 검증해야 한다.\n"
    )
    grade = grade_deterministically(question_text=FULL_QUESTION, answer_text=answer)
    assert grade["topic_id"] == TOPIC_ID
    assert _status_map(grade) == {
        "psa_01_signal_vs_actuation_energy_separation": "SATISFIED",
        "psa_02_dcs_hart_positioner_hybrid_loop": "SATISFIED",
        "psa_03_spring_return_stored_energy_failsafe": "SATISFIED",
        "psa_04_pneumatic_thrust_force_balance_limits": "SATISFIED",
        "psa_05_hazardous_area_protection_non_exclusivity": "SATISFIED",
        "psa_06_brownfield_modernization_and_utility_tradeoffs": "SATISFIED",
        "psa_07_electric_fail_to_position_and_holistic_selection": "SATISFIED",
        "psa_08_sis_esd_sil_verification_boundary": "SATISFIED",
    }


@pytest.mark.parametrize(
    "claim,expected_anchor",
    [
        ("3–15 psig 공압 신호는 모든 현장에서 완전히 사라졌다.", "psa_01_signal_vs_actuation_energy_separation"),
        ("HART 기기를 달기만 하면 모든 진단이 자동으로 DCS에 표시된다.", "psa_02_dcs_hart_positioner_hybrid_loop"),
        ("디지털 밸브 포지셔너를 써도 별도 외장 I/P 변환기가 항상 필수이다.", "psa_02_dcs_hart_positioner_hybrid_loop"),
        ("공기 상실 시에도 공기압으로 Fail-safe 밸브가 이동한다.", "psa_03_spring_return_stored_energy_failsafe"),
        ("스프링 리턴이면 모든 고장 사건에서 항상 동일 Fail Position으로 간다.", "psa_03_spring_return_stored_energy_failsafe"),
        ("공압 액추에이터는 항상 추력이 더 세다.", "psa_04_pneumatic_thrust_force_balance_limits"),
        ("위험지역에서는 공압만 쓸 수 있고 전동식은 사용할 수 없다.", "psa_05_hazardous_area_protection_non_exclusivity"),
        ("공압 액추에이터를 쓰면 포지셔너나 솔레노이드의 방폭 검토가 불필요하다.", "psa_05_hazardous_area_protection_non_exclusivity"),
        ("전동 액추에이터는 Fail-safe 구현이 불가능하고 공압만 가능하다.", "psa_07_electric_fail_to_position_and_holistic_selection"),
        ("스프링 리턴 구조만으로 SIS와 SIL 달성이 자동으로 보장된다.", "psa_08_sis_esd_sil_verification_boundary"),
    ],
)
def test_psa_misconceptions_marked_wrong_with_spans(
    claim: str,
    expected_anchor: str,
) -> None:
    grade = grade_deterministically(question_text=FULL_QUESTION, answer_text=claim)
    assert grade["topic_id"] == TOPIC_ID
    statuses = _status_map(grade)
    assert statuses[expected_anchor] == "WRONG"
    row = next(r for r in grade["requirements"] if r["requirement_id"] == expected_anchor)
    assert row["source_span"] is not None


def test_quoted_or_negated_misconceptions_are_not_marked_wrong() -> None:
    answer = (
        "'3–15 psig 공압 신호는 모든 현장에서 완전히 사라졌다'는 잘못된 표현이며, "
        "정보·명령 신호와 구동 에너지를 분리하면 4–20 mA로 이동했어도 공압 액추에이터는 계속 쓰인다.\n"
        "'전동 액추에이터는 Fail-safe가 불가능하다'는 오개념으로, 배터리·커패시터·전기유압식 저장 에너지로 "
        "fail-to-position을 구현하므로 추력·토크, 스트로크 시간, 유틸리티와 생애주기 비용을 비교 선정한다.\n"
        "'스프링 리턴 구조만으로 SIL 달성이 보장된다'고 볼 수 없으며, 위험 분석과 안전 설계 기준으로 솔레노이드와 공압 회로를 별도 검증해야 한다."
    )
    grade = grade_deterministically(question_text=FULL_QUESTION, answer_text=answer)
    statuses = _status_map(grade)
    assert statuses["psa_01_signal_vs_actuation_energy_separation"] == "SATISFIED"
    assert statuses["psa_07_electric_fail_to_position_and_holistic_selection"] == "SATISFIED"
    assert statuses["psa_08_sis_esd_sil_verification_boundary"] == "SATISFIED"


def test_korean_paraphrase_recall_and_non_bleed_isolation() -> None:
    paraphrase = (
        "1. 신호와 구동원 구분\n"
        "제어 명령 신호와 밸브 구동 에너지는 별개이므로 4–20 mA 디지털 신호가 주류가 된 뒤에도 공압 액추에이터는 현장에 남아 있다.\n"
        "2. 기존 설비 개조와 공기 공급 한계\n"
        "기존 플랜트의 밸브와 공압 배관을 유지한 채 디지털 포지셔너만 단계적 개조할 수 있으나, 계기용 공기도 누설·동결·부식과 에너지 비용을 점검해야 한다.\n"
    )
    grade = grade_deterministically(question_text=FULL_QUESTION, answer_text=paraphrase)
    by_id = {row["requirement_id"]: row for row in grade["requirements"]}
    assert by_id["psa_01_signal_vs_actuation_energy_separation"]["status"] == "SATISFIED"
    assert by_id["psa_06_brownfield_modernization_and_utility_tradeoffs"]["status"] == "SATISFIED"
    assert by_id["psa_03_spring_return_stored_energy_failsafe"]["status"] == "MISSING"
    assert by_id["psa_05_hazardous_area_protection_non_exclusivity"]["status"] == "MISSING"
    assert by_id["psa_08_sis_esd_sil_verification_boundary"]["status"] == "MISSING"
    assert not by_id["psa_01_signal_vs_actuation_energy_separation"]["evidence_text"].startswith("1. ")
    for row in grade["requirements"]:
        if row["status"] != "MISSING":
            assert row["source_span"] is not None
            assert row["evidence_text"].strip()
