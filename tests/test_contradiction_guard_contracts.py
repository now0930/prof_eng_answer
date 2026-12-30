"""Contradiction guard contract tests covering SSOT, summarizer, release_candidate, inventory, and issue governance."""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import subprocess
import tempfile
from unittest.mock import patch

import pytest

from grading.scoring.final_grading_decision import build_final_grading_decision
from grading.scoring.grade_output_summarizer import _attach_decision_flags
from grading.scoring.telegram_formatter import _format_result_core
from grading.scoring.verdict_consistency import enforce_final_decision_consistency
from scripts import audit_topic_pack_content
from scripts import release_candidate as release

ROOT = Path(__file__).resolve().parents[1]


def _blank_summary(*_args, **_kwargs) -> str:
    return ""


def _completed(argv: tuple[str, ...] | list[str], stdout: str = "1 passed\n", returncode: int = 0) -> subprocess.CompletedProcess:
    return subprocess.CompletedProcess(argv, returncode, stdout, "")


def _has_consecutive_pair(argv: tuple[str, ...], first: str, second: str) -> bool:
    return any(argv[idx : idx + 2] == (first, second) for idx in range(len(argv) - 1))


def _find_issue_governance_drifts(issues: list[dict[str, str]], board_body: str) -> list[str]:
    """Pure offline helper that detects cross-field governance contradictions in issue records."""
    drifts: list[str] = []
    title_re = re.compile(r"^\[([A-E])·([^\]]+)\]\[([^\]]+)\]\s*(.+)$")
    card_axis_re = re.compile(r"\|\s*주축\s*\|\s*([^|]+?)\s*\|")
    card_status_re = re.compile(r"\|\s*상태\s*\|\s*([^|]+?)\s*\|")

    for issue in issues:
        num = issue["number"]
        title = issue["title"]
        body = issue["body"]
        if num == "32":
            continue
        m_title = title_re.match(title)
        m_axis = card_axis_re.search(body)
        m_status = card_status_re.search(body)
        if not m_title or not m_axis or not m_status:
            drifts.append(f"#{num}: missing structured title or management card fields")
            continue
        title_axis = f"{m_title.group(1)} · {m_title.group(2)}"
        title_status = m_title.group(3)
        card_axis = m_axis.group(1).strip()
        card_status = m_status.group(1).replace("*", "").strip()
        if title_axis != card_axis:
            drifts.append(f"#{num}: axis mismatch ({title_axis} != {card_axis})")
        if not card_status.startswith(title_status):
            drifts.append(f"#{num}: status mismatch ({title_status} != {card_status})")
        if "Inkling" in title and "Qwen4" in body and "Qwen4" not in title:
            drifts.append(f"#{num}: backend drift between title (Inkling) and card (Qwen4)")

    if "## 지금 볼 순서" in board_body and "## 축별 전체 목록" in board_body:
        order_section = board_body.split("## 지금 볼 순서", 1)[1].split("## 축별 전체 목록", 1)[0]
        table_section = board_body.split("## 축별 전체 목록", 1)[1]
        for match in re.finditer(r"\[#(\d+)\].*?\*\*검증 대기\*\*", table_section):
            issue_num = match.group(1)
            for line in order_section.splitlines():
                if f"#{issue_num}" in line and "설계·구현" in line:
                    drifts.append(f"#32: #{issue_num} is 검증 대기 in table but still 설계·구현 in 지금 볼 순서")
    return drifts


def test_ssot_and_downstream_modules_agree_on_strong_verdict_disallowed() -> None:
    payload = {
        "total_score": 21.0,
        "final_total_score": 21.0,
        "max_score": 25.0,
        "passing_score_allowed": True,
        "strong_verdict_allowed": False,
        "official_pass_met": True,
        "practical_target_met": True,
        "high_score_met": True,
    }
    decision = build_final_grading_decision(payload)
    verdict_out = enforce_final_decision_consistency(payload)
    summary_payload = _attach_decision_flags(
        {"score": {"official_pass_met": True, "practical_target_met": True, "high_score_met": True}},
        payload,
    )
    rendered = _format_result_core(payload, summarize_fn=_blank_summary)

    assert decision.high_score_met is False
    assert verdict_out["high_score_met"] is False
    assert summary_payload["score"]["high_score_met"] is False
    assert "20점 (미달)" in rendered


def test_strong_verdict_disallowed_never_emits_high_score_status() -> None:
    payload = {
        "total_score": 21.0,
        "final_total_score": 21.0,
        "max_score": 25.0,
        "passing_score_allowed": True,
        "strong_verdict_allowed": False,
        "official_pass_met": True,
        "practical_target_met": True,
        "high_score_met": True,
    }
    out = enforce_final_decision_consistency(payload)

    assert out["high_score_met"] is False
    assert out["final_score_status"] != "HIGH_SCORE"
    assert out["score_status"] != "HIGH_SCORE"


def test_question_flow_blocked_synchronizes_passing_score_allowed_false() -> None:
    payload = {
        "total_score": 21.0,
        "final_total_score": 21.0,
        "max_score": 25.0,
        "question_flow_blocked": True,
        "official_pass_met": True,
        "practical_target_met": True,
        "high_score_met": True,
    }
    out = enforce_final_decision_consistency(payload)

    assert out.get("passing_score_allowed") is False
    assert out["official_pass_met"] is False
    assert out["final_score_status"] == "BELOW_PASS"


@pytest.mark.parametrize(
    "extra",
    [
        {"question_flow_blocked": True},
        {
            "logic_check_evaluation": {
                "findings": [{"severity": "core_error", "message": "핵심 공식 오류"}],
            }
        },
        {
            "logic_check_evaluation": {
                "fatal_error_detected": True,
                "findings": [{"severity": "fatal", "message": "치명 오류"}],
            }
        },
    ],
)
def test_grade_output_summarizer_blocks_pass_flags_on_core_error_or_flow_blocked(
    extra: dict,
) -> None:
    summary_payload = {
        "score": {
            "official_pass_met": True,
            "practical_target_met": True,
            "high_score_met": True,
        }
    }
    out = _attach_decision_flags(summary_payload, dict(extra))

    assert out["score"]["official_pass_met"] is False
    assert out["score"]["practical_target_met"] is False
    assert out["score"]["high_score_met"] is False


def test_release_candidate_validate_forwards_workers_flag_when_xdist_available() -> None:
    with tempfile.TemporaryDirectory() as temporary:
        artifact = Path(temporary) / "candidate"
        args = argparse.Namespace(artifact_dir=artifact, workers=6, single_core=False)
        invoked: list[tuple[str, ...]] = []

        def fake_run(argv, **_kwargs):
            invoked.append(tuple(argv))
            return _completed(argv)

        with patch.object(release, "_git", side_effect=lambda *parts: "a" * 40 if parts == ("rev-parse", "HEAD") else ""), \
             patch.object(release, "_pytest_quarantine_nodes", return_value=[]), \
             patch.object(release, "_has_xdist", return_value=True), \
             patch.object(release, "_run", side_effect=fake_run):
            release.validate(args)

        assert invoked
        assert _has_consecutive_pair(invoked[0], "-n", "6"), f"expected ('-n', '6') in {invoked[0]}"


def test_release_candidate_validate_forwards_single_core_flag_when_xdist_available() -> None:
    with tempfile.TemporaryDirectory() as temporary:
        artifact = Path(temporary) / "candidate"
        args = argparse.Namespace(artifact_dir=artifact, workers=None, single_core=True)
        invoked: list[tuple[str, ...]] = []

        def fake_run(argv, **_kwargs):
            invoked.append(tuple(argv))
            return _completed(argv)

        with patch.object(release, "_git", side_effect=lambda *parts: "a" * 40 if parts == ("rev-parse", "HEAD") else ""), \
             patch.object(release, "_pytest_quarantine_nodes", return_value=[]), \
             patch.object(release, "_has_xdist", return_value=True), \
             patch.object(release, "_run", side_effect=fake_run):
            release.validate(args)

        assert invoked
        assert _has_consecutive_pair(invoked[0], "-n", "0"), f"expected ('-n', '0') in {invoked[0]}"


def test_active_topic_packs_and_master_topic_packs_have_zero_inventory_drift() -> None:
    report = audit_topic_pack_content.audit(ROOT)
    topic_count = len([p for p in (ROOT / "rubrics/topic_packs").iterdir() if p.is_dir() and (p / "model_answer.json").is_file()])
    master_count = len(list((ROOT / "master_topic_packs").glob("*.json")))

    assert report["errors"] == []
    assert topic_count == master_count


def test_issue_governance_consistency_checks_catch_drift() -> None:
    issues = [
        {
            "number": "93",
            "title": "[B·채점 기능][대기] 정규화",
            "body": "| 주축 | C · Fact·연구 |\n| 상태 | **검증 대기 / OPEN** |",
        },
        {
            "number": "51",
            "title": "[A·개발 도구][진행] Aider–Inkling V6 실용성 검증",
            "body": "| 주축 | A · 개발 도구 |\n| 상태 | **진행 / OPEN** |\nQwen4 전환 완료",
        },
    ]
    board_body = (
        "## 지금 볼 순서\n"
        "3. B / #93 설계·구현\n"
        "## 축별 전체 목록\n"
        "| B · 채점 기능 | [#93](https://example.invalid) | **검증 대기** | 검토 |\n"
    )
    drifts = _find_issue_governance_drifts(issues, board_body)

    assert any("#93: axis mismatch" in item for item in drifts)
    assert any("#93: status mismatch" in item for item in drifts)
    assert any("#51: backend drift" in item for item in drifts)
    assert any("#32: #93 is 검증 대기 in table but still 설계·구현" in item for item in drifts)
