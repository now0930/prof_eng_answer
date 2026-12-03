import json
from pathlib import Path

from grading.quality.accuracy_release_gate import (
    POLICY_VERSION,
    validate_release_policy,
)


def test_drift_baseline_and_release_policy_structure():
    baseline = json.loads(
        Path("calibration/grading_integrity_drift_baseline.json").read_text(encoding="utf-8")
    )
    release_policy = json.loads(
        Path("calibration/expert_accuracy_release_policy.json").read_text(encoding="utf-8")
    )

    assert baseline["schema_version"] == "grading_integrity_drift_baseline.v1"
    assert len(baseline["required_regression_sources"]) >= 3
    for src_item in baseline["required_regression_sources"]:
        assert Path(src_item["path"]).exists(), f"Missing regression file: {src_item['path']}"

    domains = set(baseline["cross_topic_minimums"]["required_domains"])
    assert len(domains) >= baseline["cross_topic_minimums"]["minimum_domains"]

    validated = validate_release_policy(release_policy)
    assert validated["version"] == POLICY_VERSION
    assert set(validated["required_question_types"]) == {
        "PRINCIPLE_INTERPRETATION",
        "DIAGNOSIS_ACTION",
        "COMPARE_SELECTION",
        "IMPLEMENTATION_EVALUATION",
    }
