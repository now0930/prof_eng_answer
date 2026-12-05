from grading.routing.deterministic_topic_router import route_question_topics

TARGET_TOPIC = "fieldbus_serial_reliability_diagnostics"


def test_korean_fieldbus_question_routes_deterministically():
    question = "산업용 필드버스 통신 원리, 통신 신뢰성에 영향을 미치는 요인, 장애 진단 방법"
    routed = route_question_topics(question)
    assert routed["status"] == "ROUTED"
    assert routed["primary_topic_id"] == TARGET_TOPIC
    assert TARGET_TOPIC in routed["topic_ids"]


def test_fieldbus_can_rs485_conflation_blocks_passing_decision():
    from grading.evidence.logic_check_evaluator import attach_logic_check_to_grade
    from grading.scoring.deterministic_primary_grader import grade_deterministically
    from grading.scoring.final_grading_decision import build_final_grading_decision
    question = "산업용 필드버스 통신 원리, 통신 신뢰성에 영향을 미치는 요인, 장애 진단 방법"
    answer = (
        "1. 배경\n"
        "2) Field bus ① CAN 통신에 기반한 RS-485 등 통신 ② DeviceNet, Profibus-DP\n"
        "2. 본론\n"
        "1) 통신 원리 ① 동기/비동기 통신 ② 우선순위에 따른 bus 제어(Dominant / Recessive)\n"
        "2) 신뢰성 인자 ① 종단 저항 미설치, 케이블 포설 시 전원 케이블 미고려\n"
        "3) 장애 진단 ① 실드는 한쪽에만 접지, 종단 전압 확인"
    )

    grade = grade_deterministically(
        question_text=question,
        answer_text=answer,
        qualitative_de_mode="off",
    )
    grade["logic_check_topic_id"] = TARGET_TOPIC
    grade = attach_logic_check_to_grade(grade, answer_text=answer)

    logic_eval = grade.get("logic_check_evaluation") or {}
    finding_ids = [
        item.get("id")
        for item in logic_eval.get("findings", [])
        if isinstance(item, dict)
    ]
    assert logic_eval.get("fatal_error_detected") is True
    assert "fb_fatal_can_rs485_conflation" in finding_ids

    decision = build_final_grading_decision(grade)
    assert decision.fatal_or_core_error is True
    assert decision.passing_score_allowed is False
    assert decision.official_pass_met is False


def _fieldbus_flow_bank():
    import json
    from pathlib import Path

    checks = {
        "topic_id": TARGET_TOPIC,
        "enabled": True,
        "topic_aliases": ["필드버스"],
        "score_policy": {"score_effect": "pass_gate", "direct_score_application": False, "diagnostic_only": False},
        "answer_flow": {
            "schema_version": "answer_flow.v1",
            "score_effect": "pass_gate",
            "stages": [
                {"id": "principle", "required": True, "evidence_groups": [["차동"], ["RS\\s*-?485", "CAN"], ["중재|폴링"]]},
                {"id": "reliability_causes", "required": True, "evidence_groups": [["종단\\s*저항", "반사|임피던스"], ["실드", "접지"], ["케이블", "길이|이격"]]},
                {"id": "field_diagnosis", "required": True, "evidence_groups": [["에러율|오류율|CRC|카운터|LED|자가진단|종단\\s*전압|실드\\s*전류|구간\\s*분리|최원단"]]},
            ],
        },
    }
    return {"topic_logic_checks": [checks]}


def test_fieldbus_answer_flow_missing_diagnostic_stage_blocks_pass(tmp_path):
    import json

    from grading.evidence.logic_check_evaluator import attach_logic_check_to_grade
    from grading.scoring.deterministic_primary_grader import grade_deterministically
    from grading.scoring.final_grading_decision import build_final_grading_decision
    question = "산업용 필드버스 통신 원리, 통신 신뢰성에 영향을 미치는 요인, 장애 진단 방법"
    answer = (
        "1. 장애 진단 및 조치\n"
        "RS-485는 차동 신호를 사용하고 CAN과 구분되며, 프로토콜에 따라 중재나 폴링을 쓴다. "
        "종단 저항이 맞지 않으면 임피던스 부정합으로 신호가 반사되고 오류가 증가한다. "
        "실드 접지와 케이블 길이, 전원선 이격도 신뢰성에 영향을 준다."
    )
    grade = grade_deterministically(
        question_text=question,
        answer_text=answer,
        qualitative_de_mode="off",
    )
    grade["logic_check_topic_id"] = TARGET_TOPIC
    bank_path = tmp_path / "logic_checks.json"
    bank_path.write_text(json.dumps(_fieldbus_flow_bank()), encoding="utf-8")
    from unittest.mock import patch
    with patch("grading.evidence.logic_check_evaluator.DEFAULT_BANK", bank_path), patch(
        "grading.evidence.logic_llm_verifier.verify_logic_with_llm",
        return_value={"fatal_error_detected": False, "findings": []},
    ):
        grade = attach_logic_check_to_grade(grade, answer_text=answer)

    flow = grade["logic_check_evaluation"]["answer_flow_evaluation"]
    assert flow["status"] == "incomplete"
    assert flow["missing_required_stages"] == ["field_diagnosis"]
    assert any(item.get("id") == "answer_flow_required_stage_missing" for item in grade["logic_check_evaluation"]["findings"])
    assert grade["question_flow_blocked"] is True
    decision = build_final_grading_decision(grade)
    assert decision.passing_score_allowed is False
    assert decision.official_pass_met is False


def test_fieldbus_answer_flow_uses_meaning_and_keeps_order_advisory(tmp_path):
    import json

    from grading.evidence.logic_check_evaluator import attach_logic_check_to_grade
    from grading.scoring.deterministic_primary_grader import grade_deterministically
    from grading.scoring.final_grading_decision import build_final_grading_decision

    question = "산업용 필드버스 통신 원리, 통신 신뢰성에 영향을 미치는 요인, 장애 진단 방법"
    answer = (
        "가) 현장 점검은 노드 LED와 CRC 에러율을 확인하고 최원단 전압 및 실드 전류를 재서 불량 구간을 분리한다. "
        "나) 설치 시 실드 접지를 확인하고 트렁크 길이와 전원선 이격을 관리하며 종단저항 부정합에 의한 반사를 예방한다. "
        "다) 통신은 차동 신호를 쓰며 RS-485와 CAN은 별도 규격이고 프로토콜별로 중재, 폴링 또는 토큰 방식이 다르다."
    )
    grade = grade_deterministically(
        question_text=question,
        answer_text=answer,
        qualitative_de_mode="off",
    )
    grade["logic_check_topic_id"] = TARGET_TOPIC
    bank_path = tmp_path / "logic_checks.json"
    bank_path.write_text(json.dumps(_fieldbus_flow_bank()), encoding="utf-8")
    from unittest.mock import patch
    with patch("grading.evidence.logic_check_evaluator.DEFAULT_BANK", bank_path), patch(
        "grading.evidence.logic_llm_verifier.verify_logic_with_llm",
        return_value={"fatal_error_detected": False, "findings": []},
    ):
        grade = attach_logic_check_to_grade(grade, answer_text=answer)

    flow = grade["logic_check_evaluation"]["answer_flow_evaluation"]
    assert flow["status"] == "complete"
    assert flow["order_reversal_detected"] is True
    assert flow["order_effect"] == "diagnostic_only"
    assert any(item.get("id") == "answer_flow_order_reversal_diagnostic" for item in grade["logic_check_evaluation"]["findings"])
    assert grade.get("question_flow_blocked") is not True
    assert build_final_grading_decision(grade).passing_score_allowed is True
