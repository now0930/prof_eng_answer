"""Routing regression tests for OVERLAP_WATCH batch 2 topic packs."""
from grading.routing.deterministic_topic_router import route_question_topics
import pytest

@pytest.mark.parametrize(
    "question,expected_topic_id",
    [
        ("PSD 위치감응검출기 원리와 응용에 대하여 설명하시오.", "psd_position_sensitive_detector_principle_applications"),
        ("스마트 MCC 지능형 전동기 제어반 진단에 대하여 설명하시오.", "smart_mcc_intelligent_motor_control_center_diagnostics"),
        ("로봇 매니퓰레이터 자유도와 기구학 작업공간에 대하여 설명하시오.", "robot_manipulator_degrees_of_freedom_kinematics_workspace"),
        ("에너지 하베스팅 변환 방식과 전력 관리에 대하여 설명하시오.", "energy_harvesting_transduction_methods_power_management"),
        ("카메라 라이다 레이다 인지 센서 퓨전에 대하여 설명하시오.", "camera_lidar_radar_perception_sensor_fusion_autonomous"),
        ("RAM 메모리 구조 타이밍과 신뢰성 설계에 대하여 설명하시오.", "ram_memory_architecture_timing_reliability_design"),
    ],
)
def test_overlap_watch_batch2_routing(question: str, expected_topic_id: str) -> None:
    routed = route_question_topics(question)
    assert routed.get("status") == "ROUTED"
    assert routed.get("primary_topic_id") == expected_topic_id
