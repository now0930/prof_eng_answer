import sys
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from grading.routing.deterministic_topic_router import route_question_topics
from grading.scoring.deterministic_primary_grader import grade_deterministically


class Quality100RoutingRegressionTests(unittest.TestCase):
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
