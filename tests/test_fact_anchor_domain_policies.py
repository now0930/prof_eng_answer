"""Lock tests ensuring domain-specific anchor exceptions stay decoupled from the adapter."""

from __future__ import annotations

from pathlib import Path

from grading.evidence import fact_anchor_domain_policies as fdp
from grading.evidence import fact_anchor_evidence_adapter as adapter


def test_adapter_reexports_emc_constants_for_backward_compatibility() -> None:
    assert adapter.EMC_CANONICAL_ONLY_TOPIC == fdp.EMC_CANONICAL_ONLY_TOPIC
    assert adapter.EMC_CANONICAL_ONLY_REQUIREMENTS == fdp.EMC_CANONICAL_ONLY_REQUIREMENTS


def test_adapter_contains_no_inline_topic_hardcoding() -> None:
    """Prevent topic-specific policy logic from creeping back into the generic adapter."""
    src = Path("grading/evidence/fact_anchor_evidence_adapter.py").read_text(encoding="utf-8")
    for forbidden in (
        "_MOC_IMPACT_ANCHOR",
        "_MOC_UNIVERSAL_CHECKLIST",
        "_ENCODER_FREQUENCY_TOPIC",
        "_ENCODER_FREQUENCY_ANCHOR",
        "def _encoder_frequency_relation_status",
    ):
        assert forbidden not in src


def test_canonical_only_policy_lookup() -> None:
    assert fdp.is_canonical_only_requirement(
        fdp.EMC_CANONICAL_ONLY_TOPIC, "ipgse_scope_chain"
    ) is True
    assert fdp.is_canonical_only_requirement(
        fdp.EMC_CANONICAL_ONLY_TOPIC, "unknown_anchor"
    ) is False


def test_moc_rejected_checklist_policy_forces_missing_and_clears_spans() -> None:
    result = fdp.apply_anchor_domain_policy(
        "configuration_change_release_backup_rollback_migration_obsolescence_management",
        "sw06_impact_analysis_multidisciplinary",
        "영향 분석: 모든 변경마다 동일한 고정 체크리스트를 강제한다.",
        "SATISFIED",
    )
    assert result is not None
    assert result.status == "MISSING"
    assert result.clear_spans is True
    assert result.evidence_mode is None


def test_encoder_frequency_bounded_relation_policy() -> None:
    good = (
        "엔코더 선정 시 PLC 카운터 최대 허용 입력 주파수 한계를 초과하지 않도록 검토해야 하며, "
        "해상도(PPR)가 증가할수록 출력 펄스 주파수도 증가한다."
    )
    result = fdp.apply_anchor_domain_policy(
        "speed_rotation_measurement_encoder_proximity_tachometer_selection_error",
        "encoder_frequency_limit_selection",
        good,
        "PARTIAL",
    )
    assert result is not None
    assert result.status == "SATISFIED"
    assert result.evidence_mode == "bounded_encoder_frequency_relation"
    assert result.clear_spans_on_missing is True
