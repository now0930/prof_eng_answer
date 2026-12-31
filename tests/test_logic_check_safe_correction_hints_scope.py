"""Regression tests scoping SAFE_CORRECTION_HINTS to second_order_lag_response_by_damping_ratio."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from grading.evidence.logic_check_evaluator import (
    SAFE_CORRECTION_HINT_TOPIC_IDS,
    _find_wrong_pattern,
    evaluate_logic_checks,
)

ROOT = Path(__file__).resolve().parents[1]
TOPIC_PACKS = ROOT / "rubrics" / "topic_packs"

PREVIOUSLY_SUPPRESSED_SAFE_HINT_CASES = [
    (
        "instrumentation_control_software_lifecycle_v_model_traceability_verification_validation",
        "sw04_fatal_general_vv_proves_sil",
        "일반 소프트웨어 V&V를 완료하면 별도 Safety lifecycle 없이 SIS의 SIL 충족이 자동으로 증명된다.",
    ),
    (
        "mems_comb_drive_electrostatic_actuator",
        "mems_e002_no_pull_in",
        "평행판 구동기는 Pull-in 없이 초기 간극의 100% 끝까지 안정 제어된다.",
    ),
    (
        "pid_controller_tuning_sequence_gain_effects",
        "pid_tuning_d_first_general_rule",
        "D를 먼저 크게 주어 안정성을 확보한 뒤 P와 I를 조정한다.",
    ),
    (
        "psd_position_sensitive_detector_principle_applications",
        "psd_e001_multi_spot_separation",
        "PSD는 여러 광스폿을 개별 좌표로 분리 출력한다.",
    ),
    (
        "sensor_linearization_transfer_function_approximation",
        "lin_e001_high_order_extrapolation",
        "다항식 차수를 높이면 외삽 오차도 항상 0으로 수렴한다.",
    ),
]


def _get_rule(topic_id: str, rule_id: str) -> dict:
    lc = json.loads((TOPIC_PACKS / topic_id / "logic_check.json").read_text(encoding="utf-8"))
    for check in (lc.get("deterministic_checks") or {}).get("fatal_checks") or []:
        if check.get("id") == rule_id:
            return check
    raise AssertionError(f"Rule {rule_id} not found in {topic_id}")


def _get_rule_patterns(topic_id: str, rule_id: str) -> list[str]:
    check = _get_rule(topic_id, rule_id)
    return list(check.get("wrong_patterns") or check.get("patterns") or [])


@pytest.mark.parametrize(("topic_id", "rule_id", "example"), PREVIOUSLY_SUPPRESSED_SAFE_HINT_CASES)
def test_previously_suppressed_examples_now_match_and_trigger_e2e(
    topic_id: str,
    rule_id: str,
    example: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    check = _get_rule(topic_id, rule_id)
    patterns = list(check.get("wrong_patterns") or check.get("patterns") or [])
    expected_severity = str(check.get("severity") or "fatal")
    assert patterns, f"No wrong_patterns for {topic_id}:{rule_id}"
    assert any(_find_wrong_pattern(example, pat)[0] for pat in patterns), (
        f"Expected _find_wrong_pattern match for {topic_id}:{rule_id}: {example!r}"
    )

    monkeypatch.setattr(
        "grading.evidence.logic_check_evaluator._evaluate_topic_fatal_checks_with_llm",
        lambda *_args, **_kwargs: [],
    )
    result = evaluate_logic_checks(example, grade={"logic_check_topic_id": topic_id})
    findings = result.get("findings") or []
    assert any(
        f.get("id") == rule_id and f.get("severity") == expected_severity
        for f in findings
    ), f"Expected {expected_severity} finding {topic_id}:{rule_id}, got: {findings}"


@pytest.mark.parametrize(("topic_id", "rule_id", "example"), PREVIOUSLY_SUPPRESSED_SAFE_HINT_CASES)
def test_meta_negation_still_suppresses_restored_examples(
    topic_id: str,
    rule_id: str,
    example: str,
) -> None:
    patterns = _get_rule_patterns(topic_id, rule_id)
    negated = f"{example.rstrip('.')}는 잘못된 설명이다."
    assert not any(_find_wrong_pattern(negated, pat)[0] for pat in patterns), (
        f"Expected negated example to be suppressed for {topic_id}:{rule_id}: {negated!r}"
    )


def test_safe_correction_hints_remain_scoped_to_second_order_lag() -> None:
    assert SAFE_CORRECTION_HINT_TOPIC_IDS == frozenset({
        "second_order_lag_response_by_damping_ratio",
    })

    sample_wrong = "부족감쇠는 발산한다."
    sample_safe = "부족감쇠는 발산하지 않으며 안정적으로 수렴한다. 불안정 영역(우반면)과 구분한다."
    pat = r"부족감쇠는\s*발산"
    assert _find_wrong_pattern(sample_wrong, pat, use_safe_correction_hints=True)[0] is True
    assert _find_wrong_pattern(sample_safe, pat, use_safe_correction_hints=True)[0] is False
    # Without the safe hint flag, only negation hints apply (here "구분" alone does not suppress)
    non_negated_with_noun = "부족감쇠는 발산한다. 별도 조건이다."
    assert _find_wrong_pattern(non_negated_with_noun, pat, use_safe_correction_hints=False)[0] is True
    assert _find_wrong_pattern(non_negated_with_noun, pat, use_safe_correction_hints=True)[0] is False


def test_enabled_packs_have_zero_own_fact_anchor_false_positives_with_scoped_hints() -> None:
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
        use_safe = pack_dir.name in SAFE_CORRECTION_HINT_TOPIC_IDS
        anchors = json.loads(fa_path.read_text(encoding="utf-8")).get("anchors") or []
        for check in checks:
            cid = str(check.get("id") or "")
            patterns = check.get("wrong_patterns") or check.get("patterns") or []
            for anchor in anchors:
                stmt = str(anchor.get("statement") or "")
                for pat in patterns:
                    matched, _ctx = _find_wrong_pattern(
                        stmt,
                        pat,
                        use_safe_correction_hints=use_safe,
                    )
                    if matched:
                        offenders.append(
                            (pack_dir.name, cid, str(anchor.get("anchor_id") or ""), stmt)
                        )
    assert not offenders, f"Own-pack fact_anchor false positives detected: {offenders}"
