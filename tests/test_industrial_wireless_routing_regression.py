from grading.routing.deterministic_topic_router import route_question_topics

TARGET_TOPIC = "industrial_wireless_hart_isa100"


def test_industrial_wireless_questions_route_deterministically():
    questions = [
        "산업용 무선 통신(WirelessHART, ISA100.11a)의 신뢰성 확보 원리와 두 표준의 차이를 설명하시오.",
        "플랜트 현장에 산업용 무선 계측망을 도입할 때 RF 사이트 서베이, 배터리 수명주기 관리 및 적용 한계를 설명하시오.",
    ]
    for question in questions:
        routed = route_question_topics(question)
        assert routed["status"] == "ROUTED"
        assert routed["primary_topic_id"] == TARGET_TOPIC
        assert TARGET_TOPIC in routed["topic_ids"]
