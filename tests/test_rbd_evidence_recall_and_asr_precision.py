"""Regression and synthetic precision tests for RBD · Component Importance · Redundancy Design.

Covers:
- Sanitized regression fixtures reproducing Case A & Case B evidence/ASR patterns
- 4-level Evidence Depth separation (NONE / MENTION / EXPLAIN / APPLY / JUSTIFY)
- ASR candidate extraction with raw text preservation and decision auditing
- Parent-child requirement decomposition without duplicate total-score deduction
- All 7 synthetic test cases from Section 6 of the improvement specification
- Existing scoring policy, ceiling, D/E guardrails, and 5-section before/after reporting
"""

from __future__ import annotations

import json
import pytest

from grading.evidence.asr_term_normalizer import extract_asr_normalization_candidates
from grading.qualitative.de_shadow import _prompt as build_de_prompt
from grading.scoring.deterministic_primary_grader import grade_deterministically
from grading.scoring.structured_grade_report import format_structured_grade_report
from grading.scoring.telegram_formatter import format_result

TOPIC_ID = "reliability_block_diagram_importance_analysis_redundancy_design"
TARGET_QUESTION = (
    "신뢰도 평가를 위한 신뢰성 블럭도 작성 절차. 부품 중요도 분석 결과 중복 설계 적용 방안"
)

# Sanitized regression fixtures reproducing the documented expressions and ASR
# patterns from Section 2 without containing private user submissions.
CASE_A_REGRESSION_ANSWER = (
    "1. 신뢰성 블럭도 작성\n"
    "- 직렬·병렬 구조\n"
    "- FTA 참고\n"
    "2. 중복설계\n"
    "- Voting System\n"
    "- 1oo2 및 2oo3\n"
    "- 위험 고장과 안전 고장\n"
    "- CCF 고려\n"
)

CASE_B_REGRESSION_ANSWER = (
    "1. 신뢰성 블럭도\n"
    "- 직렬·병렬 구조\n"
    "2. 부품 분석\n"
    "- 저신뢰도 부품\n"
    "- 비용과 백업 부품\n"
    "3. 중복 석계\n"
    "- Redundancy\n"
    "- kout of n\n"
    "- CCF\n"
)


def _row_map(grade: dict) -> dict[str, dict]:
    return {row["requirement_id"]: row for row in grade["requirements"]}


def _breakdown_map(grade: dict) -> dict[str, float]:
    return {row["layer_id"]: float(row["score"]) for row in grade["breakdown"]}


def test_case_a_regression_recalls_evidence_without_overgrading_mentions() -> None:
    grade = grade_deterministically(
        question_text=TARGET_QUESTION,
        answer_text=CASE_A_REGRESSION_ANSWER,
        qualitative_de_mode="off",
    )
    rows = _row_map(grade)
    bd = _breakdown_map(grade)

    assert grade["topic_id"] == TOPIC_ID
    assert grade["asr_normalization_candidates"]["raw_text_preserved"] is True
    asr_cands = grade["asr_normalization_candidates"]["candidates"]
    assert any(
        c["raw_text"] == "신뢰성 블럭도"
        and c["normalized_candidate"] == "신뢰성 블록도"
        and c["decision"] == "accepted"
        for c in asr_cands
    )

    # Every recorded source_span indexes directly into the original unmutated answer text.
    for row in grade["requirements"]:
        span = row.get("source_span")
        if span is not None:
            assert row["evidence_text"] == CASE_A_REGRESSION_ANSWER[span["start"]:span["end"]]

    # Recalled expressions: rir_01 (직렬·병렬), rir_02 (FTA), rir_06 (Voting/1oo2/2oo3), rir_07 (CCF)
    assert rows["rir_01_rbd_success_logic_and_construction_procedure"]["status"] == "PARTIAL"
    assert rows["rir_01_rbd_success_logic_and_construction_procedure"]["evidence_level"] == "MENTION"
    assert rows["rir_02_rbd_vs_fta_fmea_role_and_direction"]["status"] == "PARTIAL"
    assert rows["rir_02_rbd_vs_fta_fmea_role_and_direction"]["evidence_level"] == "MENTION"
    assert rows["rir_06_evidence_based_redundancy_and_voting_selection"]["status"] == "PARTIAL"
    assert rows["rir_06_evidence_based_redundancy_and_voting_selection"]["evidence_level"] == "MENTION"
    assert rows["rir_07_redundancy_limits_ccf_and_verification_boundary"]["status"] == "PARTIAL"
    assert rows["rir_07_redundancy_limits_ccf_and_verification_boundary"]["evidence_level"] == "MENTION"

    # Genuinely absent requirements remain MISSING (안전/위험 고장은 rir_03 오탐 금지).
    assert rows["rir_03_function_mode_cause_effect_separation"]["status"] == "MISSING"
    assert rows["rir_04_component_importance_measures_and_metrics"]["status"] == "MISSING"
    assert rows["rir_05_improvement_priority_holistic_criteria"]["status"] == "MISSING"

    # Mention-only expressions must never receive SATISFIED or unsupported D/E credit.
    assert grade["requirement_summary"]["SATISFIED"] == 0
    assert grade["requirement_summary"]["WRONG"] == 0
    assert grade["evidence_recall_diagnostic"]["code"] == "OK"
    assert bd["D"] == 0.0
    assert bd["E"] == 0.0
    assert grade["deterministic_score"]["no_satisfied_nonfatal_ceiling_applied"] is True
    assert grade["total_score"] <= 11.0
    assert grade["verdict"] == "FAIL"


def test_case_b_regression_recalls_asr_and_cost_low_reliability_without_overgrading() -> None:
    grade = grade_deterministically(
        question_text=TARGET_QUESTION,
        answer_text=CASE_B_REGRESSION_ANSWER,
        qualitative_de_mode="off",
    )
    rows = _row_map(grade)
    bd = _breakdown_map(grade)
    asr_cands = grade["asr_normalization_candidates"]["candidates"]

    assert grade["topic_id"] == TOPIC_ID
    assert grade["asr_normalization_candidates"]["raw_text_preserved"] is True
    assert {
        (c["raw_text"], c["normalized_candidate"], c["decision"])
        for c in asr_cands
    } >= {
        ("신뢰성 블럭도", "신뢰성 블록도", "accepted"),
        ("중복 석계", "중복설계", "accepted"),
        ("kout of n", "k-out-of-n", "accepted"),
    }
    for cand in asr_cands:
        span = cand["source_span"]
        assert cand["raw_text"] == CASE_B_REGRESSION_ANSWER[span["start"]:span["end"]]
        assert cand["reason"]
        assert cand["used_in_scoring"] is True
        assert cand["scoring_evidence"]

    assert rows["rir_01_rbd_success_logic_and_construction_procedure"]["status"] == "PARTIAL"
    assert rows["rir_01_rbd_success_logic_and_construction_procedure"]["evidence_level"] == "MENTION"
    assert rows["rir_04_component_importance_measures_and_metrics"]["status"] == "PARTIAL"
    assert rows["rir_04_component_importance_measures_and_metrics"]["evidence_level"] == "MENTION"
    assert rows["rir_05_improvement_priority_holistic_criteria"]["status"] == "PARTIAL"
    assert rows["rir_05_improvement_priority_holistic_criteria"]["evidence_level"] == "MENTION"
    assert rows["rir_06_evidence_based_redundancy_and_voting_selection"]["status"] == "PARTIAL"
    assert rows["rir_06_evidence_based_redundancy_and_voting_selection"]["evidence_level"] == "MENTION"
    assert rows["rir_07_redundancy_limits_ccf_and_verification_boundary"]["status"] == "PARTIAL"
    assert rows["rir_07_redundancy_limits_ccf_and_verification_boundary"]["evidence_level"] == "MENTION"

    assert rows["rir_02_rbd_vs_fta_fmea_role_and_direction"]["status"] == "MISSING"
    assert rows["rir_03_function_mode_cause_effect_separation"]["status"] == "MISSING"

    assert grade["requirement_summary"]["SATISFIED"] == 0
    assert grade["requirement_summary"]["WRONG"] == 0
    assert grade["evidence_recall_diagnostic"]["code"] == "OK"
    assert bd["D"] == 0.0
    assert bd["E"] == 0.0
    assert grade["deterministic_score"]["no_satisfied_nonfatal_ceiling_applied"] is True
    assert grade["total_score"] <= 11.0
    assert grade["verdict"] == "FAIL"


def test_synthetic_01_term_listing_only_mention() -> None:
    """Section 6 #1: 용어만 나열한 답안 -> Mention만 인정, SATISFIED 0, D/E 0."""
    answer = (
        "RBD, 직렬, 병렬, Voting System, 1oo2, 2oo3, FTA, FMEA, "
        "Birnbaum, Criticality, 개선 우선순위, 중복설계, CCF, Proof Test"
    )
    grade = grade_deterministically(
        question_text=TARGET_QUESTION,
        answer_text=answer,
        qualitative_de_mode="off",
    )
    rows = _row_map(grade)
    bd = _breakdown_map(grade)

    assert grade["requirement_summary"]["SATISFIED"] == 0
    assert rows["rir_01_rbd_success_logic_and_construction_procedure"]["evidence_level"] == "MENTION"
    assert rows["rir_04_component_importance_measures_and_metrics"]["evidence_level"] == "MENTION"
    assert rows["rir_06_evidence_based_redundancy_and_voting_selection"]["evidence_level"] == "MENTION"
    assert rows["rir_07_redundancy_limits_ccf_and_verification_boundary"]["evidence_level"] == "MENTION"
    assert bd["D"] == 0.0
    assert bd["E"] == 0.0
    assert grade["total_score"] <= 11.0
    assert grade["verdict"] == "FAIL"


def test_synthetic_02_accurate_concept_explanation_recognized() -> None:
    """Section 6 #2 & Section 3.5: 정확한 개념 설명 -> Explain 인정, 단순 언급('1oo2 적용')과 구분."""
    mention_only = grade_deterministically(
        question_text=TARGET_QUESTION,
        answer_text="1oo2 적용",
        qualitative_de_mode="off",
    )
    assert _row_map(mention_only)["rir_06_evidence_based_redundancy_and_voting_selection"]["evidence_level"] == "MENTION"

    answer = (
        "RBD(신뢰성 블록도)는 시스템이 기능을 수행하기 위한 성공 경로(Success Path)를 블록으로 연결하는 성공 논리 모델이다.\n"
        "1oo2 병렬 구조에서는 두 경로 중 하나가 기능을 수행하면 시스템 기능이 유지된다.\n"
        "부품 중요도 분석은 개별 부품 고장이 시스템 신뢰도에 미치는 민감도와 기여도를 평가한다.\n"
        "공통원인고장(CCF)은 공통 전원이나 환경 요인 등 공통 원인에 의한 동시 고장이 발생하여 중복 효과가 제한되는 현상이다."
    )
    grade = grade_deterministically(
        question_text=TARGET_QUESTION,
        answer_text=answer,
        qualitative_de_mode="off",
    )
    rows = _row_map(grade)

    assert rows["rir_01_rbd_success_logic_and_construction_procedure"]["evidence_level"] == "EXPLAIN"
    assert rows["rir_04_component_importance_measures_and_metrics"]["evidence_level"] == "EXPLAIN"
    assert rows["rir_06_evidence_based_redundancy_and_voting_selection"]["evidence_level"] == "EXPLAIN"
    assert rows["rir_07_redundancy_limits_ccf_and_verification_boundary"]["evidence_level"] == "EXPLAIN"
    assert grade["requirement_summary"]["SATISFIED"] == 0


def test_synthetic_03_importance_linked_to_redundancy_target_apply() -> None:
    """Section 6 #3: 중요도 분석 결과를 중복 대상 선정에 연결한 답안 -> Apply 인정."""
    answer = (
        "1. RBD 및 중요도 분석 적용\n"
        "중요도 분석 결과 직렬 단일고장점(SPOF)인 PLC 해당 구성품이 시스템 신뢰도에 미치는 영향이 크므로 중복 대상에 선정했다.\n"
        "2. 중복 PLC 설계 및 독립성 확보\n"
        "선정된 중복 PLC의 전원·신호 경로 분리를 적용하여 공통원인고장(CCF) 영향을 줄이고 가용도를 확보한다."
    )
    grade = grade_deterministically(
        question_text=TARGET_QUESTION,
        answer_text=answer,
        qualitative_de_mode="off",
    )
    rows = _row_map(grade)

    assert rows["rir_04_component_importance_measures_and_metrics"]["evidence_level"] == "APPLY"
    assert rows["rir_06_evidence_based_redundancy_and_voting_selection"]["evidence_level"] == "APPLY"
    assert rows["rir_07_redundancy_limits_ccf_and_verification_boundary"]["evidence_level"] == "APPLY"
    assert rows["rir_06_evidence_based_redundancy_and_voting_selection"]["status"] == "PARTIAL"


def test_synthetic_04_ccf_and_verification_evidence_justify_and_score_ordering() -> None:
    """Section 6 #4: CCF와 검증 근거까지 제시한 답안 -> Justify/SATISFIED 인정 및 점수 계층 정렬."""
    justify_answer = (
        "1. RBD 작성절차 및 기법 구분\n"
        "RBD(신뢰성 블록도)는 성공 경로(Success Path)를 블록으로 연결하는 성공 논리 모델이다. "
        "작성 절차는 ① 시스템 경계·요구 기능·운전조건 및 성공 기준 정의, ② 독립 기능 블록 분할, "
        "③ 직렬·병렬·k-out-of-n 성공 경로 연결, ④ 독립성·수리·CCF 가정을 반영한 신뢰도 계산(R_s=∏R_i, R_p=1-∏(1-R_i)) 및 모델 검증 순으로 수행한다.\n"
        "FMEA는 '무엇이 고장날 수 있는가?'의 귀납적(Bottom-Up) 분석이고, FTA는 '왜 시스템 실패가 발생하는가?'의 Top Event 기반 AND/OR 게이트 연역적(Top-Down) 실패 논리이며, "
        "RBD는 성공 논리, 중요도 분석은 우선 개선 부품 선정 기법이다.\n"
        "2. 계층 분리 및 부품 중요도 분석\n"
        "계측 루프에서 기능(압력 측정·전송)과 4–20 mA 신호 형식을 구분하고, 고장 형태(출력 고정·드리프트), 원인(도압관 막힘), 국부 영향(오지시), 시스템 영향(압축기 트립)을 분리한다.\n"
        "부품 중요도 분석은 Birnbaum·Criticality·Fussell-Vesely·RAW/RRW 지표와 최소절단집합(Cut Set)을 활용하며, 직렬계와 달리 병렬·복합 구조에서는 직렬 단일고장점(SPOF)의 중요도가 더 크다.\n"
        "3. 개선 우선순위 및 근거 기반 중복설계\n"
        "개선 우선순위는 RBD 구조, 고장 영향 심각도, 중요도 지표, CCF 취약성, 비용·유지보수 조건을 종합 비교해 결정한다.\n"
        "중요도 분석 근거(왜)로 취약 PLC를 중복 대상으로 선정(무엇을)하고, 능동 병렬·대기 중복(Standby)·1oo2/2oo2/2oo3 Voting 중 안전성(위험고장 억제)과 가용성(불필요 트립 Spurious Trip 억제) 상충(Trade-off)을 비교해 선정한다.\n"
        "4. 중복설계 한계 및 종합 검증\n"
        "따라서 중복설계는 공통원인고장(CCF)과 절체 스위치·보팅 로직 SPOF로 효과가 제한되므로 물리적 분리·독립 전원·다양성(Diversity)으로 CCF를 저감하고, "
        "진단 커버리지(DC)·정기 기능시험(Proof Test)·정비 조건 및 고장 이력 피드백을 통해 중복 효과를 검증한다."
    )
    just_grade = grade_deterministically(
        question_text=TARGET_QUESTION,
        answer_text=justify_answer,
        qualitative_de_mode="off",
    )
    rows = _row_map(just_grade)
    bd = _breakdown_map(just_grade)

    for aid, row in rows.items():
        assert row["status"] == "SATISFIED", aid
        assert row["evidence_level"] == "JUSTIFY", aid
        assert row["technical_correctness"] == "CORRECT", aid

    assert bd["D"] > 0.0
    assert bd["E"] > 0.0
    assert just_grade["official_pass_met"] is True
    assert just_grade["total_score"] >= 15.0

    # Verify strict ordering: Mention-only < Apply < Justify
    mention_grade = grade_deterministically(
        question_text=TARGET_QUESTION,
        answer_text="RBD, 직렬, 병렬, Voting, 1oo2, 2oo3, 중요도, 우선순위, CCF",
        qualitative_de_mode="off",
    )
    apply_grade = grade_deterministically(
        question_text=TARGET_QUESTION,
        answer_text=(
            "중요도 분석 결과 직렬 SPOF인 PLC가 시스템 신뢰도에 미치는 영향이 크므로 중복 대상에 선정했다. "
            "중복 PLC의 전원·신호 경로 분리를 적용해 CCF를 저감한다."
        ),
        qualitative_de_mode="off",
    )
    assert mention_grade["total_score"] <= apply_grade["total_score"] < just_grade["total_score"]


@pytest.mark.parametrize(
    "wrong_comparison",
    [
        "1oo2가 2oo3보다 불필요 트립이 더 적고 항상 최선이다.",
        "1oo2는 2oo3보다 가용성이 더 높으므로 모든 경우에 유리하다.",
        "2oo3은 1oo2보다 비용이 더 저렴하고 구조가 더 단순하다.",
        "1oo2는 2개 모두 동작해야 트립이 발생한다.",
        "2oo3은 1개만 동작해도 트립이 발생한다.",
    ],
)
def test_synthetic_05_wrong_1oo2_vs_2oo3_comparison_detected_and_penalized(
    wrong_comparison: str,
) -> None:
    """Section 6 #5 & Section 3.5: 1oo2/2oo3 잘못 비교 시 개념 탐지와 별개로 기술적 오류 감점."""
    grade = grade_deterministically(
        question_text=TARGET_QUESTION,
        answer_text=wrong_comparison,
        qualitative_de_mode="off",
    )
    row = _row_map(grade)["rir_06_evidence_based_redundancy_and_voting_selection"]
    bd = _breakdown_map(grade)

    assert row["concept_detected"] is True
    assert row["technical_correctness"] == "INCORRECT"
    assert row["status"] == "WRONG"
    assert row["source_span"] is not None
    assert bd["C"] < 8.0
    assert grade["pass_evidence_eligible"] if "pass_evidence_eligible" in grade else not grade["official_pass_met"]
    assert grade["official_pass_met"] is False


def test_synthetic_05b_conditional_1oo2_vs_2oo3_comparison_not_wrong() -> None:
    """Section 3.5: 1oo2와 2oo3 중 어느 방식이 항상 우수하다고 단정하지 않고 조건별 판단 시 WRONG 금지."""
    answer = (
        "1oo2와 2oo3 중 어느 방식이 항상 우수하다고 단정할 수 없으며, "
        "평가하는 기능 성공·실패 기준과 운전 요구(안전측 동작 대 불필요 트립 허용도)에 따라 판단한다."
    )
    grade = grade_deterministically(
        question_text=TARGET_QUESTION,
        answer_text=answer,
        qualitative_de_mode="off",
    )
    row = _row_map(grade)["rir_06_evidence_based_redundancy_and_voting_selection"]
    assert row["status"] != "WRONG"
    assert row["technical_correctness"] != "INCORRECT"


def test_synthetic_06_no_relevant_terms_remains_missing() -> None:
    """Section 6 #6: 관련 용어가 전혀 없는 답안 -> MISSING 유지, D/E 0."""
    answer = "계장 설비의 외관 도장과 배관 보온재 두께를 점검하여 현장 미관을 개선한다."
    grade = grade_deterministically(
        question_text=TARGET_QUESTION,
        answer_text=answer,
        qualitative_de_mode="off",
    )
    bd = _breakdown_map(grade)

    for row in grade["requirements"]:
        assert row["status"] == "MISSING"
        assert row["evidence_level"] == "NONE"
    assert grade["requirement_summary"]["MISSING"] == 7
    assert grade["requirement_summary"]["PARTIAL"] == 0
    assert grade["requirement_summary"]["SATISFIED"] == 0
    assert bd["B"] == 0.0
    assert bd["C"] == 0.0
    assert bd["D"] == 0.0
    assert bd["E"] == 0.0


def test_synthetic_07_asr_errors_preserve_raw_and_validate_candidates() -> None:
    """Section 6 #7 & Section 3.3: 원문 보존, 정규화 후보 신뢰도/채택·기각·보류 기록, 단독 과대평가 방지."""
    asr_answer = (
        "신뢰성 블럭도는 직렬과 병렬로 구성한다.\n"
        "2003년 설비 점검 이후 중복 석계에서 kout of n 구조와 1002 보팅을 검토했다.\n"
    )
    grade = grade_deterministically(
        question_text=TARGET_QUESTION,
        answer_text=asr_answer,
        qualitative_de_mode="off",
    )
    audit = grade["asr_normalization_candidates"]
    cands = audit["candidates"]

    assert audit["raw_text_preserved"] is True
    for cand in cands:
        sp = cand["source_span"]
        assert cand["raw_text"] == asr_answer[sp["start"]:sp["end"]]
        assert 0.0 <= cand["confidence"] <= 1.0
        assert cand["reason"]

    # Non-voting year expression "2003년" -> rejected, never used in scoring.
    year_cand = next(c for c in cands if c["raw_text"] == "2003")
    assert year_cand["decision"] == "rejected"
    assert year_cand["used_in_scoring"] is False

    # Contextual ASR candidates accepted, but capped at MENTION/PARTIAL (never SATISFIED).
    accepted_pairs = {
        (c["raw_text"], c["normalized_candidate"])
        for c in cands
        if c["decision"] == "accepted"
    }
    assert ("신뢰성 블럭도", "신뢰성 블록도") in accepted_pairs
    assert ("중복 석계", "중복설계") in accepted_pairs
    assert ("kout of n", "k-out-of-n") in accepted_pairs
    assert ("1002", "1oo2") in accepted_pairs

    rows = _row_map(grade)
    assert rows["rir_06_evidence_based_redundancy_and_voting_selection"]["status"] == "PARTIAL"
    assert rows["rir_06_evidence_based_redundancy_and_voting_selection"]["evidence_level"] == "MENTION"
    assert grade["requirement_summary"]["SATISFIED"] == 0

    # Isolated uncertain numeric/ASR expressions without domain context stay HELD and unused.
    isolated_audit = extract_asr_normalization_candidates(
        "1002를 확인했고 석계 내용을 적었다.",
        topic_id=None,
    )
    isolated_cands = isolated_audit["candidates"]
    assert all(c["decision"] == "held" and c["used_in_scoring"] is False for c in isolated_cands)

    # Held/rejected numeric expressions alone must NOT promote rir_06 from MISSING to PARTIAL.
    held_only_grade = grade_deterministically(
        question_text=TARGET_QUESTION,
        answer_text="2003년 설비 점검 시 1002를 확인하였다.",
        qualitative_de_mode="off",
    )
    assert _row_map(held_only_grade)["rir_06_evidence_based_redundancy_and_voting_selection"]["status"] == "MISSING"


def test_cross_section_recall_and_no_duplicate_subrequirement_deduction() -> None:
    """Section 3.2 & 3.4: 다른 항목 위치 근거 회수 + 하위 증거 분해가 총점 중복 감점을 유발하지 않음."""
    cross_section_answer = (
        "1. 개요\n"
        "신뢰성 블록도(RBD)는 성공 경로를 표현하는 모델이다.\n"
        "2. 결론 및 비고\n"
        "공통 원인에 의한 동시 고장(CCF)이 발생하면 중복 효과가 제한된다.\n"
        "부품 고장이 시스템 신뢰도에 미치는 영향을 평가하기 위해 Birnbaum 중요도를 사용한다.\n"
    )
    grade = grade_deterministically(
        question_text=TARGET_QUESTION,
        answer_text=cross_section_answer,
        qualitative_de_mode="off",
    )
    rows = _row_map(grade)

    assert rows["rir_04_component_importance_measures_and_metrics"]["status"] == "PARTIAL"
    assert rows["rir_07_redundancy_limits_ccf_and_verification_boundary"]["status"] == "PARTIAL"
    # Sub-evidence items are exposed on parent requirements without duplicating scoring groups.
    assert len(rows["rir_01_rbd_success_logic_and_construction_procedure"]["sub_evidence"]) == 3
    assert len(rows["rir_04_component_importance_measures_and_metrics"]["sub_evidence"]) == 2
    assert len(rows["rir_06_evidence_based_redundancy_and_voting_selection"]["sub_evidence"]) == 2
    assert len(rows["rir_07_redundancy_limits_ccf_and_verification_boundary"]["sub_evidence"]) == 2
    assert grade["deterministic_score"]["scoring_group_count"] == 7


def test_structured_report_records_before_after_score_change_and_asr_audit() -> None:
    """Section 4: 점수 변경 시 변경 전·후 근거와 이유 및 원문·ASR 후보 기록."""
    previous_grade = {
        "total_score": 7.0,
        "max_score": 25.0,
        "verdict": "FAIL",
        "breakdown": [
            {"item": "A_structure", "score": 2.0, "max_score": 3.0},
            {"item": "B_requirement_completeness", "score": 0.44, "max_score": 6.0},
            {"item": "C_fact_correctness", "score": 4.0, "max_score": 8.0},
            {"item": "D_engineering_judgment", "score": 0.44, "max_score": 6.0},
            {"item": "E_linkage", "score": 0.0, "max_score": 2.0},
        ],
    }
    updated_grade = grade_deterministically(
        question_text=TARGET_QUESTION,
        answer_text=CASE_B_REGRESSION_ANSWER,
        qualitative_de_mode="off",
    )
    report = format_structured_grade_report(
        updated_grade,
        question_text=TARGET_QUESTION,
        answer_text=CASE_B_REGRESSION_ANSWER,
        previous_grade=previous_grade,
        change_reason="음성인식 후보 검증 및 MENTION 수준 회수 반영(단, 설명·적용 부족으로 PARTIAL 상한 유지)",
    )
    assert "중복 석계" in report
    assert "kout of n" in report
    assert "수준: MENTION" in report
    assert "변경 전후 총점: 7.00/25" in report
    assert "변경 근거:" in report


IMPORTANCE_IMPROVEMENT_QUESTION = (
    "계장 시스템 신뢰도 향상을 위한 부품 중요도 분석 필요성, 분석 결과를 활용 신뢰도 개선 방안"
)

SANITIZED_KNOWLEDGE_CENTRIC_WEAK_LINK_ANSWER = (
    "1. 부품 신뢰도 중요도 분석\n"
    "- 필요성: 계장 시스템의 신뢰도 향상 및 경제적·정량적 관점에서 시스템의 weak link를 찾기 위함\n"
    "- RBD로 구조함수를 찾고 직렬과 병렬로 표현하여 시스템의 신뢰도를 결정하는 부품을 찾는다\n"
    "2. 신뢰성 개선 방안\n"
    "- Weak Link 보안: 신뢰도 높은 부품은 예산증가 필요, 시간 경과에 따라 백업 필요\n"
    "- Redundancy 설계: x00 구조를 선정해 이중화·상중화로 전환하고 hot/cold 대기 구조를 고려해 신뢰도 항상 기대\n"
    "- CCF 구조 회피: 같은 원인으로 Shot down 회피, 전원 이중화, Rmg bus 구성, 다양한 물리 법칙 센서 적용\n"
    "- 유지 관리: 숨겨진 고장 관리를 위해 PST, #proof Test, CBM, TBM 시행 및 통신 센서로 Self dragonize 필요\n"
    "3. 결론\n"
    "- 신뢰성은 bath tube 곡선으로 움직이므로 초기 점검 후 노후 부품 조기 교체 및 maker 제공 데이터 관리가 필요하다\n"
)


def test_importance_improvement_question_excludes_unasked_fmea_fta_and_adds_rir08_rir09() -> None:
    """부품 중요도·개선방안 문항에서는 미요구 FMEA/FTA·계층(rir_02/03)을 제외하고 rir_08/09를 포함한다."""
    grade = grade_deterministically(
        question_text=IMPORTANCE_IMPROVEMENT_QUESTION,
        answer_text="부품 중요도 분석으로 취약점을 찾고 중복설계를 적용한다.",
        qualitative_de_mode="off",
    )
    rows = _row_map(grade)
    assert set(rows) == {
        "rir_04_component_importance_measures_and_metrics",
        "rir_05_improvement_priority_holistic_criteria",
        "rir_06_evidence_based_redundancy_and_voting_selection",
        "rir_07_redundancy_limits_ccf_and_verification_boundary",
        "rir_08_question_alignment",
        "rir_09_analysis_to_action_linkage",
    }
    assert set(grade.get("excluded_unrequested_anchors") or []) == {
        "rir_01_rbd_success_logic_and_construction_procedure",
        "rir_02_rbd_vs_fta_fmea_role_and_direction",
        "rir_03_function_mode_cause_effect_separation",
    }


def test_sanitized_knowledge_centric_weak_link_answer_deducts_for_real_gaps_not_fmea_fta() -> None:
    """지식 나열형 Weak Link 답안: FMEA/FTA 감점 제거, 중요도 지표·의사결정 연결 부족과 주변 지식 편향을 정확히 지적."""
    grade = grade_deterministically(
        question_text=IMPORTANCE_IMPROVEMENT_QUESTION,
        answer_text=SANITIZED_KNOWLEDGE_CENTRIC_WEAK_LINK_ANSWER,
        qualitative_de_mode="off",
    )
    rows = _row_map(grade)

    assert "rir_02_rbd_vs_fta_fmea_role_and_direction" not in rows
    assert "rir_03_function_mode_cause_effect_separation" not in rows

    assert rows["rir_04_component_importance_measures_and_metrics"]["status"] == "PARTIAL"
    assert rows["rir_04_component_importance_measures_and_metrics"]["evidence_level"] == "EXPLAIN"
    assert rows["rir_05_improvement_priority_holistic_criteria"]["status"] == "PARTIAL"
    assert rows["rir_05_improvement_priority_holistic_criteria"]["evidence_level"] == "MENTION"
    assert rows["rir_06_evidence_based_redundancy_and_voting_selection"]["status"] == "PARTIAL"
    assert rows["rir_06_evidence_based_redundancy_and_voting_selection"]["evidence_level"] == "MENTION"
    assert rows["rir_07_redundancy_limits_ccf_and_verification_boundary"]["status"] == "PARTIAL"
    assert rows["rir_07_redundancy_limits_ccf_and_verification_boundary"]["evidence_level"] == "APPLY"

    assert rows["rir_08_question_alignment"]["status"] == "PARTIAL"
    assert rows["rir_08_question_alignment"]["alignment_metrics"]["knowledge_centric_drift"] is True
    assert rows["rir_08_question_alignment"]["alignment_metrics"]["peripheral_volume_ratio"] > 0.30
    assert rows["rir_09_analysis_to_action_linkage"]["status"] == "MISSING"

    assert grade["evidence_recall_diagnostic"]["code"] == "OK"
    assert grade["requirement_summary"]["SATISFIED"] == 0
    assert grade["total_score"] <= 11.0
    assert grade["verdict"] == "FAIL"

    ocr_pairs = {
        (c["raw_text"], c["normalized_candidate"], c["decision"])
        for c in grade["asr_normalization_candidates"]["candidates"]
    }
    assert ("x00", "k-out-of-n", "accepted") in ocr_pairs
    assert ("상중화", "삼중화", "accepted") in ocr_pairs
    assert ("Shot down", "shutdown", "accepted") in ocr_pairs
    assert ("Rmg bus", "ring bus", "accepted") in ocr_pairs
    assert ("Self dragonize", "self diagnosis", "accepted") in ocr_pairs
    assert ("Weak Link 보안", "weak link 보완", "accepted") in ocr_pairs
    assert ("신뢰도 항상", "신뢰도 향상", "accepted") in ocr_pairs


def test_strong_question_aligned_importance_to_action_answer_passes_without_fmea_fta() -> None:
    """문항 요구에 직접 집중하고 분석→의사결정→개선 연결을 갖춘 답안은 FMEA/FTA 없이도 고득점 통과한다."""
    strong_answer = (
        "1. 부품 중요도 분석의 필요성과 정량 지표\n"
        "부품 중요도 분석은 한정된 비용으로 시스템 신뢰도를 극대화하기 위해 각 부품 고장이 시스템 신뢰도에 미치는 민감도와 기여도를 정량 평가하는 데 필요성이 있다.\n"
        "Birnbaum 중요도(I_B), Criticality 중요도(I_CR), Fussell-Vesely 중요도(I_FV), RAW/RRW 및 최소절단집합(Cut Set) 분석을 통해 직렬계와 병렬·복합 구조의 단일고장점(SPOF) 차이를 평가한다.\n"
        "2. 분석 결과 기반 개선 우선순위 의사결정\n"
        "개선 우선순위는 단일 신뢰도 수치만이 아니라 RBD 직렬·병렬 구조, 고장 영향 심각도(안전·설비정지), 중요도 지표, CCF 취약성, 비용 및 유지보수 조건을 종합 비교해 결정한다.\n"
        "3. 근거 기반 중복설계·Voting 선정 및 CCF 검증\n"
        "중요도 분석 결과 직렬 단일고장점(SPOF)인 PLC의 시스템 신뢰도 영향이 가장 크므로 중복 대상으로 선정하고, 능동 병렬·대기 중복(Standby)·1oo2/2oo2/2oo3 Voting의 안전성(위험고장 억제)과 가용성(불필요 트립 Spurious Trip 억제) 상충(Trade-off)을 운전 요구에 맞춰 선정한다.\n"
        "아울러 중복설계는 공통원인고장(CCF)과 절체 스위치·보팅 로직 SPOF로 효과가 제한되므로 물리적 분리·독립 전원·다양성(Diversity)으로 CCF를 저감하고 진단 커버리지·정기 기능시험(Proof Test)·운영 고장 이력 피드백으로 중복 효과를 검증한다.\n"
    )
    grade = grade_deterministically(
        question_text=IMPORTANCE_IMPROVEMENT_QUESTION,
        answer_text=strong_answer,
        qualitative_de_mode="off",
    )
    rows = _row_map(grade)
    for req_id, row in rows.items():
        assert row["status"] == "SATISFIED", (req_id, row)
    assert grade["official_pass_met"] is True
    assert grade["total_score"] >= 15.0


def test_structured_report_shows_excluded_anchors_and_question_alignment_summary() -> None:
    grade = grade_deterministically(
        question_text=IMPORTANCE_IMPROVEMENT_QUESTION,
        answer_text=SANITIZED_KNOWLEDGE_CENTRIC_WEAK_LINK_ANSWER,
        qualitative_de_mode="off",
    )
    report = format_structured_grade_report(
        grade,
        question_text=IMPORTANCE_IMPROVEMENT_QUESTION,
        answer_text=SANITIZED_KNOWLEDGE_CENTRIC_WEAK_LINK_ANSWER,
    )
    assert "감점 제외" in report
    assert "RIR-08" in report
    assert "RIR-09" in report
    assert "[문제 대응도 진단]" in report


def test_general_pe_level_answer_without_specific_plc_example_satisfies_all_requirements() -> None:
    """특정 설비 예시(PLC 등)나 임의 가정 없이 일반 기술사 수준의 중요부품(Weak Link) 선정·개선 논리만으로 전 항목 SATISFIED."""
    general_pe_answer = (
        "1. 부품 중요도 분석의 필요성 및 방법\n"
        "부품 중요도 분석은 한정된 비용으로 시스템 신뢰도를 향상시키기 위해 부품 고장이 시스템 신뢰도에 미치는 영향과 민감도를 정량 평가하는 데 필요성이 있다.\n"
        "정량 지표로는 Birnbaum 중요도(I_B), Criticality 중요도(I_CR), Fussell-Vesely 중요도(I_FV), RAW/RRW 및 최소절단집합(Cut Set)을 활용하며, 직렬 구조와 병렬·복합 구조의 단일고장점(SPOF) 차이를 비교 분석한다.\n"
        "2. 분석 결과를 활용한 개선 우선순위 및 중요부품 선정\n"
        "개선 우선순위는 고장 영향 심각도, RBD 직렬·병렬 구조, 정량 중요도 지표, CCF 취약성, 비용·유지보수 조건을 종합 비교해 결정한다.\n"
        "부품 중요도 분석을 통하여 시스템 신뢰도에 큰 영향을 미치는 중요부품(Weak Link)을 선정한다.\n"
        "3. 선정된 중요부품 기반 신뢰도 개선방안 및 CCF 검증\n"
        "선정된 중요부품에 대하여 중복설계, 고신뢰도 부품 적용, 예방보전 등을 수행한다.\n"
        "중복설계 시에는 능동 병렬·대기 중복(Standby)·1oo2/2oo2/2oo3 Voting 중 안전성(위험고장 억제)과 가용성(불필요 트립 Spurious Trip 억제) 상충(Trade-off)을 운전 요구에 맞춰 선정한다.\n"
        "또한 공통원인고장(CCF)과 절체부 SPOF 한계를 고려해 물리적 분리·독립 전원·다양성(Diversity)을 적용하고, 진단 커버리지·정기 기능시험(Proof Test)·운영 이력 피드백으로 중복 효과를 검증한다.\n"
    )
    assert "PLC" not in general_pe_answer and "plc" not in general_pe_answer.casefold()
    grade = grade_deterministically(
        question_text=IMPORTANCE_IMPROVEMENT_QUESTION,
        answer_text=general_pe_answer,
        qualitative_de_mode="off",
    )
    rows = _row_map(grade)
    for req_id, row in rows.items():
        assert row["status"] == "SATISFIED", (req_id, row)
    assert grade["technical_precision_findings"] == []
    assert grade["official_pass_met"] is True
    assert grade["total_score"] >= 15.0


def test_concise_general_pe_linkage_phrase_earns_apply_without_equipment_example() -> None:
    """간결한 기술사 일반 표현('중요부품(Weak Link) 선정 → 중복설계·고신뢰도 부품·예방보전')만으로 APPLY 연결 인정."""
    concise_answer = (
        "부품 중요도 분석을 통하여 시스템 신뢰도에 큰 영향을 미치는 중요부품(Weak Link)을 선정한다.\n"
        "선정된 중요부품에 대하여 중복설계, 고신뢰도 부품 적용, 예방보전 등을 수행한다."
    )
    grade = grade_deterministically(
        question_text=IMPORTANCE_IMPROVEMENT_QUESTION,
        answer_text=concise_answer,
        qualitative_de_mode="off",
    )
    rows = _row_map(grade)
    assert rows["rir_04_component_importance_measures_and_metrics"]["status"] == "PARTIAL"
    assert rows["rir_04_component_importance_measures_and_metrics"]["evidence_level"] == "EXPLAIN"
    assert rows["rir_06_evidence_based_redundancy_and_voting_selection"]["status"] == "PARTIAL"
    assert rows["rir_06_evidence_based_redundancy_and_voting_selection"]["evidence_level"] == "APPLY"
    assert rows["rir_09_analysis_to_action_linkage"]["status"] == "PARTIAL"
    assert rows["rir_09_analysis_to_action_linkage"]["evidence_level"] == "APPLY"
    assert "result_utilization_priority" in rows["rir_08_question_alignment"]["alignment_metrics"]["covered_demands"]


def test_structure_function_reliability_confusion_and_series_direction_detected() -> None:
    """구조함수-고장확률 혼동 및 직렬 고장률 방향 혼동 검출(부정/교정 문장 제외) 및 리포트 표기 확인."""
    confused_answer = (
        "구조함수를 찾음 시스템이 고장날 확률을 함수로 표현한다.\n"
        "고장율이 낮은 부품이 시스템이 가장 신뢰도를 결정한다."
    )
    grade = grade_deterministically(
        question_text=IMPORTANCE_IMPROVEMENT_QUESTION,
        answer_text=confused_answer,
        qualitative_de_mode="off",
    )
    findings = grade["technical_precision_findings"]
    codes = {row["code"]: row for row in findings}
    assert "structure_function_reliability_confusion" in codes
    assert "series_failure_rate_direction_confusion" in codes
    for row in findings:
        sp = row["source_span"]
        assert row["evidence_text"] == confused_answer[sp["start"]:sp["end"]]
        assert row["score_effect"] == "none"

    report = format_structured_grade_report(
        grade,
        question_text=IMPORTANCE_IMPROVEMENT_QUESTION,
        answer_text=confused_answer,
    )
    assert "Reliability / 구조함수 혼동" in report
    assert "직렬계 고장률-신뢰도 방향 혼동" in report

    corrected_answer = (
        "구조함수는 고장날 확률이 아니라 각 구성품의 정상/고장 상태(0/1)로 시스템 상태를 나타내는 이진 논리 함수이다.\n"
        "직렬 구조에서는 고장률이 낮은 부품이 아니라 고장률이 가장 높은 부품이 시스템 신뢰도를 결정한다고 볼 수 있다."
    )
    clean_grade = grade_deterministically(
        question_text=IMPORTANCE_IMPROVEMENT_QUESTION,
        answer_text=corrected_answer,
        qualitative_de_mode="off",
    )
    assert clean_grade["technical_precision_findings"] == []


def test_telegram_formatter_renders_rbd_alignment_linkage_and_four_category_deductions() -> None:
    """P1-1 & P1-2: 텔레그램 기본 출력에 문항 제외·키워드 대응·분석→판단→행동·4분류 감점 표시(비RBD 무영향)."""
    answer = (
        SANITIZED_KNOWLEDGE_CENTRIC_WEAK_LINK_ANSWER
        + "\n구조함수는 시스템이 고장날 확률을 함수로 표현한다."
    )
    grade = grade_deterministically(
        question_text=IMPORTANCE_IMPROVEMENT_QUESTION,
        answer_text=answer,
        qualitative_de_mode="off",
    )
    rendered = format_result(grade)
    assert "문항 비관련 제외(감점 제외):" in rendered
    assert "[문제 vs 답안 키워드 대응]" in rendered
    assert "[분석→판단→행동 구조]" in rendered
    assert "[기술 정확성 점검]" in rendered
    assert "[감점 사유 4분류]" in rendered
    assert "(1) 사실관계 오류:" in rendered
    assert "(3) 논리 전개 부족:" in rendered
    assert "(4) 기술사 관점·문제 중심성 부족:" in rendered

    # Non-RBD minimal deterministic grade remains untouched without RBD-specific diagnostic blocks.
    non_rbd_grade = {
        "total_score": 16.0,
        "max_score": 25.0,
        "score_range": "15.5~16.5",
        "confidence": "high",
        "summary": "테스트 요약",
        "grading_engine": "deterministic_primary",
        "requirement_summary": {"SATISFIED": 3, "PARTIAL": 1, "WRONG": 0, "MISSING": 0, "UNRESOLVED": 0},
        "requirements": [],
    }
    non_rbd_rendered = format_result(non_rbd_grade)
    assert "[문제 vs 답안 키워드 대응]" not in non_rbd_rendered
    assert "[분석→판단→행동 구조]" not in non_rbd_rendered
    assert "[감점 사유 4분류]" not in non_rbd_rendered


def test_structured_report_renders_four_category_deduction_summary() -> None:
    """P1-2: 5섹션 리포트 ③ 섹션에 감점 사유 4분류 요약 포함."""
    grade = grade_deterministically(
        question_text=IMPORTANCE_IMPROVEMENT_QUESTION,
        answer_text=SANITIZED_KNOWLEDGE_CENTRIC_WEAK_LINK_ANSWER,
        qualitative_de_mode="off",
    )
    report = format_structured_grade_report(
        grade,
        question_text=IMPORTANCE_IMPROVEMENT_QUESTION,
        answer_text=SANITIZED_KNOWLEDGE_CENTRIC_WEAK_LINK_ANSWER,
    )
    assert "### 감점 사유 4분류 요약" in report
    assert "(4) 기술사 관점·문제 중심성 부족:" in report


def test_qualitative_de_prompt_includes_analysis_judgment_action_and_no_forced_example() -> None:
    """P1-3: Argon D/E 프롬프트에 '분석 → 판단 → 행동' 평가와 미요구 설비 예시 비강제 지침 포함."""
    raw = build_de_prompt(
        IMPORTANCE_IMPROVEMENT_QUESTION,
        "부품 중요도 분석으로 중요부품을 선정하고 중복설계를 적용한다.",
        {
            "score_breakdown": {
                "A_structure": 2.0,
                "B_requirement_completeness": 2.0,
                "C_fact_correctness": 4.0,
            },
            "requirements": [],
        },
        {"topic_ids": [TOPIC_ID], "verified_facts": []},
    )
    instruction = json.loads(raw)["instruction"]
    assert "분석 → 판단 → 행동" in instruction
    assert "특정 설비 예시" in instruction
