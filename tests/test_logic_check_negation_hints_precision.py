from __future__ import annotations

import json
from pathlib import Path

import pytest

from grading.evidence.logic_check_evaluator import (
    _find_wrong_pattern,
    evaluate_logic_checks,
)

ROOT = Path(__file__).resolve().parents[1]
TOPIC_PACKS = ROOT / "rubrics" / "topic_packs"

PREVIOUSLY_SUPPRESSED_CASES = [
    (
        "ram_memory_architecture_timing_reliability_design",
        "ram_e002_parity_corrects_bit",
        "단순 1비트 패리티 코드만으로 오류를 자동 교정한다.",
    ),
    (
        "gpib_scpi_instrumentation_communication",
        "gpib_e002_multiple_talkers",
        "여러 Talker가 동시에 데이터를 송신해도 충돌하지 않는다.",
    ),
    (
        "pid_controller_tuning_sequence_gain_effects",
        "pd_controller_does_not_exist",
        "PID에서 I가 없으면 제어기가 성립하지 않는다.",
    ),
    (
        "control_logic_sequence_interlock_permissive_trip_state_transition_fail_safe",
        "sw02_fatal_interlock_alarm_only",
        "Interlock은 Alarm만 발생시키며 동작을 차단하거나 강제하지 않는다.",
    ),
    (
        "control_software_project_engineering_documents_fat_sat_commissioning_acceptance",
        "sw10_fatal_commission_before_safe",
        "안전조건과 사전점검이 완료되지 않아도 시운전을 먼저 시작할 수 있다.",
    ),
    (
        "instrumentation_control_software_lifecycle_v_model_traceability_verification_validation",
        "sw04_fatal_dynamic_analysis_no_execution",
        "동적분석은 프로그램을 실행하지 않는 문서 검토이다.",
    ),
    (
        "instrumentation_control_software_lifecycle_v_model_traceability_verification_validation",
        "sw04_fatal_no_version_needed",
        "시험결과에 대상 버전과 시험환경을 기록하지 않아도 재현할 수 있다.",
    ),
]


def _get_rule_patterns(topic_id: str, rule_id: str) -> list[str]:
    lc = json.loads((TOPIC_PACKS / topic_id / "logic_check.json").read_text(encoding="utf-8"))
    for check in (lc.get("deterministic_checks") or {}).get("fatal_checks") or []:
        if check.get("id") == rule_id:
            return list(check.get("wrong_patterns") or check.get("patterns") or [])
    raise AssertionError(f"Rule {rule_id} not found in {topic_id}")


@pytest.mark.parametrize(("topic_id", "rule_id", "example"), PREVIOUSLY_SUPPRESSED_CASES)
def test_previously_suppressed_fatal_examples_now_match(
    topic_id: str,
    rule_id: str,
    example: str,
) -> None:
    patterns = _get_rule_patterns(topic_id, rule_id)
    assert patterns, f"No wrong_patterns for {topic_id}:{rule_id}"
    assert any(_find_wrong_pattern(example, pat)[0] for pat in patterns), (
        f"Expected {topic_id}:{rule_id} to trigger on: {example!r}"
    )


@pytest.mark.parametrize(
    ("suffix",),
    [
        ("다는 것은 오류이다.",),
        ("는 아니다.",),
        ("라는 설명은 틀렸다.",),
        ("는 잘못된 설명이다.",),
        ("라고 보지 않아야 한다.",),
    ],
)
def test_meta_negation_context_still_suppresses_match(suffix: str) -> None:
    patterns = _get_rule_patterns(
        "ram_memory_architecture_timing_reliability_design",
        "ram_e002_parity_corrects_bit",
    )
    negated = f"단순 1비트 패리티 코드만으로 오류를 자동 교정하{suffix}"
    assert not any(_find_wrong_pattern(negated, pat)[0] for pat in patterns), (
        f"Expected negated statement to be suppressed: {negated!r}"
    )


def test_ram_e002_evaluate_logic_checks_e2e_and_negation() -> None:
    grade = {"logic_check_topic_id": "ram_memory_architecture_timing_reliability_design"}

    wrong_result = evaluate_logic_checks(
        "단순 1비트 패리티 코드만으로 오류를 자동 교정한다.",
        grade=grade,
    )
    assert any(
        f.get("id") == "ram_e002_parity_corrects_bit" and f.get("severity") == "fatal"
        for f in wrong_result.get("findings") or []
    ), f"Expected ram_e002_parity_corrects_bit fatal finding, got: {wrong_result}"

    negated_result = evaluate_logic_checks(
        "단순 1비트 패리티 코드만으로 오류를 자동 교정한다는 것은 오류이다.",
        grade=grade,
    )
    assert not any(
        f.get("id") == "ram_e002_parity_corrects_bit"
        for f in negated_result.get("findings") or []
    ), f"Expected negated claim to be suppressed, got: {negated_result}"


def test_enabled_packs_have_zero_own_fact_anchor_false_positives() -> None:
    offenders: list[tuple[str, str, str, str]] = []
    for pack_dir in sorted(TOPIC_PACKS.iterdir()):
        if not pack_dir.is_dir():
            continue
        lc_path = pack_dir / "logic_check.json"
        fa_path = pack_dir / "fact_anchor.json"
        if not lc_path.exists() or not fa_path.exists():
            continue
        lc = json.loads(lc_path.read_text(encoding="utf-8"))
        dc = lc.get("deterministic_checks") or {}
        if dc.get("enabled") is False:
            continue
        checks = dc.get("fatal_checks") or []
        if not checks:
            continue
        anchors = json.loads(fa_path.read_text(encoding="utf-8")).get("anchors") or []
        for check in checks:
            cid = str(check.get("id") or "")
            patterns = check.get("wrong_patterns") or check.get("patterns") or []
            for anchor in anchors:
                stmt = str(anchor.get("statement") or "")
                for pat in patterns:
                    matched, _ctx = _find_wrong_pattern(stmt, pat)
                    if matched:
                        offenders.append(
                            (pack_dir.name, cid, str(anchor.get("anchor_id") or ""), stmt)
                        )
    assert not offenders, f"Own-pack fact_anchor false positives detected: {offenders}"
