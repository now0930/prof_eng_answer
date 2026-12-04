from grading.routing.deterministic_topic_router import route_question_topics

TARGET_TOPIC = "industrial_ethernet_opcua_interoperability"


def test_industrial_ethernet_and_opcua_questions_route_deterministically():
    questions = [
        "산업용 이더넷(PROFINET, EtherNet/IP, EtherCAT)의 실시간 통신 원리와 특징을 비교 설명하시오.",
        "OPC UA의 정보 모델, 보안 구조 및 스마트팩토리 OT/IT 통합에서의 역할 경계를 설명하시오.",
    ]
    for question in questions:
        routed = route_question_topics(question)
        assert routed["status"] == "ROUTED"
        assert routed["primary_topic_id"] == TARGET_TOPIC
        assert TARGET_TOPIC in routed["topic_ids"]
