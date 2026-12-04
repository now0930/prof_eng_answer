from grading.routing.deterministic_topic_router import route_question_topics

TARGET_TOPIC = (
    "industrial_wired_wireless_communication_fieldbus_ethernet_interoperability_selection"
)


def test_korean_fieldbus_question_routes_deterministically():
    question = "산업용 필드버스 통신 원리, 통신 신뢰성에 영향을 미치는 요인, 장애 진단 방법"
    routed = route_question_topics(question)
    assert routed["status"] == "ROUTED"
    assert routed["primary_topic_id"] == TARGET_TOPIC
    assert TARGET_TOPIC in routed["topic_ids"]
