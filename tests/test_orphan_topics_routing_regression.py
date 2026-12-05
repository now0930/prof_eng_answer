"""Routing regression tests for orphan-routed topic packs."""
from grading.routing.deterministic_topic_router import route_question_topics
import pytest

@pytest.mark.parametrize(
    "question,expected_topic_id",
    [
        ("MEMS 빗살 구동 정전 구동기에 대하여 설명하시오.", "mems_comb_drive_electrostatic_actuator"),
        ("센서 선형화와 전달함수 근사에 대하여 설명하시오.", "sensor_linearization_transfer_function_approximation"),
        ("센서 정적 및 동적 성능 특성에 대하여 설명하시오.", "sensor_static_dynamic_performance_characteristics"),
        ("계측 반복성과 재현성에 대하여 설명하시오.", "measurement_repeatability_reproducibility"),
    ],
)
def test_orphan_topics_routing(question: str, expected_topic_id: str) -> None:
    routed = route_question_topics(question)
    assert routed.get("status") == "ROUTED"
    assert routed.get("primary_topic_id") == expected_topic_id
