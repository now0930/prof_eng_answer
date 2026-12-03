import sys
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from grading.routing.deterministic_topic_router import route_question_topics
from grading.scoring.deterministic_primary_grader import grade_deterministically


class DeterministicTopicRouterTests(unittest.TestCase):
    def test_thermistor_subject_is_not_overridden_by_generic_flow_pattern(self):
        for subject in ("Thermistor", "서미스터"):
            with self.subTest(subject=subject):
                result = route_question_topics(
                    f"{subject} 온도센서의 측정원리와 NTC·PTC 특성 및 적용조건을 설명하시오."
                )
                self.assertEqual(
                    result["primary_topic_id"],
                    "thermistor_temperature_sensor_ntc_ptc_characteristics_measurement_linearization",
                )
                self.assertNotIn(
                    "flow_measurement_meter_principles_velocity_selection", result["topic_ids"]
                )

    def test_real_flow_question_retains_exclusive_routing(self):
        for question in (
            "유량계의 종류별 측정원리와 적용조건을 비교하시오.",
            "유량계의 종류별 측정 원리 및 적용 조건을 설명하시오.",
        ):
            with self.subTest(question=question):
                result = route_question_topics(question)
                self.assertEqual(
                    result["primary_topic_id"],
                    "flow_measurement_meter_principles_velocity_selection",
                )
                self.assertEqual(result["source"], "exclusive_question_contract")

    def test_other_explicit_subjects_survive_unrelated_fuzzy_exclusivity(self):
        cases = (
            (
                "공정 조건에 적합한 유량계 선정 기준과 현장 오차 대책을 설명하시오.",
                "flow_measurement_meter_principles_velocity_selection",
            ),
            (
                "압전센서용 전하증폭기의 원리와 설계요소를 설명하시오.",
                "piezoelectric_sensor_charge_amplifier_dynamic_force_pressure_acceleration",
            ),
            (
                "압전식 힘센서의 원리와 오차요인을 설명하시오.",
                "piezoelectric_sensor_charge_amplifier_dynamic_force_pressure_acceleration",
            ),
            (
                "압전식 압력센서의 동압 측정원리와 설치조건을 설명하시오.",
                "piezoelectric_sensor_charge_amplifier_dynamic_force_pressure_acceleration",
            ),
            (
                "로드셀 신호용 계측증폭기와 ADC 설계 시 고려사항을 설명하시오.",
                "strain_gauge_load_cell_wheatstone_bridge_temperature_compensation_error",
            ),
        )
        for question, owner in cases:
            with self.subTest(question=question):
                self.assertEqual(route_question_topics(question)["primary_topic_id"], owner)

    def test_thermistor_grade_uses_temperature_requirements(self):
        result = grade_deterministically(
            question_text="Thermistor 온도센서의 측정원리와 NTC·PTC 특성 및 적용조건을 설명하시오.",
            answer_text=(
                "서미스터는 온도에 따라 저항이 변하는 온도센서이다. "
                "NTC는 온도가 상승하면 저항이 감소하고, PTC는 저항이 증가한다. "
                "저항과 온도의 관계는 비선형이므로 보정이 필요하다."
            ),
        )
        self.assertEqual(
            result["topic_id"],
            "thermistor_temperature_sensor_ntc_ptc_characteristics_measurement_linearization",
        )
        self.assertEqual(result["topic_ids"], [result["topic_id"]])
        self.assertTrue(result["requirements"])
        self.assertEqual(
            {row["owner_topic_id"] for row in result["requirements"]},
            {result["topic_id"]},
        )
        self.assertEqual(result["provider_calls"], 0)

    def test_four_authored_patterns_route_to_their_subject_owners(self):
        cases = (
            (
                "주어진 개루프 전달함수의 Bode 선도에서 위상여유와 이득여유를 계산하시오.",
                "bode_frequency_response_stability_margin_bandwidth",
            ),
            (
                "Ground loop의 발생 원인, 진단 방법과 개선 대책을 설명하시오.",
                "instrumentation_power_grounding_shielding_ups_ground_loop_emc",
            ),
            (
                "FL, FF, vapor pressure와 liquid choked pressure-drop limit의 관계를 설명하시오.",
                "control_valve_cavitation_flashing_choked_flow_damage_prevention",
            ),
            (
                "계장용 UPS의 역할, 용량 선정과 bypass/grounding 유의점을 설명하시오.",
                "instrumentation_power_grounding_shielding_ups_ground_loop_emc",
            ),
        )
        for question, owner in cases:
            with self.subTest(question=question):
                result = route_question_topics(question)
                self.assertEqual(result["status"], "ROUTED")
                self.assertEqual(result["primary_topic_id"], owner)
                self.assertIn(owner, result["topic_ids"])

    def test_four_subject_paraphrases_retain_strong_owned_routing(self):
        cases = (
            (
                "개루프 응답의 Bode 플롯으로 위상 여유와 이득 여유 및 대역폭을 산정하는 방법을 설명하시오.",
                "bode_frequency_response_stability_margin_bandwidth",
            ),
            (
                "계장 접지루프가 생기는 이유와 진단 절차 및 차단책을 서술하시오.",
                "instrumentation_power_grounding_shielding_ups_ground_loop_emc",
            ),
            (
                "제어밸브에서 FL과 FF가 증기압 및 액체 choked 압력손실 한계와 어떤 관계인지 설명하시오.",
                "control_valve_cavitation_flashing_choked_flow_damage_prevention",
            ),
            (
                "계장 전원용 무정전전원장치의 기능, 용량 책정, 바이패스와 접지 주의사항을 기술하시오.",
                "instrumentation_power_grounding_shielding_ups_ground_loop_emc",
            ),
        )
        for question, owner in cases:
            with self.subTest(question=question):
                result = route_question_topics(question)
                self.assertEqual(result["status"], "ROUTED")
                self.assertEqual(result["primary_topic_id"], owner)

    def test_shared_phase_margin_does_not_erase_explicit_compensator_owner(self):
        result = route_question_topics(
            "진상 보상기의 최대 위상 선행과 위상여유 개선 방법을 설명하시오."
        )
        self.assertEqual(result["status"], "ROUTED")
        self.assertEqual(
            result["primary_topic_id"],
            "lead_lag_compensator_phase_margin_steady_state_error",
        )

    def test_shared_authored_contract_preserves_multi_topic_routing(self):
        cases = (
            (
                "안전필수 소프트웨어의 V-Model과 단위·통합·시스템시험을 설명하고, "
                "SIL 관점의 정적·동적 분석, MC/DC 및 검증방안을 제시하시오.",
                [
                    "instrumentation_control_software_lifecycle_v_model_traceability_verification_validation",
                    "safety_critical_software_structural_coverage_mcdc_static_dynamic_analysis",
                    "sis_sil_safety_software_independence_systematic_failure_verification_validation",
                ],
            ),
            (
                "운전 중 공압식 제어밸브가 닫힘 지령을 받았지만 높은 차압 조건에서 완전 닫힘에 실패하고 "
                "동작 중 스템 마찰에 의한 불연속적인 움직임도 관찰되었다. 가능한 원인을 진단하고, "
                "확인 절차와 원인별 대책, 조치 후 검증 및 재발 방지 방법을 설명하시오.",
                [
                    "control_valve_deadband_stiction_response_time_positioner_dynamic_performance",
                    "control_valve_fluid_forces_unbalance_friction_actuator_sizing_fail_safe",
                ],
            ),
        )
        for question, owners in cases:
            with self.subTest(question=question):
                result = route_question_topics(question)
                self.assertEqual(result["status"], "ROUTED")
                self.assertEqual(result["primary_topic_id"], owners[0])
                self.assertEqual(result["topic_ids"], owners)

    def test_question_only_route_is_repeatable(self):
        question = "열전대 온도센서의 측정 원리와 기준접점 보상이 필요한 이유를 설명하시오."
        first = route_question_topics(question)
        self.assertEqual(first, route_question_topics(question))
        self.assertEqual(first["provider_calls"], 0)
        self.assertFalse(first["answer_text_used"])
        self.assertEqual(
            first["primary_topic_id"],
            "thermocouple_temperature_sensor_seebeck_reference_junction_compensation",
        )

    def test_multi_concept_question_retains_exact_alias_secondary(self):
        result = route_question_topics(
            "높은 차압에서 닫힘에 실패하고 스템 마찰과 불연속적인 움직임이 관찰된 제어밸브의 원인과 조치를 설명하시오."
        )
        self.assertIn(
            "control_valve_fluid_forces_unbalance_friction_actuator_sizing_fail_safe",
            result["topic_ids"],
        )
        self.assertIn(
            "control_valve_deadband_stiction_response_time_positioner_dynamic_performance",
            result["topic_ids"],
        )

    def test_specific_v_model_question_uses_exclusive_contract(self):
        result = route_question_topics(
            "제어 소프트웨어 개발 수명 주기(V-Model)의 단위 시험, 통합 시험, "
            "시스템 시험과 SIL 달성을 위한 검증 방안을 설명하시오."
        )
        self.assertEqual(result["source"], "exclusive_question_contract")
        self.assertEqual(
            result["primary_topic_id"],
            "instrumentation_control_software_lifecycle_v_model_traceability_verification_validation",
        )
        self.assertEqual(result["topic_ids"], [result["primary_topic_id"]])

    def test_control_architecture_question_is_not_captured_by_power_electronics(self):
        result = route_question_topics(
            "PLC, DCS, SCADA의 제어 아키텍처별 역할을 비교하시오."
        )
        self.assertEqual(
            result["primary_topic_id"],
            "plc_dcs_scada_remote_io_architecture_redundancy_availability_reliability",
        )

    def test_specific_subject_outranks_generic_demands_and_records_rejection(self):
        result = route_question_topics(
            "차압식 유량계의 측정 원리, 측정 정확도에 영향을 주는 요인과 "
            "개선 대책, 현장 적용 시 고려사항을 설명하시오."
        )
        self.assertEqual(
            result["primary_topic_id"], "flow_measurement_meter_principles_velocity_selection"
        )
        self.assertNotIn(
            "optical_pyrometer_temperature_measurement_emissivity_distance_error",
            result["topic_ids"],
        )
        self.assertTrue(
            any(row["decision"] == "generic_demand_overlap_only"
                for row in result["candidate_diagnostics"])
        )

    def test_generic_demands_without_a_subject_abstain(self):
        for question in (
            "측정 원리와 개선 대책을 설명하시오.",
            "설계 기준과 현장 적용 시 고려사항을 비교하시오.",
        ):
            with self.subTest(question=question):
                result = route_question_topics(question)
                self.assertEqual(result["status"], "ABSTAIN")
                self.assertIsNone(result["primary_topic_id"])
                self.assertEqual(result["topic_ids"], [])

    def test_specific_acronym_identity_beats_generic_alias_overlap(self):
        result = route_question_topics(
            "RTD의 저항 온도특성, 2선·3선·4선 측정오차와 보상방법을 비교하시오."
        )
        self.assertEqual(
            result["primary_topic_id"],
            "rtd_temperature_sensor_principle_pt100_wiring_compensation",
        )
        self.assertEqual(result["topic_ids"], [result["primary_topic_id"]])
        selected = next(
            row for row in result["candidate_diagnostics"]
            if row["topic_id"] == result["primary_topic_id"]
        )
        self.assertEqual(selected["acronym_alias_hits"], ["RTD"])

    def test_subject_supported_multi_topic_question_is_preserved(self):
        result = route_question_topics(
            "높은 차압에서 닫힘에 실패하고 스템 마찰과 불연속적인 움직임이 "
            "관찰된 제어밸브의 원인과 조치를 설명하시오."
        )
        self.assertEqual(result["status"], "ROUTED")
        self.assertEqual(len(result["topic_ids"]), 2)
        self.assertEqual(
            result["topic_ids"][0],
            "control_valve_deadband_stiction_response_time_positioner_dynamic_performance",
        )
        self.assertIn(
            "control_valve_fluid_forces_unbalance_friction_actuator_sizing_fail_safe",
            result["topic_ids"],
        )


if __name__ == "__main__":
    unittest.main()
