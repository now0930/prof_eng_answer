"""Synthetic regression tests for inverter_motor_drive_harmonics_emi_causes_impacts_mitigation."""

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
TOPIC_ID = "inverter_motor_drive_harmonics_emi_causes_impacts_mitigation"
DEAD_TIME_ID = "process_control_dead_time_causes_impact_compensation"
EXISTING_PE_ID = "power_electronics_converters_motor_drive_control"
EMC_GROUND_ID = "instrumentation_power_grounding_shielding_ups_ground_loop_emc"
VSI_ID = "voltage_source_inverter_half_bridge_three_phase_pwm"

MAIN_QUESTION = "산업용 유도 전동기 인버터 구동 시 발생하는 고조파, 전자파 간섭 발생 원인 및 설비에 미치는 영향, 저감 대책 설명"
ALL_SEVEN_ANCHORS = {
    "imhe_01_harmonic_generation_rectifier_and_pwm_switching",
    "imhe_02_emi_generation_high_dvdt_didt_and_common_mode",
    "imhe_03_coupling_paths_conducted_inductive_capacitive_radiated",
    "imhe_04_motor_and_power_system_impacts",
    "imhe_05_instrumentation_comm_control_malfunction_impacts",
    "imhe_06_source_and_modulation_filter_mitigation",
    "imhe_07_wiring_shielding_grounding_emc_installation_mitigation",
}


def _status_map(grade: dict) -> dict[str, str]:
    return {row["requirement_id"]: row["status"] for row in grade["requirements"]}


def test_exact_question_routes_to_inverter_emi_not_dead_time() -> None:
    route = route_question_topics(MAIN_QUESTION)
    assert route["status"] == "ROUTED"
    assert route["primary_topic_id"] == TOPIC_ID
    assert DEAD_TIME_ID not in route["topic_ids"]


def test_strong_medium_and_shallow_synthetic_answers() -> None:
    strong_answer = (
        "1. 발생 원인\n"
        "입력 6-펄스 다이오드 정류기의 비선형 전류(6k±1: 5차, 7차, 11차)와 출력 구형파/PWM 스위칭 전압(푸리에급수 고차 고조파)에서 고조파가 발생한다.\n"
        "IGBT 고속 스위칭의 높은 dv/dt·di/dt, 기생 LC 공진 링잉, 공통모드 전압(vcm≠0)이 전도성·방사성 EMI를 유발한다.\n"
        "2. 결합경로 및 설비 영향\n"
        "간섭원–결합경로–피해설비 구조에서 전도·유도성(자계)·용량성(전계)·방사성 결합 및 평행 배선 누화(crosstalk)로 전달된다.\n"
        "전동기와 전력계통에는 추가 동손·철손 발열, 토크 리플·진동·소음, 진상 콘덴서 공진, 장거리 케이블 반사파 절연 스트레스, 축전압·베어링 방전전류(EDM) 손상이 나타난다.\n"
        "통신·계장에서는 센서 신호 왜곡, CRC 오류와 재전송 증가로 네트워크 점유율이 상승하고 제어 오동작·불요 트립 급정거가 발생한다.\n"
        "3. 저감 대책\n"
        "SPWM·SVPWM·SHE 변조로 저차 고조파를 줄이고 반송파 주변 고조파에는 입력 AC/DC 리액터, 12펄스/AFE 정류, 능동 고조파 필터(AHF)·EMC 라인 필터·dv/dt 정현파 필터를 공간·비용 조건에 맞춰 적용한다.\n"
        "EMC 적합 기기(EMI/EMS) 선정, 고주파 VFD 노이즈에는 360° 양단 본딩(저주파 ground loop 방지 한쪽 접지와 구분), 트레이 분리·금속 세퍼레이터·90° 직각 교차 및 보호접지(PE) 유지를 준수한다."
    )
    strong = grade_deterministically(
        question_text=MAIN_QUESTION,
        answer_text=strong_answer,
        qualitative_de_mode="off",
    )
    assert strong["topic_id"] == TOPIC_ID
    statuses = _status_map(strong)
    assert ALL_SEVEN_ANCHORS <= set(statuses)
    assert all(statuses[a] == "SATISFIED" for a in ALL_SEVEN_ANCHORS), statuses
    assert sum(1 for v in statuses.values() if v == "WRONG") == 0
    assert strong["verdict"] in {"PASS", "PRACTICAL_TARGET", "HIGH_SCORE"}

    medium_answer = (
        "인버터 스위칭으로 구형파/PWM 고조파가 발생하고 스위칭 중 물리적 스파크로 EMI가 생긴다.\n"
        "평행 배선에서 crosstalk이 발생하고 유선 통신 CRC 오류와 재송신이 늘어나며 오동작으로 급정거한다.\n"
        "SPWM과 LPF 필터를 쓰고 실드 케이블, 트레이 분리 세퍼레이터와 직각 교차를 적용한다."
    )
    medium = grade_deterministically(
        question_text=MAIN_QUESTION,
        answer_text=medium_answer,
        qualitative_de_mode="off",
    )
    assert medium["topic_id"] == TOPIC_ID
    assert medium["total_score"] > 4.5
    assert _status_map(medium)["imhe_02_emi_generation_high_dvdt_didt_and_common_mode"] == "WRONG"

    shallow = grade_deterministically(
        question_text=MAIN_QUESTION,
        answer_text="인버터는 전동기 속도를 바꾼다.",
        qualitative_de_mode="off",
    )
    assert shallow["topic_id"] == TOPIC_ID
    assert shallow["verdict"] == "FAIL"
    assert shallow["total_score"] < 10.0


@pytest.mark.parametrize(
    "wrong_sentence,target_anchor",
    [
        (
            "IGBT 인버터 스위칭 시 물리적 스파크가 발생해 EMI가 생긴다.",
            "imhe_02_emi_generation_high_dvdt_didt_and_common_mode",
        ),
        (
            "모든 고주파 VFD 차폐 케이블은 무조건 한쪽 끝만 접지해야 한다.",
            "imhe_07_wiring_shielding_grounding_emc_installation_mitigation",
        ),
        (
            "케이블 거리가 멀어지면 P=k/P_t^4 공식으로 영향이 줄어든다.",
            "imhe_07_wiring_shielding_grounding_emc_installation_mitigation",
        ),
        (
            "노이즈 제거를 위해 보호접지(PE)를 해제해도 된다.",
            "imhe_07_wiring_shielding_grounding_emc_installation_mitigation",
        ),
        (
            "SPWM을 사용하면 모든 고조파가 완전히 제거된다.",
            "imhe_06_source_and_modulation_filter_mitigation",
        ),
    ],
)
def test_misconceptions_flagged_wrong_unless_quoted_or_negated(
    wrong_sentence: str,
    target_anchor: str,
) -> None:
    bad = grade_deterministically(
        question_text=MAIN_QUESTION,
        answer_text=wrong_sentence,
        qualitative_de_mode="off",
    )
    assert _status_map(bad)[target_anchor] == "WRONG"

    safe = grade_deterministically(
        question_text=MAIN_QUESTION,
        answer_text=f"오해 예시: '{wrong_sentence}' 라고 볼 수 없다.",
        qualitative_de_mode="off",
    )
    assert _status_map(safe)[target_anchor] != "WRONG"


def test_preserves_nearby_existing_owners() -> None:
    cases = [
        (
            "공정제어시스템에서 불감시간(Dead time) 발생 원인, 제어 성능에 미치는 영향, 불감시간이 큰 경우 제어 성능 개선 방향.",
            DEAD_TIME_ID,
        ),
        (
            "전력변환기 및 전동기 구동설비의 고조파, 효율, 열, EMC·보호와 시운전 고려사항을 설명하시오.",
            EXISTING_PE_ID,
        ),
        (
            "VFD·motor 주변 계장 신호의 EMI 원인을 진단하고 개선방안을 제시하시오.",
            EMC_GROUND_ID,
        ),
        (
            "3상 전압원 인버터의 6-스텝 극전압·선간전압 실효값 관계, 공간벡터 PWM(SVPWM)과 선택적 고조파 소거(SHE)의 차이 및 전류제어 방식을 설명하시오.",
            VSI_ID,
        ),
    ]
    for question, expected_owner in cases:
        route = route_question_topics(question)
        assert route["primary_topic_id"] == expected_owner, (question, route)
        assert TOPIC_ID not in route["topic_ids"], (question, route)


def test_zero_ontology_alias_collisions() -> None:
    ont_idx = _ontology_anchor_alias_index()
    concepts = json.loads((ROOT / "grading_ontology/engineering_concepts.json").read_text())
    all_ont = {
        normalize_text(str(alias))
        for row in concepts.get("concepts", [])
        for alias in row.get("aliases", [])
    }
    fa = json.loads((ROOT / "rubrics/topic_packs" / TOPIC_ID / "fact_anchor.json").read_text())
    for anchor in fa["anchors"]:
        for field in ("keywords", "core_terms"):
            for term in anchor.get(field, []):
                key = normalize_text(term)
                assert key not in ont_idx, (anchor["anchor_id"], field, term)
                assert key not in all_ont, (anchor["anchor_id"], field, term)
