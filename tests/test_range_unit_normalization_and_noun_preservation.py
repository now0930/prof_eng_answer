"""Regression tests for range/unit normalization and noun '기술' preservation (#93)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from grading.evidence.fact_anchor_evidence_adapter import (
    _normalize,
    _question_similarity,
    _term_present,
    _tokens,
)
from grading.routing.deterministic_topic_router import (
    _GENERIC_DEMAND_CUES,
    _ontology_anchor_alias_index,
    _subject_similarity,
)
from grading.rubrics.rubric_registry import normalize_text
from grading.scoring.deterministic_primary_grader import grade_deterministically

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(
    "left,right",
    [
        ("4~20mA", "4-20mA"),
        ("4~20mA", "4–20 mA"),
        ("4–20 mA·HART", "4-20mA HART"),
        ("3~15 psig", "3–15psig"),
        ("4～20mA", "4−20 mA"),
        ("4—20mA", "4–20mA"),
        ("AㆍB•C", "A·B·C"),
    ],
)
def test_normalize_text_unifies_range_unit_and_middle_dot_variants(
    left: str,
    right: str,
) -> None:
    assert normalize_text(left) == normalize_text(right)


def test_tokens_preserve_range_and_unit_across_symbol_and_spacing_variants() -> None:
    assert _tokens("4~20mA") == {"4-20ma"}
    assert _tokens("4-20mA") == {"4-20ma"}
    assert _tokens("4–20 mA") == {"4-20ma"}
    assert _tokens("3~15 psig") == {"3-15psig"}
    assert _tokens("3–15psig") == {"3-15psig"}
    assert _tokens("전류 20 mA 측정") == _tokens("전류 20mA 측정")
    assert _tokens("주파수 100 Hz 감쇠") == _tokens("주파수 100Hz 감쇠")

    assert _question_similarity("4~20mA 전류루프", "4–20 mA 전류루프") >= 0.8
    assert _term_present(_normalize("4–20 mA·HART"), _normalize("4~20mA HART 루프"))
    assert _term_present(_normalize("3~15 psig"), _normalize("공압 신호 3–15psig 전송"))


@pytest.mark.parametrize(
    "verb_phrase",
    ["기술하시오", "기술하라", "기술하세요", "기술하십시오", "기술해라", "기술하고", "기술하며", "기술하는", "기술할 것"],
)
def test_generic_demand_cues_strip_verb_forms_of_gisul(verb_phrase: str) -> None:
    assert _GENERIC_DEMAND_CUES.sub(" ", verb_phrase).strip() == ""


@pytest.mark.parametrize(
    "noun_phrase",
    ["공압 기술", "제어 기술", "계측 기술", "센서 기술", "기술사"],
)
def test_generic_demand_cues_preserve_engineering_nouns_with_gisul(noun_phrase: str) -> None:
    cleaned = _GENERIC_DEMAND_CUES.sub(" ", noun_phrase)
    assert "기술" in cleaned
    assert _subject_similarity(noun_phrase, noun_phrase) == 1.0


@pytest.mark.parametrize(
    "question,expected_topic_id",
    [
        (
            "공압식 전송신호가 대부분 4~20mA 전자식으로 대체되었음에도 현재까지 공압 기술이 완전히 사라지지 않는 이유를 기술하시오.",
            "pneumatic_signal_actuator_hybrid_control_hart_dcs",
        ),
        (
            "공압식 전송신호가 대부분 4–20 mA 전자식으로 대체되었음에도 현재까지 공압 기술이 유지되는 이유를 기술하라.",
            "pneumatic_signal_actuator_hybrid_control_hart_dcs",
        ),
        (
            "4~20mA 전류루프의 원리와 live zero를 기술하시오.",
            "analog_current_loop_4_20ma_two_wire_active_passive_troubleshooting",
        ),
        (
            "공압식 전송신호 3~15 psi의 I/P 변환기 교정 방법을 기술하시오.",
            "control_valve_positioner_ip_converter_booster_accessories_calibration",
        ),
        (
            "공정제어 시스템에서 PLC와 DCS의 차이를 비교하고 공정 자동화에서 DCS가 널리 사용되는 이유를 기술하시오.",
            "dcs_plc_process_automation_distributed_control",
        ),
        (
            "공기압축기, air receiver, dryer 및 FRL의 기능과 공압 운전 시 고려사항을 기술하시오.",
            "fluid_power_hydraulic_pneumatic_systems_circuit_principles_selection",
        ),
        (
            "유도전동기 인버터 구동에서 발생하는 고조파 및 EMI의 발생 원인과 설비 영향, 저감 대책을 기술하시오.",
            "inverter_motor_drive_harmonics_emi_causes_impacts_mitigation",
        ),
    ],
)
def test_cross_topic_routing_remains_isolated_with_variants_and_noun_gisul(
    question: str,
    expected_topic_id: str,
) -> None:
    grade = grade_deterministically(
        question_text=question,
        answer_text="각 계장 설계 기준과 원리를 구분해 설명한다.",
    )
    assert grade["topic_id"] == expected_topic_id


def test_normalize_text_update_introduces_no_new_ontology_alias_collisions() -> None:
    index = _ontology_anchor_alias_index()
    assert index
    # Re-verifies that normalizing active pack core terms against the ontology alias
    # index keeps every newly managed pack collision-free and the index deterministic.
    for topic_id in (
        "inverter_motor_drive_harmonics_emi_causes_impacts_mitigation",
        "reliability_block_diagram_importance_analysis_redundancy_design",
    ):
        fa_path = ROOT / "rubrics/topic_packs" / topic_id / "fact_anchor.json"
        anchors = json.loads(fa_path.read_text(encoding="utf-8")).get("anchors", [])
        for anchor in anchors:
            for term in anchor.get("core_terms") or anchor.get("keywords") or []:
                key = normalize_text(term)
                owners = index.get(key, ())
                assert all(owner["topic_id"] == topic_id for owner in owners), (
                    f"unexpected cross-topic ontology alias collision for {topic_id}: {term!r} -> {owners}"
                )
