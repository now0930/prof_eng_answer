from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from grading.scoring.deterministic_primary_grader import grade_deterministically
from grading.scoring.grade_submission_normalizer import normalize_grade_submission


def test_instruction_only_answer_body_requires_manual_review() -> None:
    submission = (
        "온도 측정 시 열전달에 의한 측정오차의 발생 원인과 저감 대책에 대하여 설명하시오.\n"
        "답안 작성 조건:\n"
        "1. 전도, 대류, 복사에 의한 온도 측정오차를 구분하여 설명하시오.\n"
        "2. 담금 깊이 부족과 줄기 전도 오차가 측정값에 미치는 영향을 설명하시오.\n"
        "3. 오차 저감 대책을 설치 개선, 복사 차폐, 단열 관점에서 제시하시오."
    )
    normalized = normalize_grade_submission(submission)
    boundary = normalized["question_answer_boundary"]
    assert boundary["question_answer_separated"] is False
    assert boundary["manual_review_required"] is True
    assert boundary["status"] == "instruction_only_answer_body"
    assert boundary["confidence"] == "low"


def test_instruction_only_body_gets_no_lexical_credit_in_direct_grader() -> None:
    question = "온도 측정 시 열전달에 의한 측정오차의 발생 원인과 저감 대책에 대하여 설명하시오."
    instruction_only_answer = (
        "답안 작성 조건:\n"
        "1. 전도, 대류, 복사에 의한 온도 측정오차를 구분하여 설명하시오.\n"
        "2. 담금 깊이 부족과 줄기 전도 오차가 측정값에 미치는 영향을 설명하시오.\n"
        "3. 보호관, 유속, 설치 위치, 주변 열환경이 오차에 미치는 영향을 설명하시오.\n"
        "4. 오차 저감 대책을 설치 개선, 복사 차폐, 단열, 보정, 교정 관점에서 제시하시오."
    )
    grade = grade_deterministically(
        question_text=question,
        answer_text=instruction_only_answer,
    )
    assert grade["official_pass_met"] is False
    assert grade["verdict"] != "PASS"
    assert all(row["status"] == "MISSING" for row in grade["requirements"])


def test_normal_declarative_answer_remains_separated_and_gradable() -> None:
    submission = (
        "온도 측정 시 열전달에 의한 측정오차의 발생 원인과 저감 대책에 대하여 설명하시오.\n"
        "1. 열전달 오차 원인\n"
        "전도, 대류, 복사에 의한 열교환으로 센서 측정온도는 실제 대상 온도와 차이가 발생한다.\n"
        "2. 담금 깊이 및 보호관 영향\n"
        "담금 깊이가 부족하면 줄기 전도 오차가 커지고 보호관은 열저항과 응답 지연을 유발한다.\n"
        "3. 저감 대책\n"
        "충분한 담금 깊이 확보, 복사 차폐, 단열, 보정 및 교정을 통해 오차를 저감한다."
    )
    normalized = normalize_grade_submission(submission)
    boundary = normalized["question_answer_boundary"]
    assert boundary["question_answer_separated"] is True
    assert boundary["manual_review_required"] is False
