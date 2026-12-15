from __future__ import annotations

import sys
from pathlib import Path

WT = Path(__file__).resolve().parents[1]
if str(WT) not in sys.path:
    sys.path.insert(0, str(WT))

from grading.evidence.cavitation_flashing_anchor_policy import CAVITATION_FLASHING_TOPIC_ID
from grading.evidence.fact_anchor_evidence_adapter import evaluate_fact_anchor_requirements
from grading.evidence.hazop_lopa_sis_anchor_policy import (
    HAZOP_LOPA_TOPIC_ID,
    evaluate_hazop_lopa_sis_evidence,
)
from grading.routing.deterministic_topic_router import route_question_topics
from grading.scoring.grade_submission_normalizer import normalize_grade_submission


def test_ocr_assistant_preamble_stripped_before_boundary_and_routing() -> None:
    raw_scan = (
        "업로드하신 스캔 문서의 손글씨 내용을 순서와 문맥에 맞춰 정리한 텍스트입니다.\n\n"
        "문제 액체용 제어 밸브에서 발생하는 캐비테이션과 플래싱의 발생 원리와 차이점을 설명하시오.\n"
        "1. 서론\n"
        "압력 강하에 의해 기포가 발생할 수 있다."
    )
    norm = normalize_grade_submission(raw_scan)
    assert norm["question_answer_boundary"]["question_answer_separated"] is True
    assert norm["question_text"].startswith("문제 액체용 제어 밸브")
    assert "업로드하신" not in norm["normalized_text"]
    assert "ocr_preamble_removed" in norm["events"]
    route = route_question_topics(norm["question_text"])
    assert route["status"] == "ROUTED"
    assert route["topic_ids"] == [CAVITATION_FLASHING_TOPIC_ID]

    ordinary = "문제: 캐비테이션 원리를 설명하시오.\n1. 서론\n스캔 점검이 아닌 공정 운전 사례다."
    norm_ordinary = normalize_grade_submission(ordinary)
    assert "ocr_preamble_removed" not in norm_ordinary["events"]
    assert norm_ordinary["question_text"] == "캐비테이션 원리를 설명하시오."


def test_cavitation_p2_gt_pv_and_p1_pv_p2_collapse_phrasing() -> None:
    question = "제어밸브의 캐비테이션과 플래싱 발생 원리 및 차이점을 설명하시오."
    answer = (
        "1. 발생 원리\n"
        "캐비테이션은 P₁ → Pv → P₂로 이동 시 P₂ > Pv 조건에서 기포 발생 후 터짐이 발생한다.\n"
        "국부 압력 Pvc가 증기압 이하로 저하될 때 기포가 형성된다."
    )
    ev = evaluate_fact_anchor_requirements(
        topic_ids=[CAVITATION_FLASHING_TOPIC_ID],
        question_text=question,
        answer_text=answer,
    )
    rows = {r["requirement_id"]: r["status"] for r in ev["requirements"]}
    assert rows["cavitation_classification"] == "SATISFIED"


def test_hazop_lopa_unicode_table_and_korean_subsystem_evidence() -> None:
    question = (
        "과압 위험이 존재하는 화학 플랜트에서 기존 보호장치로 부족해 SIS 도입을 검토한다. "
        "(1) 요구 SIL 결정 과정 (2) 이를 만족하는 SIS 아키텍처 구성"
    )
    answer = (
        "1. 배경\n"
        "기존 보호시스템만으로는 불충분하므로 독립보호계층(IPL)으로 SIS를 설치해 위험을 감소한다.\n"
        "SIS는 입력(센서) + 제어기(로직솔버) + 출력(최종제어요소)으로 구성되며 Safe State를 보장한다.\n"
        "2. 요구 SIL 결정\n"
        "HAZOP으로 과압 시나리오 원인과 피해 수준을 도출하고 ALARP 원칙에 따라 허용 위험 목표와 SIL을 결정한다.\n"
        "| 1 | 10⁻⁶ < P < 10⁻⁵ | 10⁻² < P < 10⁻¹ |\n"
        "| 2 | 10⁻⁷ < P < 10⁻⁶ | 10⁻³ < P < 10⁻² |\n"
        "고빈도 위험 발생 확률은 PFH, 저빈도 위험 발생 확률은 PFDavg를 적용한다.\n"
        "검증 및 유지관리를 위해 proof test 점검주기와 bypass 관리 절차를 문서화한다."
    )
    ev = evaluate_fact_anchor_requirements(
        topic_ids=[HAZOP_LOPA_TOPIC_ID],
        question_text=question,
        answer_text=answer,
    )
    rows = {r["requirement_id"]: r["status"] for r in ev["requirements"]}
    assert rows["hazop_lopa_sil_band_mapping"] == "SATISFIED"
    assert rows["hazop_lopa_sif_allocation_boundary"] == "SATISFIED"
    assert rows["hazop_lopa_pfdavg_rrf_relation"] == "SATISFIED"
    assert rows["hazop_lopa_lopa_scenario_boundary"] == "SATISFIED"
    assert rows["hazop_lopa_ipl_definition"] == "SATISFIED"
    assert rows["hazop_lopa_srs_handoff"] == "SATISFIED"

    # Sparse / generic text must not be upgraded
    assert evaluate_hazop_lopa_sis_evidence(
        "hazop_lopa_sil_band_mapping", "SIL 등급이 있다.", "MISSING"
    ) is None
    assert evaluate_hazop_lopa_sis_evidence(
        "hazop_lopa_sif_allocation_boundary", "SIS 센서가 중요하다.", "MISSING"
    ) is None
