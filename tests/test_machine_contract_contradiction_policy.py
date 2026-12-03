import unittest

from grading.scoring.deterministic_requirement_evaluator import evaluate_deterministic_requirements
from grading.evidence.topic_machine_contract import TopicMachineContractError, validate_topic_machine_contract


class MachineContractContradictionPolicyTests(unittest.TestCase):
    def test_held_initiating_event_source_is_not_positive_scoring_requirement(self):
        result = evaluate_deterministic_requirements(
            claims=[{
                "claim_id": "combined_sil_inputs",
                "subject": "initiating_event_frequency",
                "predicate": "derived_from",
                "object": "independent_protection_layer",
                "polarity": "positive",
                "assertion_context": "asserted",
            }],
            invariant_codes=[],
            topic_ids=["hazop_lopa_ipl_risk_reduction_sil_target_allocation"],
            extraction_complete=True,
        )
        self.assertNotIn(
            "hazop_lopa_initiating_event_frequency",
            {item["requirement_id"] for item in result["requirements"]},
        )

    def test_relation_conflict_can_own_deterministic_fatal(self):
        result = evaluate_deterministic_requirements(
            claims=[{
                "claim_id": "wrong_nyquist_point",
                "subject": "nyquist_critical_point",
                "predicate": "equivalent_to",
                "object": "origin_point",
                "polarity": "positive",
                "assertion_context": "asserted",
            }],
            invariant_codes=[],
            topic_ids=["nyquist_stability_criterion_gain_phase_margin"],
            extraction_complete=True,
        )
        self.assertTrue(result["fatal_or_core_error"])
        self.assertEqual(result["requirements"][0]["status"], "WRONG")
        self.assertEqual(
            result["findings"][0]["invariant_code"],
            "MACHINE_CONTRACT_RELATION_CONTRADICTION",
        )

    def test_dp_relation_conflict_survives_positive_claim_in_both_orders(self):
        topic = "flow_measurement_meter_principles_velocity_selection"
        requirement = "flow_dp_primary_element_conditions"
        relation = {
            "subject": "differential_pressure_flow_meter",
            "predicate": "proportional_to",
            "polarity": "positive",
        }
        correct = {
            **relation, "claim_id": "correct", "object": "square_root_pressure_difference",
            "source_span": {"start": 0, "end": 24},
        }
        incorrect = {
            **relation, "claim_id": "incorrect", "object": "pressure_difference_flow_basis",
            "source_span": {"start": 25, "end": 48},
        }
        cases = (
            ([correct], "SATISFIED"),
            ([incorrect], "WRONG"),
            ([correct, incorrect], "WRONG"),
            ([incorrect, correct], "WRONG"),
            ([correct, {**incorrect, "source_span": {"start": 12, "end": 24}}], "SATISFIED"),
            ([correct, {**incorrect, "source_span": None}], "SATISFIED"),
            ([correct, {**incorrect, "assertion_context": "quoted"}], "SATISFIED"),
            ([correct, {**incorrect, "assertion_context": "rejected"}], "SATISFIED"),
            ([correct, {**incorrect, "qualifiers": {"owner_topic_id": "other_topic"}}], "SATISFIED"),
        )
        for claims, expected in cases:
            with self.subTest(claims=claims):
                evaluation = evaluate_deterministic_requirements(
                    claims=claims, invariant_codes=[], topic_ids=[topic],
                    extraction_complete=True, requirement_scope_by_topic={topic: [requirement]},
                )
                row = next(r for r in evaluation["requirements"] if r["requirement_id"] == requirement)
                self.assertEqual(row["status"], expected)
                self.assertEqual(row["evidence_claim_ids"], ["incorrect" if expected == "WRONG" else "correct"])
                self.assertEqual(
                    row["contradicted_fact_ids"],
                    ["dp_meter_square_root_pressure_relation"] if expected == "WRONG" else [],
                )

    def test_mixed_nyquist_claims_retain_existing_fatal_ceiling(self):
        relation = {
            "subject": "nyquist_critical_point",
            "predicate": "equivalent_to",
            "polarity": "positive",
        }
        result = evaluate_deterministic_requirements(
            claims=[
                {**relation, "claim_id": "correct", "object": "minus_one_point"},
                {**relation, "claim_id": "incorrect", "object": "origin_point"},
            ],
            invariant_codes=[],
            topic_ids=["nyquist_stability_criterion_gain_phase_margin"],
            extraction_complete=True,
        )
        self.assertTrue(result["fatal_or_core_error"])
        self.assertEqual(result["requirements"][0]["status"], "WRONG")
        self.assertEqual(result["findings"][0]["recommended_ceiling"], 10.0)

    def test_partial_contradiction_policy_is_rejected(self):
        contract = {
            "schema_version": "topic_machine_contract_v1",
            "owner_topic_id": "sample_topic",
            "authority": "deterministic_topic_contract",
            "score_effect": "downstream_deterministic_only",
            "facts": [{
                "fact_id": "a_controls_b", "subject": "a",
                "predicate": "controls", "object": "b", "polarity": "positive",
            }],
            "requirement_rules": [{
                "requirement_id": "relation", "required_fact_ids": ["a_controls_b"],
                "minimum_match_count": 1,
                "contradiction_rule_id": "sample_fatal",
            }],
            "invariant_bindings": [],
        }
        with self.assertRaises(TopicMachineContractError):
            validate_topic_machine_contract(contract, topic_id="sample_topic")


if __name__ == "__main__":
    unittest.main()
