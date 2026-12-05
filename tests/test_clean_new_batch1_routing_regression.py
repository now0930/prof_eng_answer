"""Routing regression tests for CLEAN_NEW batch 1 topic packs."""
import pytest
from grading.routing.deterministic_topic_router import route_question_topics

@pytest.mark.parametrize(
    "question,expected_topic_id",
    [
        ("정류기 전원 인덕턴스와 커뮤테이션 중첩에 대하여 설명하시오.", "rectifier_source_inductance_commutation_overlap"),
        ("전력반도체 스위칭 소자의 특성과 선정 기준에 대하여 설명하시오.", "power_semiconductor_switching_device_characteristics"),
        ("유도전동기의 d-q 좌표변환과 회전좌표계 등가회로에 대하여 설명하시오.", "induction_motor_dq_reference_frame_equivalent_circuit"),
        ("써모파일 비접촉 적외선 온도센서에 대하여 설명하시오.", "thermopile_noncontact_ir_temperature_sensor"),
        ("포토다이오드 광센서 동작 모드에 대하여 설명하시오.", "photodiode_light_sensor_operation_modes"),
        ("GPIB와 SCPI 계측 장비 통신에 대하여 설명하시오.", "gpib_scpi_instrumentation_communication"),
    ],
)
def test_clean_new_batch1_routing(question: str, expected_topic_id: str) -> None:
    routed = route_question_topics(question)
    assert routed.get("status") == "ROUTED"
    assert routed.get("primary_topic_id") == expected_topic_id
