"""Synthetic regression tests for dp_transmitter_calibration_circuit_procedure."""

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
TOPIC_ID = "dp_transmitter_calibration_circuit_procedure"
MANIFOLD_TOPIC = "dp_transmitter_manifold_bleed_pressure_test_pulsation_isolation"
PRESSURE_SEL_TOPIC = "pressure_measurement_sensor_bourdon_diaphragm_piezoresistive_dp_selection_error"
OM_TOPIC = "control_system_operations_maintenance_calibration_inspection_spares_kpi"

MAIN_QUESTION = "차압전송기의 교정회로와 교정절차를 설명하시오."
ALL_SIX_ANCHORS = {
    "dpc_01_calibration_purpose_and_lrv_urv_output_mapping",
    "dpc_02_calibration_loop_circuit_and_reference_equipment",
    "dpc_03_pre_calibration_isolation_manifold_and_venting",
    "dpc_04_five_point_upscale_downscale_linearity_hysteresis",
    "dpc_05_zero_span_trim_and_smart_transmitter_distinction",
    "dpc_06_as_found_as_left_records_traceability_and_restoration",
}


def _status_map(grade: dict) -> dict[str, str]:
    return {row["requirement_id"]: row["status"] for row in grade["requirements"]}


def test_dp_calibration_routes_and_binds_six_anchors() -> None:
    route = route_question_topics(MAIN_QUESTION)
    assert route["status"] == "ROUTED"
    assert route["primary_topic_id"] == TOPIC_ID
    assert route["topic_ids"] == [TOPIC_ID]

    grade = grade_deterministically(
        question_text=MAIN_QUESTION,
        answer_text="차압전송기는 기준 압력을 인가하고 4~20mA 출력을 확인하여 zero와 span을 조정한다.",
        qualitative_de_mode="off",
    )
    assert grade["topic_id"] == TOPIC_ID
    assert ALL_SIX_ANCHORS <= set(_status_map(grade))
    assert grade["verdict"] == "FAIL"
    assert 3.0 <= grade["total_score"] <= 8.0


def test_dp_calibration_strong_and_misconception_grades() -> None:
    strong_answer = (
        "1. 교정 목적 및 교정회로 구성\n"
        "차압전송기 교정은 기준 차압 입력에 대해 LRV~URV 범위와 4~20 mA 출력의 선형 대응을 허용오차 이내로 맞추는 절차이다.\n"
        "교정회로는 DC 24V 전원, 250Ω HART 부하저항, 정밀 전류계를 직렬 연결하고 H 포트(고압측)에 압력 교정기(핸드펌프)로 기준압을 인가하며 L 포트(저압측)는 대기 개방한다.\n"
        "2. 안전조치 및 매니폴드 격리\n"
        "교정 전 인터록 바이패스 및 작업허가 후 3-valve 매니폴드 차단밸브를 잠그고 Equalizing(균압) 밸브를 개방해 영압을 확인하며, Vent/Drain으로 잔압·기포를 배출하고 도압관 누설·막힘을 점검한다.\n"
        "3. 5점 교정시험 및 조정\n"
        "0%·25%·50%·75%·100% 5점 기준압을 상승(Upscale) 및 하강(Downscale) 방향으로 인가해 직선성, 히스테리시스, 반복성 및 영점 복귀를 확인한다.\n"
        "Zero 조정으로 LRV 하한 오프셋을, Span 조정으로 URV 상한 기울기를 상호 간섭을 고려해 반복 조정하며, 스마트 전송기는 Sensor Trim, Reranging, D/A Trim을 구분해 적용한다.\n"
        "4. 기록 및 복귀\n"
        "조정 전 As-Found와 조정 후 As-Left 데이터를 기준기 소급성(TUR) 및 OOT 영향평가와 함께 기록한 뒤 매니폴드를 정상 복귀(Equalizing 폐쇄→Block 개방)하여 제어실(DCS) 지시값 일치를 확인한다."
    )
    strong_grade = grade_deterministically(
        question_text=MAIN_QUESTION,
        answer_text=strong_answer,
        qualitative_de_mode="off",
    )
    assert strong_grade["total_score"] >= 17.0
    assert strong_grade["verdict"] in {"PASS", "PRACTICAL_TARGET", "HIGH_SCORE"}
    rows = _status_map(strong_grade)
    assert all(rows[a] == "SATISFIED" for a in ALL_SIX_ANCHORS)
    assert sum(1 for v in rows.values() if v == "WRONG") == 0


@pytest.mark.parametrize(
    "wrong_sentence,target_anchor",
    [
        (
            "Zero는 URV 상한 기울기를 조정하고 Span은 LRV 하한 오프셋만 조정한다.",
            "dpc_05_zero_span_trim_and_smart_transmitter_distinction",
        ),
        (
            "전류계는 전송기와 병렬로 연결하여 전류를 측정하며 HART 통신에 저항은 불필요하다.",
            "dpc_02_calibration_loop_circuit_and_reference_equipment",
        ),
        (
            "상승(Upscale) 방향 1회만 점검하면 히스테리시스까지 완전히 검증된다.",
            "dpc_04_five_point_upscale_downscale_linearity_hysteresis",
        ),
        (
            "인터록 바이패스나 매니폴드 격리·잔압 배출 없이 압력 포트를 분리해도 안전하다.",
            "dpc_03_pre_calibration_isolation_manifold_and_venting",
        ),
    ],
)
def test_dp_calibration_misconceptions_flagged_wrong_unless_negated(
    wrong_sentence: str,
    target_anchor: str,
) -> None:
    bad_grade = grade_deterministically(
        question_text=MAIN_QUESTION,
        answer_text=wrong_sentence,
        qualitative_de_mode="off",
    )
    assert _status_map(bad_grade)[target_anchor] == "WRONG"

    safe = f"오해 예시: '{wrong_sentence}' 라고 볼 수 없다."
    safe_grade = grade_deterministically(
        question_text=MAIN_QUESTION,
        answer_text=safe,
        qualitative_de_mode="off",
    )
    assert _status_map(safe_grade)[target_anchor] != "WRONG"


@pytest.mark.parametrize(
    "question,expected_topic_id",
    [
        (
            "DP transmitter 3-valve manifold의 정상·격리·복귀 조작절차와 안전상 유의점을 설명하시오.",
            MANIFOLD_TOPIC,
        ),
        (
            "Absolute, Gauge, Differential pressure의 차이와 압력계측 시 주의사항을 설명하시오.",
            PRESSURE_SEL_TOPIC,
        ),
        (
            "계측기 검교정 관리계획과 교정주기 결정기준을 설명하시오.",
            OM_TOPIC,
        ),
    ],
)
def test_dp_calibration_preserves_nearby_topic_owners(
    question: str,
    expected_topic_id: str,
) -> None:
    route = route_question_topics(question)
    assert route["status"] == "ROUTED"
    assert route["primary_topic_id"] == expected_topic_id
    assert TOPIC_ID not in route["topic_ids"]


def test_dp_calibration_anchors_have_zero_ontology_alias_collision() -> None:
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
