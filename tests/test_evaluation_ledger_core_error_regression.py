import grading.scoring.evaluation_ledger as el


def _base_grade():
    return {
        "total_score": 18.0,
        "final_total_score": 18.0,
        "max_score": 25.0,
        "question_demand_contract": {
            "question_hash": "hash_core_error_ledger",
            "contract_marker": "QUESTION_DEMAND_CONTRACT_V1",
            "requirements": [
                {
                    "requirement_id": "req_1",
                    "requirement_text": "감쇠비에 따른 응답 특성 설명",
                    "object_text": "감쇠비 응답 특성",
                    "demand_kind": "explain",
                    "is_core": True,
                }
            ],
        },
        "question_type_coverage": {
            "explicit_requirement_coverage": {
                "requirements": [
                    {
                        "requirement_id": "req_1",
                        "requirement_text": "감쇠비에 따른 응답 특성 설명",
                        "status": "correct",
                        "evidence": "감쇠비 응답 특성을 서술함",
                    }
                ]
            }
        },
    }


def test_ledger_marks_linked_logic_core_error_as_incorrect():
    grade = _base_grade()
    grade["logic_check_evaluation"] = {
        "fatal_error_detected": True,
        "mode": "fatal",
        "findings": [
            {
                "finding_id": "INV_CORE_01",
                "classification": "core_error",
                "severity": "core_error",
                "demand_refs": ["req_1"],
                "message": "감쇠비 방향이 반대로 기술됨",
                "correct_rule": "감쇠비 ζ<1에서 진동 응답이 발생한다.",
            }
        ],
    }

    ledger = el.build_canonical_evaluation_ledger(grade)
    assert ledger["summary"]["status_counts"]["incorrect"] == 1
    assert ledger["summary"]["status_counts"]["correct"] == 0
    assert ledger["rows"][0]["status"] == "incorrect"
    assert ledger["rows"][0]["status_owner"] == "verified_defect"
    assert ledger["summary"]["exact_requirement_fulfillment_ratio"] == 0.0


def test_ledger_tracks_unlinked_logic_core_error_as_unresolved():
    grade = _base_grade()
    grade["logic_check_evaluation"] = {
        "fatal_error_detected": True,
        "mode": "fatal",
        "findings": [
            {
                "finding_id": "INV_CORE_UNLINKED",
                "classification": "core_error",
                "severity": "core_error",
                "message": "독립 핵심 오류 검출",
            }
        ],
    }

    ledger = el.build_canonical_evaluation_ledger(grade)
    assert ledger["status"] == "incomplete"
    assert ledger["summary"]["complete_assessment"] is False
    assert ledger["summary"]["unresolved_verified_defect_count"] == 1


def test_ledger_recognizes_contract_defect_with_core_error_severity():
    grade = _base_grade()
    grade["general_evidence_contract"] = {
        "defects": [
            {
                "defect_id": "DEF_CORE_01",
                "requirement_id": "req_1",
                "defect_type": "correctness_error",
                "severity": "core_error",
                "owner_layer": "C",
                "explanation": "핵심 물리 관계 반전",
            }
        ]
    }

    ledger = el.build_canonical_evaluation_ledger(grade)
    assert ledger["summary"]["status_counts"]["incorrect"] == 1
    assert ledger["rows"][0]["status"] == "incorrect"
