import json
import sys
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from grading.evidence.fact_anchor_evidence_adapter import (
    _source_span,
    _source_spans,
    _pressure_relations,
    _composite_question_scope_diagnostic,
    augment_requirement_evaluation,
    evaluate_fact_anchor_requirements,
)


TOPIC = "piezoelectric_sensor_charge_amplifier_dynamic_force_pressure_acceleration"
SW04 = "instrumentation_control_software_lifecycle_v_model_traceability_verification_validation"


class FactAnchorEvidenceAdapterTests(unittest.TestCase):
    def test_composite_demands_without_approved_anchor_mapping_are_reported(self):
        result = _composite_question_scope_diagnostic(
            "측정 원리, 정확도 영향 요인, 개선 대책 및 현장 적용을 설명하시오.",
            selected_ids=set(),
            eligible_ids=set(),
            selection_mode="explicit_question_contract",
        )
        self.assertEqual(result["status"], "INCOMPLETE_COMPOSITE_SCOPE")
        self.assertEqual(
            set(result["unrepresented_facets"]),
            {"principle", "accuracy_factors", "improvement_methods", "field_application"},
        )
        self.assertEqual(set(result["unsupported_facets"]), set(result["requested_facets"]))
        self.assertEqual(result["score_effect"], "none")

    def test_best_evidence_line_is_substantive_and_uses_original_offsets(self):
        answer = (
            "# 불평형력\n"
            "불평형력은 유체가 밸브에 가하는 힘이다.\n"
            "불평형력은 차압과 유효면적을 고려하여 조건부로 계산한다."
        )
        span = _source_span(answer, ["불평형력", "차압", "유효면적"])
        self.assertEqual(answer[span["start"]:span["end"]],
                         "불평형력은 차압과 유효면적을 고려하여 조건부로 계산한다.")

    def test_anchor_keeps_later_evidence_lines_for_qualitative_review(self):
        answer = (
            "불평형력은 공정 조건에 영향을 받는다.\n"
            "차압과 유효면적을 고려하여 불평형력을 산정한다.\n"
            "최대 차압에서도 안전 여유를 검증한다."
        )
        rows = evaluate_fact_anchor_requirements(
            question_text="공압식 구동기 선정 시 밸브의 불평형력과 마찰력 개념 및 Fail-Safe 스프링 설계기준을 설명하시오.",
            answer_text=answer,
            topic_ids=["control_valve_fluid_forces_unbalance_friction_actuator_sizing_fail_safe"],
        )["requirements"]
        self.assertNotIn(
            "control_valve_unbalance_force_effective_area_approximation",
            {row["requirement_id"] for row in rows},
        )
        spans = _source_spans(answer, ["불평형력", "차압", "유효면적"])
        self.assertGreaterEqual(len(spans), 2)
        self.assertTrue(all(answer[span["start"]:span["end"]] for span in spans))

    def test_pressure_relation_location_normalizes_latex_chain_and_direction(self):
        source = "Pvc<Pv이고 P2>Pv이면 cavitation이다."
        answer = r"캐비테이션은 $P_{vc} \le P_v < P_2$에서 발생한다."
        relations = _pressure_relations(source) & _pressure_relations(answer)
        self.assertIn(("p2", ">", "pv"), relations)
        self.assertIn(("pvc", "<", "pv"), relations)

    def test_composite_cavitation_answer_uses_relevant_source_owned_spans(self):
        """Synthetic paraphrase of a grading failure; no private learner data."""
        topic = "control_valve_cavitation_flashing_choked_flow_damage_prevention"
        question = (
            "액체용 제어밸브의 캐비테이션, 플래싱 발생 원리와 차이점, "
            "설비에 미치는 영향 및 저감·방지 대책을 설명하시오."
        )
        answer = (
            "서론: 급격한 압력 변화와 Pressure Recovery로 상변화가 생길 수 있다.\n"
            "베나 콘트랙타에서 압력이 포화증기압 이하로 떨어지면 기포가 생긴다.\n"
            "Cavitation: Pvc가 Pv보다 작아지고, "
            r"$P_{vc} \le P_v < P_2$이면 압력 회복으로 기포가 붕괴한다." "\n"
            "Flashing: 후단에서 증기가 남아 유체 침식이 발생한다.\n"
            "온도 저감 대책: 유체의 온도를 낮추어 증기압 Pv를 낮출 수 있다.\n"
        )
        result = evaluate_fact_anchor_requirements(
            question_text=question,
            answer_text=answer,
            topic_ids=[topic],
        )
        rows = {row["requirement_id"]: row for row in result["requirements"]}
        expected = {
            "vapor_formation_condition",
            "cavitation_classification",
            "cavitation_flashing_commonality",
            "cavitation_flashing_difference",
            "cavitation_damage_mechanism",
            "flashing_damage_mechanism",
            "pressure_drop_staging_prevention",
            "anti_cavitation_trim_not_flashing_cure",
        }
        self.assertEqual(set(rows), expected)
        self.assertEqual(
            result["question_contract_selections"][0]["mode"],
            "explicit_question_contract",
        )
        self.assertNotIn("reduce_liquid_temperature_prevention", rows)
        self.assertNotIn("higher_fl_low_recovery_selection", rows)
        self.assertNotIn("flashing_classification", rows)  # independent revision hold
        self.assertIn("기포가 붕괴한다", rows["cavitation_classification"]["evidence_text"])
        self.assertEqual(
            result["question_scope_diagnostics"][0]["status"],
            "COVERED",
        )
        self.assertEqual(result["provider_calls"], 0)

    def test_cavitation_composite_question_contract_limits_unrequested_requirements(self):
        topic = "control_valve_cavitation_flashing_choked_flow_damage_prevention"
        question = (
            "액체용 제어 밸브에서 발생하는 캐비테이션(Cavitation), "
            "플래싱(Flashing)의 발생 원리와 차이점을 설명하고, "
            "각 현상이 제어 밸브/배관에 미치는 영향, "
            "방지/저감 대책을 기술하시오."
        )
        answer = (
            "밸브 restriction에서 유속이 증가하여 vena contracta의 Pvc가 "
            "operating temperature의 Pv보다 낮아지면 cavitation과 flashing "
            "모두 vapor가 형성될 수 있다. P2가 Pv보다 높게 회복되면 기포가 "
            "collapse하여 cavitation이 되고, P2가 Pv보다 낮으면 vapor가 "
            "downstream까지 지속되는 flashing이다. 두 현상은 Pvc<Pv에서 "
            "시작하지만, cavitation은 bubble collapse, flashing은 persistent "
            "two-phase flow가 핵심이다. Cavitation의 collapse는 microjet와 "
            "local shock pressure를 만들어 trim/body pitting과 erosion, "
            "vibration을 일으킬 수 있다. Flashing은 고속 two-phase jet와 "
            "droplet impact로 valve outlet과 downstream pipe erosion을 "
            "일으킬 수 있다. Cavitation은 pressure drop을 여러 stage로 "
            "나누어 각 stage의 국부 압력 저하를 줄인다. Anti-cavitation trim은 "
            "cavitation을 억제할 수 있지만 flashing vapor를 재응축하지 않는다. "
            "Flashing이 불가피하면 outlet flow path와 downstream geometry/material을 "
            "검토하여 erosion damage를 줄인다."
        )
        expected = {
            "vapor_formation_condition",
            "cavitation_classification",
            "cavitation_flashing_commonality",
            "cavitation_flashing_difference",
            "cavitation_damage_mechanism",
            "flashing_damage_mechanism",
            "pressure_drop_staging_prevention",
            "anti_cavitation_trim_not_flashing_cure",
        }
        result = evaluate_fact_anchor_requirements(
            question_text=question,
            answer_text=answer,
            topic_ids=[topic],
        )
        rows = {row["requirement_id"]: row for row in result["requirements"]}
        self.assertEqual(
            result["question_contract_selections"][0]["mode"],
            "explicit_question_contract",
        )
        self.assertEqual(set(rows), expected)
        self.assertTrue(all(row["status"] == "SATISFIED" for row in rows.values()))
        self.assertEqual(
            result["question_scope_diagnostics"][0]["status"],
            "COVERED",
        )
        self.assertEqual(result["provider_calls"], 0)
        self.assertFalse({
            "liquid_phase_change_operating_cases",
            "reduce_liquid_temperature_prevention",
            "higher_fl_low_recovery_selection",
        } & set(rows))

    def test_noncomposite_scope_diagnostic_is_neutral(self):
        topic = "control_valve_cavitation_flashing_choked_flow_damage_prevention"
        result = evaluate_fact_anchor_requirements(
            question_text="Pvc와 Pv를 사용하여 캐비테이션을 설명하시오.",
            answer_text="국부 압력이 증기압 이하로 낮아지면 기포가 발생한다.",
            topic_ids=[topic],
        )
        self.assertEqual(
            result["question_scope_diagnostics"][0]["status"],
            "NOT_APPLICABLE",
        )

    def test_model_reference_yields_deterministic_anchor_states(self):
        payload = json.loads(
            (REPO / "calibration/expert_accuracy_model_answer_cases.json")
            .read_text(encoding="utf-8")
        )
        case = next(row for row in payload["cases"] if row["topic_id"] == TOPIC)
        result = evaluate_fact_anchor_requirements(
            answer_text=case["answer"], topic_ids=[TOPIC]
        )
        self.assertTrue(result["requirements"])
        self.assertGreater(result["summary"]["SATISFIED"], 0)
        self.assertEqual(result["provider_calls"], 0)

    def test_sparse_answer_is_partial_or_missing_not_satisfied(self):
        result = evaluate_fact_anchor_requirements(
            answer_text="압전 센서는 전하를 측정한다.", topic_ids=[TOPIC]
        )
        self.assertNotEqual(
            {row["status"] for row in result["requirements"]}, {"SATISFIED"}
        )

    def test_anchor_requirement_description_is_source_owned_and_read_only(self):
        """Benchmark descriptions must come from approved Topic Anchor text."""
        topic_path = REPO / "rubrics" / "topic_packs" / TOPIC / "fact_anchor.json"
        anchor_rows = json.loads(topic_path.read_text(encoding="utf-8"))["anchors"]
        statements = {
            row["anchor_id"]: row["statement"]
            for row in anchor_rows
        }
        result = evaluate_fact_anchor_requirements(
            answer_text="압전 센서는 전하를 측정한다.",
            topic_ids=[TOPIC],
        )
        self.assertTrue(result["requirements"])
        for row in result["requirements"]:
            self.assertEqual(
                row["requirement_text"], statements[row["requirement_id"]]
            )
            self.assertNotIn("source_owned_answer", row["requirement_text"])

    def test_unknown_topic_has_no_invented_requirements(self):
        result = evaluate_fact_anchor_requirements(
            answer_text="내용", topic_ids=["not_a_topic"]
        )
        self.assertEqual(result["requirements"], [])

    def test_anchor_id_identity_mention_is_partial_not_satisfied(self):
        result = evaluate_fact_anchor_requirements(
            question_text="Sliding-stem valve와 rotary valve의 구조, 장단점과 적용 조건을 비교하시오.",
            answer_text="Butterfly 형식도 있다.",
            topic_ids=["control_valve_types_globe_rotary_body_actuator_selection"],
        )
        self.assertNotIn(
            "butterfly_compact_high_capacity",
            {item["requirement_id"] for item in result["requirements"]},
        )

    def test_augmentation_preserves_wrong_machine_requirement(self):
        base = {
            "requirements": [{
                "owner_topic_id": TOPIC, "requirement_id": "fatal_relation",
                "status": "WRONG",
            }],
            "findings": [{"classification": "fatal"}],
            "fatal_or_core_error": True,
        }
        anchors = evaluate_fact_anchor_requirements(
            answer_text="압전 센서는 전하를 측정한다.", topic_ids=[TOPIC]
        )
        result = augment_requirement_evaluation(base, anchors)
        self.assertEqual(result["requirements"][0]["status"], "WRONG")
        self.assertTrue(result["fatal_or_core_error"])

    def test_explicit_question_contract_limits_requirements_to_owned_anchor_ids(self):
        result = evaluate_fact_anchor_requirements(
            question_text="SIF에서 Final Element의 역할과 구성, subsystem boundary를 설명하시오.",
            answer_text="Final Element는 SIF의 출력으로 valve, actuator, solenoid로 구성된다.",
            topic_ids=["final_control_element_sil_sis_esd_valve_partial_stroke_test"],
        )
        self.assertEqual(
            result["question_contract_selections"][0]["mode"],
            "explicit_question_contract",
        )
        # Repository Topic ownership is routing metadata, not an independent
        # engineering Fact required for this final-element answer.
        self.assertNotIn(
            "system_sif_sil_context_boundary",
            {row["requirement_id"] for row in result["requirements"]},
        )
        self.assertEqual(
            {row["requirement_id"] for row in result["requirements"]},
            {
                "final_element_role_in_sif",
                "safe_state_process_hazard_basis",
                "deenergize_to_trip_energy_philosophy",
                "final_element_subsystem_boundary",
                "utility_supply_and_shared_dependencies",
                "trip_signal_and_output_chain",
                "seat_leakage_as_safety_requirement",
            },
        )

    def test_spacing_variant_matches_authored_identity_term(self):
        result = evaluate_fact_anchor_requirements(
            answer_text="단위 시험은 모듈의 요구사항을 검증한다.",
            topic_ids=[SW04],
        )
        row = next(
            item for item in result["requirements"]
            if item["requirement_id"] == "sw04_unit_test"
        )
        self.assertTrue(row["identity_term_matched"])
        self.assertEqual(row["status"], "PARTIAL")

    def test_low_similarity_question_fails_closed_without_all_anchors(self):
        result = evaluate_fact_anchor_requirements(
            question_text="완전히 관계없는 질문 문장",
            answer_text="많은 용어를 적어도 범위를 추측하지 않는다.",
            topic_ids=[SW04],
        )
        self.assertEqual(
            result["question_contract_selections"][0]["mode"],
            "scope_unresolved",
        )
        self.assertEqual(len(result["requirements"]), 1)
        self.assertEqual(result["requirements"][0]["requirement_id"], "__question_scope__")

    def test_composite_valve_diagnosis_uses_explicit_owner_scopes(self):
        payload = json.loads(
            (REPO / "calibration/qtype_golden/cases/diagnosis_action.json")
            .read_text(encoding="utf-8")
        )
        case = next(row for row in payload["cases"] if row["case_id"] == "QG-DA-PASS-01")
        topics = case["expected"]["expected_topic_ids"]
        result = evaluate_fact_anchor_requirements(
            answer_text=case["answer"],
            topic_ids=topics,
            question_text=case["question"],
        )
        self.assertEqual(
            {row["mode"] for row in result["question_contract_selections"]},
            {"explicit_question_contract"},
        )
        selected_by_topic = {
            topic: {
                row["requirement_id"] for row in result["requirements"]
                if row["owner_topic_id"] == topic
            }
            for topic in topics
        }
        self.assertEqual(
            selected_by_topic["control_valve_fluid_forces_unbalance_friction_actuator_sizing_fail_safe"],
            {
                "control_valve_stiction_deadband_diagnostics",
            },
        )
        self.assertEqual(
            selected_by_topic["control_valve_deadband_stiction_response_time_positioner_dynamic_performance"],
            {
                "stiction_stick_then_jump",
                "stiction_limit_cycle_path",
            },
        )

    def test_held_final_verification_is_not_scoring_evidence(self):
        payload = json.loads(
            (REPO / "calibration/expert_accuracy_model_answer_cases.json")
            .read_text(encoding="utf-8")
        )
        case = next(
            row for row in payload["cases"]
            if row["case_id"] == "model_reference_08_instrumentation_power_grounding_shielding_ups_ground_loop_emc"
        )
        result = evaluate_fact_anchor_requirements(
            answer_text=case["answer"],
            topic_ids=[case["topic_id"]],
            question_text=case["question"],
        )
        self.assertNotIn(
            "ipgse_final_verification",
            {item["requirement_id"] for item in result["requirements"]},
        )

    def test_generic_configuration_change_does_not_require_conditional_psm_fact(self):
        result = evaluate_fact_anchor_requirements(
            question_text="산업용 제어시스템의 형상관리와 변경관리 절차를 설명하시오.",
            answer_text="승인된 기준선에 따라 변경을 검토한다.",
            topic_ids=["configuration_change_release_backup_rollback_migration_obsolescence_management"],
        )
        self.assertEqual(
            result["question_contract_selections"][0]["mode"],
            "explicit_question_contract",
        )
        self.assertNotIn(
            "sw06_documentation_training_knowledge_retention",
            {row["requirement_id"] for row in result["requirements"]},
        )


if __name__ == "__main__":
    unittest.main()
