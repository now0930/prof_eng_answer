"""Declarative domain-specific anchor policies decoupled from the generic adapter.

Centralizes canonical-only recall restrictions, rejected-clause guards, and
bounded relation evaluators so fact_anchor_evidence_adapter.py stays topic-agnostic.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from typing import Any, Callable

from grading.evidence.bathtub_curve_maintenance_anchor_policy import (
    BATHTUB_CURVE_TOPIC_ID,
    evaluate_bt_01_bathtub_curve_three_regions_definition,
    evaluate_bt_02_early_failure_causes_and_burnin_commissioning,
    evaluate_bt_03_random_failure_characteristics_and_countermeasures,
    evaluate_bt_04_wearout_failure_tbm_cbm_and_renewal,
    evaluate_bt_05_cbm_tbm_observability_and_life_prerequisites,
    evaluate_bt_06_holistic_strategy_selection_and_ccf_constraints,
    evaluate_bt_07_operational_support_spares_obsolescence_and_feedback,
)
from grading.evidence.cavitation_flashing_anchor_policy import (
    CAVITATION_FLASHING_TOPIC_ID,
    evaluate_cavitation_flashing_evidence,
)
from grading.evidence.cv_kv_sizing_anchor_policy import (
    CV_KV_SIZING_TOPIC_ID,
    evaluate_cv_kv_sizing_precision,
)
from grading.evidence.dcs_plc_anchor_policy import (
    DCS_PLC_TOPIC_ID,
    evaluate_dpl_01_plc_dcs_definition_comparison,
    evaluate_dpl_02_plc_system_architecture,
    evaluate_dpl_03_dcs_system_architecture,
    evaluate_dpl_04_dcs_distributed_control_spof,
    evaluate_dpl_05_dcs_redundancy_availability,
    evaluate_dpl_06_dcs_process_automation_rationale,
    evaluate_dpl_07_plc_dcs_convergence_selection,
    evaluate_dpl_08_dcs_sis_sil_boundary,
)
from grading.evidence.dp_transmitter_calibration_anchor_policy import (
    DP_CALIBRATION_TOPIC_ID,
    evaluate_dpc_01_calibration_purpose_and_lrv_urv_output_mapping,
    evaluate_dpc_02_calibration_loop_circuit_and_reference_equipment,
    evaluate_dpc_03_pre_calibration_isolation_manifold_and_venting,
    evaluate_dpc_04_five_point_upscale_downscale_linearity_hysteresis,
    evaluate_dpc_05_zero_span_trim_and_smart_transmitter_distinction,
    evaluate_dpc_06_as_found_as_left_records_traceability_and_restoration,
)
from grading.evidence.electromechanical_analogy_anchor_policy import (
    ELECTROMECHANICAL_ANALOGY_TOPIC_ID,
    evaluate_electromechanical_analogy_evidence,
)
from grading.evidence.fmea_fta_failure_analysis_anchor_policy import (
    FMEA_FTA_TOPIC_ID,
    evaluate_ff_01_fmea_definition_inductive_bottom_up,
    evaluate_ff_02_fmea_procedure_boundary_mode_effect_action,
    evaluate_ff_03_function_signal_mode_cause_boundary,
    evaluate_ff_04_fta_definition_deductive_top_down_gates,
    evaluate_ff_05_fta_procedure_top_event_tree_evaluation,
    evaluate_ff_06_fmea_fta_application_differences,
    evaluate_ff_07_complementary_use_and_lifecycle_reliability_boundary,
)
from grading.evidence.hazop_lopa_sis_anchor_policy import (
    HAZOP_LOPA_TOPIC_ID,
    evaluate_hazop_lopa_sis_evidence,
)
from grading.evidence.iiot_smart_factory_anchor_policy import (
    IIOT_SMART_FACTORY_TOPIC_ID,
    evaluate_iiot_smart_factory_evidence,
)
from grading.evidence.inverter_motor_harmonics_emi_anchor_policy import (
    IMHE_TOPIC_ID,
    evaluate_imhe_01,
    evaluate_imhe_02,
    evaluate_imhe_03,
    evaluate_imhe_04,
    evaluate_imhe_05,
    evaluate_imhe_06,
    evaluate_imhe_07,
    evaluate_imhe_08,
)
from grading.evidence.magnetostrictive_anchor_policy import (
    MAGNETOSTRICTIVE_TOPIC_ID,
    evaluate_ms_dual_float_interface_and_gwr_comparison,
    evaluate_ms_mechanical_interference_binding_limit,
    evaluate_ms_principle_torsional_wave_tof,
    evaluate_ms_wave_velocity_and_medium_stability,
)
from grading.evidence.orifice_dp_flowmeter_anchor_policy import (
    ORIFICE_DP_FLOWMETER_TOPIC_ID,
    evaluate_odp_01_bernoulli_continuity_square_root_principle,
    evaluate_odp_02_measurement_system_architecture_signal_chain,
    evaluate_odp_03_fluid_properties_density_viscosity_compensation,
    evaluate_odp_04_installation_straight_run_geometry_orientation,
    evaluate_odp_05_operating_range_turndown_low_flow_error,
    evaluate_odp_06_field_impulse_line_diagnostics_zero_check,
    evaluate_odp_07_error_classification_and_sis_sil_boundary,
)
from grading.evidence.pid_tuning_anchor_policy import (
    PID_TUNING_TOPIC_ID,
    evaluate_pid_tuning_evidence,
)
from grading.evidence.pneumatic_signal_actuator_anchor_policy import (
    PNEUMATIC_SIGNAL_ACTUATOR_TOPIC_ID,
    evaluate_psa_01_signal_vs_actuation_energy_separation,
    evaluate_psa_02_dcs_hart_positioner_hybrid_loop,
    evaluate_psa_03_spring_return_stored_energy_failsafe,
    evaluate_psa_04_pneumatic_thrust_force_balance_limits,
    evaluate_psa_05_hazardous_area_protection_non_exclusivity,
    evaluate_psa_06_brownfield_modernization_and_utility_tradeoffs,
    evaluate_psa_07_electric_fail_to_position_and_holistic_selection,
    evaluate_psa_08_sis_esd_sil_verification_boundary,
)
from grading.evidence.power_electronics_topic_packs_anchor_policy import (
    DCDC_TOPIC_ID,
    PEWF_TOPIC_ID,
    PSW_TOPIC_ID,
    REP_TOPIC_ID,
    RSC_TOPIC_ID,
    VSI_TOPIC_ID,
    evaluate_dcdc_01,
    evaluate_dcdc_02,
    evaluate_dcdc_03,
    evaluate_dcdc_04,
    evaluate_dcdc_05,
    evaluate_dcdc_06,
    evaluate_dcdc_07,
    evaluate_pewf_01,
    evaluate_pewf_02,
    evaluate_pewf_03,
    evaluate_pewf_04,
    evaluate_pewf_05,
    evaluate_psw_a01,
    evaluate_psw_a02,
    evaluate_psw_a03,
    evaluate_psw_a04,
    evaluate_psw_a05,
    evaluate_psw_a06,
    evaluate_psw_a07,
    evaluate_rep_01,
    evaluate_rep_02,
    evaluate_rep_03,
    evaluate_rep_04,
    evaluate_rep_05,
    evaluate_rep_06,
    evaluate_rep_07,
    evaluate_rsc_a01,
    evaluate_rsc_a02,
    evaluate_rsc_a03,
    evaluate_rsc_a04,
    evaluate_rsc_a05,
    evaluate_rsc_a06,
    evaluate_rsc_a07,
    evaluate_vsi_01,
    evaluate_vsi_02,
    evaluate_vsi_03,
    evaluate_vsi_04,
    evaluate_vsi_05,
    evaluate_vsi_06,
    evaluate_vsi_07,
)
from grading.evidence.process_dead_time_anchor_policy import (
    PROCESS_DEAD_TIME_TOPIC_ID,
    evaluate_dt_01_dead_time_definition_and_transfer_model,
    evaluate_dt_02_dead_time_generation_sources_in_control_loop,
    evaluate_dt_03_stability_phase_lag_and_performance_degradation,
    evaluate_dt_04_process_and_hardware_dead_time_reduction,
    evaluate_dt_05_smith_predictor_dead_time_compensation,
    evaluate_dt_06_advanced_control_strategies_ff_cascade_mpc,
    evaluate_dt_07_field_verification_and_robustness_boundaries,
)
from grading.evidence.rbd_importance_redundancy_anchor_policy import (
    RBD_IMPORTANCE_REDUNDANCY_TOPIC_ID,
    evaluate_rir_01_rbd_success_logic_and_construction_procedure,
    evaluate_rir_02_rbd_vs_fta_fmea_role_and_direction,
    evaluate_rir_03_function_mode_cause_effect_separation,
    evaluate_rir_04_component_importance_measures_and_metrics,
    evaluate_rir_05_improvement_priority_holistic_criteria,
    evaluate_rir_06_evidence_based_redundancy_and_voting_selection,
    evaluate_rir_07_redundancy_limits_ccf_and_verification_boundary,
    evaluate_rir_anchor_detailed,
)
from grading.evidence.tbm_cbm_maintenance_priority_anchor_policy import (
    TBM_CBM_PRIORITY_TOPIC_ID,
    evaluate_tbm_cbm_01_tbm_cbm_definition_and_trigger_basis,
    evaluate_tbm_cbm_02_failure_pattern_pf_interval_and_applicability,
    evaluate_tbm_cbm_03_cost_structure_tradeoff_and_risk_comparison,
    evaluate_tbm_cbm_04_asset_criticality_and_consequence_first_screening,
    evaluate_tbm_cbm_05_measurability_degradation_predictability_decision_logic,
    evaluate_tbm_cbm_06_priority_selection_procedure_and_evaluation_matrix,
    evaluate_tbm_cbm_07_dynamic_feedback_monitoring_and_strategy_transition,
)
from grading.evidence.control_dynamics_misconception_policy import (
    CONTROL_DYNAMICS_MISCONCEPTION_TOPICS,
    evaluate_control_dynamics_misconception,
    evaluate_damping_definition_precision,
)
from grading.evidence.fieldbus_misconception_policy import (
    FIELDBUS_TOPIC_ID,
    evaluate_fieldbus_misconception,
)
from grading.evidence.process_control_loop_anchor_policy import (
    PROCESS_CONTROL_LOOP_TOPIC_ID,
    evaluate_process_control_loop_evidence,
)
from grading.evidence.temperature_measurement_error_anchor_policy import (
    TEMPERATURE_ERROR_TOPIC_ID,
    evaluate_temperature_error_misconception,
)
from grading.evidence.thermocouple_cjc_anchor_policy import (
    THERMOCOUPLE_CJC_TOPIC_ID,
    evaluate_tc_01_seebeck_effect,
    evaluate_tc_02_hot_cold_junction,
    evaluate_tc_03_temperature_difference,
    evaluate_tc_04_cjc_necessity,
    evaluate_tc_05_ice_point,
    evaluate_tc_06_electronic_cjc,
    evaluate_tc_07_compensation_emf,
    evaluate_tc_08_field_application,
    evaluate_tc_09_installation_notes,
)


def _normalize(value: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", value).casefold()).strip()


# ---------------------------------------------------------------------------
# 1. Canonical-only lexical recall exclusions
# ---------------------------------------------------------------------------
EMC_CANONICAL_ONLY_TOPIC = (
    "instrumentation_power_grounding_shielding_ups_ground_loop_emc"
)
EMC_CANONICAL_ONLY_REQUIREMENTS: frozenset[str] = frozenset({
    "ipgse_scope_chain",
    "ipgse_emi_coupling_paths",
    "ipgse_power_quality_scope",
    "ipgse_final_verification",
})

CANONICAL_ONLY_REQUIREMENTS: dict[str, frozenset[str]] = {
    EMC_CANONICAL_ONLY_TOPIC: EMC_CANONICAL_ONLY_REQUIREMENTS,
}


def is_canonical_only_requirement(
    topic_id: str | None,
    requirement_id: str | None,
) -> bool:
    if not topic_id or not requirement_id:
        return False
    return str(requirement_id) in CANONICAL_ONLY_REQUIREMENTS.get(str(topic_id), frozenset())


# ---------------------------------------------------------------------------
# 2. Rejected direct-assertion clause policies
# ---------------------------------------------------------------------------
REJECTED_CLAUSE_POLICIES: dict[tuple[str, str], re.Pattern[str]] = {
    (
        "configuration_change_release_backup_rollback_migration_obsolescence_management",
        "sw06_impact_analysis_multidisciplinary",
    ): re.compile(
        r"(?:영향\s*분석\s*:\s*)?모든\s*변경(?:마다|에(?:는)?)\s*"
        r"(?:(?:동일한|같은)\s*)?고정\s*체크\s*리스트(?:를|을)\s*"
        r"(?:강제한다|적용해야\s*한다)"
    ),
}


# ---------------------------------------------------------------------------
# 3. Bounded relation evaluators
# ---------------------------------------------------------------------------
def _encoder_frequency_relation_status(answer_text: str) -> str:
    """Require asserted frequency-limit and resolution/rate relations, not nouns."""
    frequency_limit = False
    resolution_rate = False
    contradiction = False
    resolution = (
        r"해상도|분해능|ppr|n_eff|cpr|resolution|"
        r"(?:한\s*바퀴|회전당).{0,8}(?:펄스\s*수|채널\s*주기수)"
    )
    output_rate = r"pulse|펄스|frequency|주파수|계수율|헤르츠|\bhz\b"
    channel_rate = r"(?:a\s*상|채널|전기적).{0,10}(?:주파수|주기|헤르츠|\bhz\b)"
    increase = r"높이|높을수록|증가|상승|높아|늘어|커지|두\s*배|higher|increase"
    decrease = r"낮추|낮을수록|감소|하락|낮아|줄|작아|lower|decrease"
    for fragment in re.split(r"[\n.!?。;]+", answer_text):
        clause = _normalize(fragment)
        if not clause:
            continue
        if re.search(
            r'["“”「」『』]|(?:라고|라는)\s*(?:주장|가정|인용)|일부는|누군가는|'
            r"틀린\s*(?:주장|예)|잘못된\s*(?:주장|예)",
            fragment,
        ):
            continue
        if re.search(
            r"(?:제한|한계|상한)(?:이|가|은|는)?\s*없|"
            r"(?:넘어|초과)(?:도|서도|해도)\s*상관\s*없|"
            r"(?:증가|상승|높아지|늘어나)(?:하|되)?지\s*않|"
            r"(?:고려|확인|점검)(?:할)?\s*필요(?:가)?\s*없|"
            r"무관|상관\s*없|no\s+(?:input\s+|output\s+)?frequency\s+limit|"
            r"(?:ppr|해상도).{0,25}(?:무조건|항상)\s*(?:좋|유리)",
            clause,
        ) or re.search(
            rf"(?:x4|4\s*체배).{{0,28}}(?:설정|전환|바꾸|쓰면).{{0,22}}{channel_rate}"
            r".{0,14}(?:네\s*배|4\s*배|4분의\s*1)",
            clause,
        ):
            contradiction = True
            continue
        if re.search(
            rf"(?:{resolution}).{{0,24}}?(?:{decrease}).{{0,36}}?"
            rf"(?:{output_rate}).{{0,32}}?(?:{increase})|"
            rf"(?:{resolution}).{{0,24}}?(?:{increase}).{{0,36}}?"
            rf"(?:{output_rate}).{{0,32}}?(?:{decrease})",
            clause,
        ):
            contradiction = True
            continue
        subject = bool(re.search(r"encoder|엔코더|인코더|plc|counter|카운터", clause))
        frequency = bool(re.search(r"frequency|주파수|pulse|펄스|계수율|대역|헤르츠|\bhz\b", clause))
        limitation = bool(re.search(r"최대|maximum|max|허용|제한|한계|limit", clause))
        selection = bool(re.search(
            r"넘지|초과하지|이내|확인|점검|검토|선정|준수|"
            r"not\s+exceed|within|check|verify|select",
            clause,
        ))
        if subject and frequency and limitation and selection:
            frequency_limit = True
        if re.search(
            rf"(?:{resolution}).{{0,24}}?(?:{increase}).{{0,36}}?"
            rf"(?:{output_rate}).{{0,32}}?(?:{increase})",
            clause,
        ):
            resolution_rate = True
    if contradiction:
        return "PARTIAL" if frequency_limit or resolution_rate else "MISSING"
    if frequency_limit and resolution_rate:
        return "SATISFIED"
    if frequency_limit or resolution_rate:
        return "PARTIAL"
    return "MISSING"


BOUNDED_RELATION_POLICIES: dict[tuple[str, str], tuple[str, Callable[[str], str]]] = {
    (
        "speed_rotation_measurement_encoder_proximity_tachometer_selection_error",
        "encoder_frequency_limit_selection",
    ): ("bounded_encoder_frequency_relation", _encoder_frequency_relation_status),
}

BOUNDED_SPAN_RELATION_POLICIES: dict[
    tuple[str, str],
    tuple[str, Callable[[str], tuple[str, list[dict[str, int]]]]],
] = {
    (
        MAGNETOSTRICTIVE_TOPIC_ID,
        "ms_principle_torsional_wave_tof",
    ): ("bounded_magnetostrictive_relation", evaluate_ms_principle_torsional_wave_tof),
    (
        MAGNETOSTRICTIVE_TOPIC_ID,
        "ms_wave_velocity_and_medium_stability",
    ): ("bounded_magnetostrictive_relation", evaluate_ms_wave_velocity_and_medium_stability),
    (
        MAGNETOSTRICTIVE_TOPIC_ID,
        "ms_mechanical_interference_binding_limit",
    ): ("bounded_magnetostrictive_relation", evaluate_ms_mechanical_interference_binding_limit),
    (
        MAGNETOSTRICTIVE_TOPIC_ID,
        "ms_dual_float_interface_and_gwr_comparison",
    ): ("bounded_magnetostrictive_relation", evaluate_ms_dual_float_interface_and_gwr_comparison),
    (
        THERMOCOUPLE_CJC_TOPIC_ID,
        "thermocouple_seebeck_effect_dissimilar_conductors",
    ): ("bounded_thermocouple_cjc_relation", evaluate_tc_01_seebeck_effect),
    (
        THERMOCOUPLE_CJC_TOPIC_ID,
        "thermocouple_hot_cold_junction_roles",
    ): ("bounded_thermocouple_cjc_relation", evaluate_tc_02_hot_cold_junction),
    (
        THERMOCOUPLE_CJC_TOPIC_ID,
        "thermocouple_measures_temperature_difference",
    ): ("bounded_thermocouple_cjc_relation", evaluate_tc_03_temperature_difference),
    (
        THERMOCOUPLE_CJC_TOPIC_ID,
        "thermocouple_cjc_necessity",
    ): ("bounded_thermocouple_cjc_relation", evaluate_tc_04_cjc_necessity),
    (
        THERMOCOUPLE_CJC_TOPIC_ID,
        "thermocouple_ice_point_compensation",
    ): ("bounded_thermocouple_cjc_relation", evaluate_tc_05_ice_point),
    (
        THERMOCOUPLE_CJC_TOPIC_ID,
        "thermocouple_electronic_cjc_method",
    ): ("bounded_thermocouple_cjc_relation", evaluate_tc_06_electronic_cjc),
    (
        THERMOCOUPLE_CJC_TOPIC_ID,
        "thermocouple_reference_junction_compensation",
    ): ("bounded_thermocouple_cjc_relation", evaluate_tc_07_compensation_emf),
    (
        THERMOCOUPLE_CJC_TOPIC_ID,
        "thermocouple_temperature_measurement_chain",
    ): ("bounded_thermocouple_cjc_relation", evaluate_tc_08_field_application),
    (
        THERMOCOUPLE_CJC_TOPIC_ID,
        "thermocouple_extension_compensating_wire_polarity",
    ): ("bounded_thermocouple_cjc_relation", evaluate_tc_09_installation_notes),
    (
        DCS_PLC_TOPIC_ID,
        "dpl_01_plc_dcs_definition_comparison",
    ): ("bounded_dcs_plc_relation", evaluate_dpl_01_plc_dcs_definition_comparison),
    (
        DCS_PLC_TOPIC_ID,
        "dpl_02_plc_system_architecture",
    ): ("bounded_dcs_plc_relation", evaluate_dpl_02_plc_system_architecture),
    (
        DCS_PLC_TOPIC_ID,
        "dpl_03_dcs_system_architecture",
    ): ("bounded_dcs_plc_relation", evaluate_dpl_03_dcs_system_architecture),
    (
        DCS_PLC_TOPIC_ID,
        "dpl_04_dcs_distributed_control_spof",
    ): ("bounded_dcs_plc_relation", evaluate_dpl_04_dcs_distributed_control_spof),
    (
        DCS_PLC_TOPIC_ID,
        "dpl_05_dcs_redundancy_availability",
    ): ("bounded_dcs_plc_relation", evaluate_dpl_05_dcs_redundancy_availability),
    (
        DCS_PLC_TOPIC_ID,
        "dpl_06_dcs_process_automation_rationale",
    ): ("bounded_dcs_plc_relation", evaluate_dpl_06_dcs_process_automation_rationale),
    (
        DCS_PLC_TOPIC_ID,
        "dpl_07_plc_dcs_convergence_selection",
    ): ("bounded_dcs_plc_relation", evaluate_dpl_07_plc_dcs_convergence_selection),
    (
        DCS_PLC_TOPIC_ID,
        "dpl_08_dcs_sis_sil_boundary",
    ): ("bounded_dcs_plc_relation", evaluate_dpl_08_dcs_sis_sil_boundary),
    (
        PNEUMATIC_SIGNAL_ACTUATOR_TOPIC_ID,
        "psa_01_signal_vs_actuation_energy_separation",
    ): ("bounded_pneumatic_signal_actuator_relation", evaluate_psa_01_signal_vs_actuation_energy_separation),
    (
        PNEUMATIC_SIGNAL_ACTUATOR_TOPIC_ID,
        "psa_02_dcs_hart_positioner_hybrid_loop",
    ): ("bounded_pneumatic_signal_actuator_relation", evaluate_psa_02_dcs_hart_positioner_hybrid_loop),
    (
        PNEUMATIC_SIGNAL_ACTUATOR_TOPIC_ID,
        "psa_03_spring_return_stored_energy_failsafe",
    ): ("bounded_pneumatic_signal_actuator_relation", evaluate_psa_03_spring_return_stored_energy_failsafe),
    (
        PNEUMATIC_SIGNAL_ACTUATOR_TOPIC_ID,
        "psa_04_pneumatic_thrust_force_balance_limits",
    ): ("bounded_pneumatic_signal_actuator_relation", evaluate_psa_04_pneumatic_thrust_force_balance_limits),
    (
        PNEUMATIC_SIGNAL_ACTUATOR_TOPIC_ID,
        "psa_05_hazardous_area_protection_non_exclusivity",
    ): ("bounded_pneumatic_signal_actuator_relation", evaluate_psa_05_hazardous_area_protection_non_exclusivity),
    (
        PNEUMATIC_SIGNAL_ACTUATOR_TOPIC_ID,
        "psa_06_brownfield_modernization_and_utility_tradeoffs",
    ): ("bounded_pneumatic_signal_actuator_relation", evaluate_psa_06_brownfield_modernization_and_utility_tradeoffs),
    (
        PNEUMATIC_SIGNAL_ACTUATOR_TOPIC_ID,
        "psa_07_electric_fail_to_position_and_holistic_selection",
    ): ("bounded_pneumatic_signal_actuator_relation", evaluate_psa_07_electric_fail_to_position_and_holistic_selection),
    (
        PNEUMATIC_SIGNAL_ACTUATOR_TOPIC_ID,
        "psa_08_sis_esd_sil_verification_boundary",
    ): ("bounded_pneumatic_signal_actuator_relation", evaluate_psa_08_sis_esd_sil_verification_boundary),
    (
        ORIFICE_DP_FLOWMETER_TOPIC_ID,
        "odp_01_bernoulli_continuity_square_root_principle",
    ): ("bounded_orifice_dp_flowmeter_relation", evaluate_odp_01_bernoulli_continuity_square_root_principle),
    (
        ORIFICE_DP_FLOWMETER_TOPIC_ID,
        "odp_02_measurement_system_architecture_signal_chain",
    ): ("bounded_orifice_dp_flowmeter_relation", evaluate_odp_02_measurement_system_architecture_signal_chain),
    (
        ORIFICE_DP_FLOWMETER_TOPIC_ID,
        "odp_03_fluid_properties_density_viscosity_compensation",
    ): ("bounded_orifice_dp_flowmeter_relation", evaluate_odp_03_fluid_properties_density_viscosity_compensation),
    (
        ORIFICE_DP_FLOWMETER_TOPIC_ID,
        "odp_04_installation_straight_run_geometry_orientation",
    ): ("bounded_orifice_dp_flowmeter_relation", evaluate_odp_04_installation_straight_run_geometry_orientation),
    (
        ORIFICE_DP_FLOWMETER_TOPIC_ID,
        "odp_05_operating_range_turndown_low_flow_error",
    ): ("bounded_orifice_dp_flowmeter_relation", evaluate_odp_05_operating_range_turndown_low_flow_error),
    (
        ORIFICE_DP_FLOWMETER_TOPIC_ID,
        "odp_06_field_impulse_line_diagnostics_zero_check",
    ): ("bounded_orifice_dp_flowmeter_relation", evaluate_odp_06_field_impulse_line_diagnostics_zero_check),
    (
        ORIFICE_DP_FLOWMETER_TOPIC_ID,
        "odp_07_error_classification_and_sis_sil_boundary",
    ): ("bounded_orifice_dp_flowmeter_relation", evaluate_odp_07_error_classification_and_sis_sil_boundary),
    (
        FMEA_FTA_TOPIC_ID,
        "ff_01_fmea_definition_inductive_bottom_up",
    ): ("bounded_fmea_fta_relation", evaluate_ff_01_fmea_definition_inductive_bottom_up),
    (
        FMEA_FTA_TOPIC_ID,
        "ff_02_fmea_procedure_boundary_mode_effect_action",
    ): ("bounded_fmea_fta_relation", evaluate_ff_02_fmea_procedure_boundary_mode_effect_action),
    (
        FMEA_FTA_TOPIC_ID,
        "ff_03_function_signal_mode_cause_boundary",
    ): ("bounded_fmea_fta_relation", evaluate_ff_03_function_signal_mode_cause_boundary),
    (
        FMEA_FTA_TOPIC_ID,
        "ff_04_fta_definition_deductive_top_down_gates",
    ): ("bounded_fmea_fta_relation", evaluate_ff_04_fta_definition_deductive_top_down_gates),
    (
        FMEA_FTA_TOPIC_ID,
        "ff_05_fta_procedure_top_event_tree_evaluation",
    ): ("bounded_fmea_fta_relation", evaluate_ff_05_fta_procedure_top_event_tree_evaluation),
    (
        FMEA_FTA_TOPIC_ID,
        "ff_06_fmea_fta_application_differences",
    ): ("bounded_fmea_fta_relation", evaluate_ff_06_fmea_fta_application_differences),
    (
        FMEA_FTA_TOPIC_ID,
        "ff_07_complementary_use_and_lifecycle_reliability_boundary",
    ): ("bounded_fmea_fta_relation", evaluate_ff_07_complementary_use_and_lifecycle_reliability_boundary),
    (
        RBD_IMPORTANCE_REDUNDANCY_TOPIC_ID,
        "rir_01_rbd_success_logic_and_construction_procedure",
    ): ("bounded_rbd_importance_redundancy_relation", evaluate_rir_01_rbd_success_logic_and_construction_procedure),
    (
        RBD_IMPORTANCE_REDUNDANCY_TOPIC_ID,
        "rir_02_rbd_vs_fta_fmea_role_and_direction",
    ): ("bounded_rbd_importance_redundancy_relation", evaluate_rir_02_rbd_vs_fta_fmea_role_and_direction),
    (
        RBD_IMPORTANCE_REDUNDANCY_TOPIC_ID,
        "rir_03_function_mode_cause_effect_separation",
    ): ("bounded_rbd_importance_redundancy_relation", evaluate_rir_03_function_mode_cause_effect_separation),
    (
        RBD_IMPORTANCE_REDUNDANCY_TOPIC_ID,
        "rir_04_component_importance_measures_and_metrics",
    ): ("bounded_rbd_importance_redundancy_relation", evaluate_rir_04_component_importance_measures_and_metrics),
    (
        RBD_IMPORTANCE_REDUNDANCY_TOPIC_ID,
        "rir_05_improvement_priority_holistic_criteria",
    ): ("bounded_rbd_importance_redundancy_relation", evaluate_rir_05_improvement_priority_holistic_criteria),
    (
        RBD_IMPORTANCE_REDUNDANCY_TOPIC_ID,
        "rir_06_evidence_based_redundancy_and_voting_selection",
    ): ("bounded_rbd_importance_redundancy_relation", evaluate_rir_06_evidence_based_redundancy_and_voting_selection),
    (
        RBD_IMPORTANCE_REDUNDANCY_TOPIC_ID,
        "rir_07_redundancy_limits_ccf_and_verification_boundary",
    ): ("bounded_rbd_importance_redundancy_relation", evaluate_rir_07_redundancy_limits_ccf_and_verification_boundary),
    (
        TBM_CBM_PRIORITY_TOPIC_ID,
        "tbm_cbm_01_tbm_cbm_definition_and_trigger_basis",
    ): ("tbm_cbm_bounded_relation_policy", evaluate_tbm_cbm_01_tbm_cbm_definition_and_trigger_basis),
    (
        TBM_CBM_PRIORITY_TOPIC_ID,
        "tbm_cbm_02_failure_pattern_pf_interval_and_applicability",
    ): ("tbm_cbm_bounded_relation_policy", evaluate_tbm_cbm_02_failure_pattern_pf_interval_and_applicability),
    (
        TBM_CBM_PRIORITY_TOPIC_ID,
        "tbm_cbm_03_cost_structure_tradeoff_and_risk_comparison",
    ): ("tbm_cbm_bounded_relation_policy", evaluate_tbm_cbm_03_cost_structure_tradeoff_and_risk_comparison),
    (
        TBM_CBM_PRIORITY_TOPIC_ID,
        "tbm_cbm_04_asset_criticality_and_consequence_first_screening",
    ): ("tbm_cbm_bounded_relation_policy", evaluate_tbm_cbm_04_asset_criticality_and_consequence_first_screening),
    (
        TBM_CBM_PRIORITY_TOPIC_ID,
        "tbm_cbm_05_measurability_degradation_predictability_decision_logic",
    ): ("tbm_cbm_bounded_relation_policy", evaluate_tbm_cbm_05_measurability_degradation_predictability_decision_logic),
    (
        TBM_CBM_PRIORITY_TOPIC_ID,
        "tbm_cbm_06_priority_selection_procedure_and_evaluation_matrix",
    ): ("tbm_cbm_bounded_relation_policy", evaluate_tbm_cbm_06_priority_selection_procedure_and_evaluation_matrix),
    (
        TBM_CBM_PRIORITY_TOPIC_ID,
        "tbm_cbm_07_dynamic_feedback_monitoring_and_strategy_transition",
    ): ("tbm_cbm_bounded_relation_policy", evaluate_tbm_cbm_07_dynamic_feedback_monitoring_and_strategy_transition),
    (
        BATHTUB_CURVE_TOPIC_ID,
        "bt_01_bathtub_curve_three_regions_definition",
    ): ("bathtub_curve_bounded_relation_policy", evaluate_bt_01_bathtub_curve_three_regions_definition),
    (
        BATHTUB_CURVE_TOPIC_ID,
        "bt_02_early_failure_causes_and_burnin_commissioning",
    ): ("bathtub_curve_bounded_relation_policy", evaluate_bt_02_early_failure_causes_and_burnin_commissioning),
    (
        BATHTUB_CURVE_TOPIC_ID,
        "bt_03_random_failure_characteristics_and_countermeasures",
    ): ("bathtub_curve_bounded_relation_policy", evaluate_bt_03_random_failure_characteristics_and_countermeasures),
    (
        BATHTUB_CURVE_TOPIC_ID,
        "bt_04_wearout_failure_tbm_cbm_and_renewal",
    ): ("bathtub_curve_bounded_relation_policy", evaluate_bt_04_wearout_failure_tbm_cbm_and_renewal),
    (
        BATHTUB_CURVE_TOPIC_ID,
        "bt_05_cbm_tbm_observability_and_life_prerequisites",
    ): ("bathtub_curve_bounded_relation_policy", evaluate_bt_05_cbm_tbm_observability_and_life_prerequisites),
    (
        BATHTUB_CURVE_TOPIC_ID,
        "bt_06_holistic_strategy_selection_and_ccf_constraints",
    ): ("bathtub_curve_bounded_relation_policy", evaluate_bt_06_holistic_strategy_selection_and_ccf_constraints),
    (
        BATHTUB_CURVE_TOPIC_ID,
        "bt_07_operational_support_spares_obsolescence_and_feedback",
    ): ("bathtub_curve_bounded_relation_policy", evaluate_bt_07_operational_support_spares_obsolescence_and_feedback),
    (
        PROCESS_DEAD_TIME_TOPIC_ID,
        "dt_01_dead_time_definition_and_transfer_model",
    ): ("process_dead_time_bounded_relation_policy", evaluate_dt_01_dead_time_definition_and_transfer_model),
    (
        PROCESS_DEAD_TIME_TOPIC_ID,
        "dt_02_dead_time_generation_sources_in_control_loop",
    ): ("process_dead_time_bounded_relation_policy", evaluate_dt_02_dead_time_generation_sources_in_control_loop),
    (
        PROCESS_DEAD_TIME_TOPIC_ID,
        "dt_03_stability_phase_lag_and_performance_degradation",
    ): ("process_dead_time_bounded_relation_policy", evaluate_dt_03_stability_phase_lag_and_performance_degradation),
    (
        PROCESS_DEAD_TIME_TOPIC_ID,
        "dt_04_process_and_hardware_dead_time_reduction",
    ): ("process_dead_time_bounded_relation_policy", evaluate_dt_04_process_and_hardware_dead_time_reduction),
    (
        PROCESS_DEAD_TIME_TOPIC_ID,
        "dt_05_smith_predictor_dead_time_compensation",
    ): ("process_dead_time_bounded_relation_policy", evaluate_dt_05_smith_predictor_dead_time_compensation),
    (
        PROCESS_DEAD_TIME_TOPIC_ID,
        "dt_06_advanced_control_strategies_ff_cascade_mpc",
    ): ("process_dead_time_bounded_relation_policy", evaluate_dt_06_advanced_control_strategies_ff_cascade_mpc),
    (
        PROCESS_DEAD_TIME_TOPIC_ID,
        "dt_07_field_verification_and_robustness_boundaries",
    ): ("process_dead_time_bounded_relation_policy", evaluate_dt_07_field_verification_and_robustness_boundaries),
    (
        DP_CALIBRATION_TOPIC_ID,
        "dpc_01_calibration_purpose_and_lrv_urv_output_mapping",
    ): ("dp_calibration_bounded_relation_policy", evaluate_dpc_01_calibration_purpose_and_lrv_urv_output_mapping),
    (
        DP_CALIBRATION_TOPIC_ID,
        "dpc_02_calibration_loop_circuit_and_reference_equipment",
    ): ("dp_calibration_bounded_relation_policy", evaluate_dpc_02_calibration_loop_circuit_and_reference_equipment),
    (
        DP_CALIBRATION_TOPIC_ID,
        "dpc_03_pre_calibration_isolation_manifold_and_venting",
    ): ("dp_calibration_bounded_relation_policy", evaluate_dpc_03_pre_calibration_isolation_manifold_and_venting),
    (
        DP_CALIBRATION_TOPIC_ID,
        "dpc_04_five_point_upscale_downscale_linearity_hysteresis",
    ): ("dp_calibration_bounded_relation_policy", evaluate_dpc_04_five_point_upscale_downscale_linearity_hysteresis),
    (
        DP_CALIBRATION_TOPIC_ID,
        "dpc_05_zero_span_trim_and_smart_transmitter_distinction",
    ): ("dp_calibration_bounded_relation_policy", evaluate_dpc_05_zero_span_trim_and_smart_transmitter_distinction),
    (
        DP_CALIBRATION_TOPIC_ID,
        "dpc_06_as_found_as_left_records_traceability_and_restoration",
    ): ("dp_calibration_bounded_relation_policy", evaluate_dpc_06_as_found_as_left_records_traceability_and_restoration),
    # Power electronics switching devices (Ch.2)
    (PSW_TOPIC_ID, "power_semiconductor_switching_device_characteristics_a01"): ("power_electronics_bounded_relation_policy", evaluate_psw_a01),
    (PSW_TOPIC_ID, "power_semiconductor_switching_device_characteristics_a02"): ("power_electronics_bounded_relation_policy", evaluate_psw_a02),
    (PSW_TOPIC_ID, "power_semiconductor_switching_device_characteristics_a03"): ("power_electronics_bounded_relation_policy", evaluate_psw_a03),
    (PSW_TOPIC_ID, "power_semiconductor_switching_device_characteristics_a04"): ("power_electronics_bounded_relation_policy", evaluate_psw_a04),
    (PSW_TOPIC_ID, "power_semiconductor_switching_device_characteristics_a05"): ("power_electronics_bounded_relation_policy", evaluate_psw_a05),
    (PSW_TOPIC_ID, "power_semiconductor_switching_device_characteristics_a06"): ("power_electronics_bounded_relation_policy", evaluate_psw_a06),
    (PSW_TOPIC_ID, "power_semiconductor_switching_device_characteristics_a07"): ("power_electronics_bounded_relation_policy", evaluate_psw_a07),
    # Rectifier & commutation overlap (Ch.3)
    (RSC_TOPIC_ID, "rectifier_source_inductance_commutation_overlap_a01"): ("power_electronics_bounded_relation_policy", evaluate_rsc_a01),
    (RSC_TOPIC_ID, "rectifier_source_inductance_commutation_overlap_a02"): ("power_electronics_bounded_relation_policy", evaluate_rsc_a02),
    (RSC_TOPIC_ID, "rectifier_source_inductance_commutation_overlap_a03"): ("power_electronics_bounded_relation_policy", evaluate_rsc_a03),
    (RSC_TOPIC_ID, "rectifier_source_inductance_commutation_overlap_a04"): ("power_electronics_bounded_relation_policy", evaluate_rsc_a04),
    (RSC_TOPIC_ID, "rectifier_source_inductance_commutation_overlap_a05"): ("power_electronics_bounded_relation_policy", evaluate_rsc_a05),
    (RSC_TOPIC_ID, "rectifier_source_inductance_commutation_overlap_a06"): ("power_electronics_bounded_relation_policy", evaluate_rsc_a06),
    (RSC_TOPIC_ID, "rectifier_source_inductance_commutation_overlap_a07"): ("power_electronics_bounded_relation_policy", evaluate_rsc_a07),
    # Power electronics waveform / RMS / Fourier foundations (Ch.1)
    (PEWF_TOPIC_ID, "pewf_01_power_electronics_conversion_definition_and_four_categories"): ("power_electronics_bounded_relation_policy", evaluate_pewf_01),
    (PEWF_TOPIC_ID, "pewf_02_average_value_vs_rms_definition_and_physical_meaning"): ("power_electronics_bounded_relation_policy", evaluate_pewf_02),
    (PEWF_TOPIC_ID, "pewf_03_rms_thermal_power_and_current_rating_significance"): ("power_electronics_bounded_relation_policy", evaluate_pewf_03),
    (PEWF_TOPIC_ID, "pewf_04_nonsinusoidal_fourier_series_dc_fundamental_harmonics"): ("power_electronics_bounded_relation_policy", evaluate_pewf_04),
    (PEWF_TOPIC_ID, "pewf_05_fourier_analysis_power_loss_and_filter_design_application"): ("power_electronics_bounded_relation_policy", evaluate_pewf_05),
    # Non-isolated DC-DC converters (Ch.4)
    (DCDC_TOPIC_ID, "dcdc_01_topology_classification_and_steady_state_assumptions"): ("power_electronics_bounded_relation_policy", evaluate_dcdc_01),
    (DCDC_TOPIC_ID, "dcdc_02_inductor_capacitor_volt_second_and_current_second_balance"): ("power_electronics_bounded_relation_policy", evaluate_dcdc_02),
    (DCDC_TOPIC_ID, "dcdc_03_buck_converter_ccm_and_dcm_voltage_gain"): ("power_electronics_bounded_relation_policy", evaluate_dcdc_03),
    (DCDC_TOPIC_ID, "dcdc_04_boost_converter_ccm_and_dcm_voltage_gain"): ("power_electronics_bounded_relation_policy", evaluate_dcdc_04),
    (DCDC_TOPIC_ID, "dcdc_05_buck_boost_and_cuk_converter_polarity_and_gain"): ("power_electronics_bounded_relation_policy", evaluate_dcdc_05),
    (DCDC_TOPIC_ID, "dcdc_06_buck_inductor_ripple_ratio_and_ccm_bcm_design"): ("power_electronics_bounded_relation_policy", evaluate_dcdc_06),
    (DCDC_TOPIC_ID, "dcdc_07_output_capacitor_ripple_and_component_ratings"): ("power_electronics_bounded_relation_policy", evaluate_dcdc_07),
    # Voltage source inverters (Ch.6)
    (VSI_TOPIC_ID, "vsi_01_vsi_csi_dc_link_and_half_bridge_operation"): ("power_electronics_bounded_relation_policy", evaluate_vsi_01),
    (VSI_TOPIC_ID, "vsi_02_rl_load_response_and_time_constant"): ("power_electronics_bounded_relation_policy", evaluate_vsi_02),
    (VSI_TOPIC_ID, "vsi_03_square_wave_vs_spwm_modulation_and_overmodulation"): ("power_electronics_bounded_relation_policy", evaluate_vsi_03),
    (VSI_TOPIC_ID, "vsi_04_three_phase_six_step_conduction_and_voltage_relations"): ("power_electronics_bounded_relation_policy", evaluate_vsi_04),
    (VSI_TOPIC_ID, "vsi_05_space_vector_pwm_svpwm_synthesis"): ("power_electronics_bounded_relation_policy", evaluate_vsi_05),
    (VSI_TOPIC_ID, "vsi_06_selective_harmonic_elimination_she_and_triplen_boundary"): ("power_electronics_bounded_relation_policy", evaluate_vsi_06),
    (VSI_TOPIC_ID, "vsi_07_vsi_current_control_methods"): ("power_electronics_bounded_relation_policy", evaluate_vsi_07),
    # Renewable energy power conversion & ESS (Ch.9)
    (REP_TOPIC_ID, "rep_01_wind_power_betz_limit_tsr_and_pitch_control"): ("power_electronics_bounded_relation_policy", evaluate_rep_01),
    (REP_TOPIC_ID, "rep_02_wind_generator_pmsg_dfig_and_power_conversion"): ("power_electronics_bounded_relation_policy", evaluate_rep_02),
    (REP_TOPIC_ID, "rep_03_pv_characteristics_and_mppt_po_inccond"): ("power_electronics_bounded_relation_policy", evaluate_rep_03),
    (REP_TOPIC_ID, "rep_04_mppt_converter_stage_and_duty_ratio_control"): ("power_electronics_bounded_relation_policy", evaluate_rep_04),
    (REP_TOPIC_ID, "rep_05_fuel_cell_electrochemistry_types_and_power_conditioning"): ("power_electronics_bounded_relation_policy", evaluate_rep_05),
    (REP_TOPIC_ID, "rep_06_ess_bms_pcs_pms_hierarchy_and_roles"): ("power_electronics_bounded_relation_policy", evaluate_rep_06),
    (REP_TOPIC_ID, "rep_07_ess_bidirectional_dc_dc_and_grid_tie_inverter_integration"): ("power_electronics_bounded_relation_policy", evaluate_rep_07),
    # Inverter motor drive harmonics & EMI
    (IMHE_TOPIC_ID, "imhe_01_harmonic_generation_rectifier_and_pwm_switching"): ("inverter_harmonics_emi_bounded_relation_policy", evaluate_imhe_01),
    (IMHE_TOPIC_ID, "imhe_02_emi_generation_high_dvdt_didt_and_common_mode"): ("inverter_harmonics_emi_bounded_relation_policy", evaluate_imhe_02),
    (IMHE_TOPIC_ID, "imhe_03_coupling_paths_conducted_inductive_capacitive_radiated"): ("inverter_harmonics_emi_bounded_relation_policy", evaluate_imhe_03),
    (IMHE_TOPIC_ID, "imhe_04_motor_and_power_system_impacts"): ("inverter_harmonics_emi_bounded_relation_policy", evaluate_imhe_04),
    (IMHE_TOPIC_ID, "imhe_05_instrumentation_comm_control_malfunction_impacts"): ("inverter_harmonics_emi_bounded_relation_policy", evaluate_imhe_05),
    (IMHE_TOPIC_ID, "imhe_06_source_and_modulation_filter_mitigation"): ("inverter_harmonics_emi_bounded_relation_policy", evaluate_imhe_06),
    (IMHE_TOPIC_ID, "imhe_07_wiring_shielding_grounding_emc_installation_mitigation"): ("inverter_harmonics_emi_bounded_relation_policy", evaluate_imhe_07),
    (IMHE_TOPIC_ID, "imhe_08_standards_and_quantitative_criteria"): ("inverter_harmonics_emi_bounded_relation_policy", evaluate_imhe_08),
}


@dataclass(frozen=True)
class AnchorDomainPolicyResult:
    status: str
    evidence_mode: str | None = None
    clear_spans: bool = False
    clear_spans_on_missing: bool = False
    spans: list[dict[str, int]] | None = None
    metadata: dict[str, Any] | None = None


def apply_anchor_domain_policy(
    topic_id: str,
    anchor_id: str,
    answer_text: str,
    base_status: str,
) -> AnchorDomainPolicyResult | None:
    """Apply registered domain policy for (topic_id, anchor_id), if any."""
    key = (topic_id, anchor_id)
    status = base_status
    evidence_mode: str | None = None
    clear_spans = False
    clear_spans_on_missing = False
    spans: list[dict[str, int]] | None = None
    metadata: dict[str, Any] | None = None
    matched_any = False

    bounded = BOUNDED_RELATION_POLICIES.get(key)
    if bounded is not None:
        evidence_mode, evaluator = bounded
        status = evaluator(answer_text)
        clear_spans_on_missing = True
        matched_any = True

    bounded_span = BOUNDED_SPAN_RELATION_POLICIES.get(key)
    if bounded_span is not None:
        evidence_mode, span_evaluator = bounded_span
        if topic_id == RBD_IMPORTANCE_REDUNDANCY_TOPIC_ID:
            detail = evaluate_rir_anchor_detailed(anchor_id, answer_text)
            status = detail["status"]
            spans = detail["spans"]
            metadata = {
                key_name: detail[key_name]
                for key_name in (
                    "evidence_level",
                    "concept_detected",
                    "technical_correctness",
                    "detected_terms",
                    "sub_evidence",
                    "asr_candidates_used",
                    "evidence_recall_notes",
                )
            }
        else:
            status, spans = span_evaluator(answer_text)
        clear_spans_on_missing = True
        matched_any = True

    if topic_id == TEMPERATURE_ERROR_TOPIC_ID:
        misconception = evaluate_temperature_error_misconception(anchor_id, answer_text)
        if misconception is not None:
            status, spans = misconception
            evidence_mode = "bounded_temperature_error_misconception_guard"
            clear_spans_on_missing = True
            matched_any = True

    if topic_id in CONTROL_DYNAMICS_MISCONCEPTION_TOPICS:
        misconception = evaluate_control_dynamics_misconception(topic_id, anchor_id, answer_text)
        if misconception is not None:
            status, spans = misconception
            evidence_mode = "bounded_control_dynamics_misconception_guard"
            clear_spans_on_missing = True
            matched_any = True
        else:
            precision = evaluate_damping_definition_precision(topic_id, anchor_id, answer_text, status)
            if precision is not None:
                status, spans = precision
                evidence_mode = "bounded_damping_definition_precision_guard"
                clear_spans_on_missing = True
                matched_any = True

    if topic_id == PID_TUNING_TOPIC_ID:
        upgraded = evaluate_pid_tuning_evidence(anchor_id, answer_text, status)
        if upgraded is not None:
            status, spans = upgraded
            evidence_mode = "bounded_pid_tuning_relation"
            clear_spans_on_missing = True
            matched_any = True

    if topic_id == FIELDBUS_TOPIC_ID:
        misconception = evaluate_fieldbus_misconception(anchor_id, answer_text)
        if misconception is not None:
            status, spans = misconception
            evidence_mode = "bounded_fieldbus_misconception_guard"
            clear_spans_on_missing = True
            matched_any = True

    if topic_id == PROCESS_CONTROL_LOOP_TOPIC_ID:
        upgraded = evaluate_process_control_loop_evidence(anchor_id, answer_text, status)
        if upgraded is not None:
            status, spans = upgraded
            evidence_mode = "bounded_process_control_loop_relation"
            clear_spans_on_missing = True
            matched_any = True

    if topic_id == ELECTROMECHANICAL_ANALOGY_TOPIC_ID:
        upgraded = evaluate_electromechanical_analogy_evidence(anchor_id, answer_text, status)
        if upgraded is not None:
            status, spans = upgraded
            evidence_mode = "bounded_electromechanical_analogy_relation"
            clear_spans_on_missing = True
            matched_any = True

    if topic_id == CAVITATION_FLASHING_TOPIC_ID:
        upgraded = evaluate_cavitation_flashing_evidence(anchor_id, answer_text, status)
        if upgraded is not None:
            status, spans = upgraded
            evidence_mode = "bounded_cavitation_flashing_relation"
            clear_spans_on_missing = True
            matched_any = True

    if topic_id == CV_KV_SIZING_TOPIC_ID:
        precision = evaluate_cv_kv_sizing_precision(anchor_id, answer_text, status)
        if precision is not None:
            status, spans = precision
            evidence_mode = "bounded_cv_kv_sizing_precision_guard"
            clear_spans_on_missing = True
            matched_any = True

    if topic_id == HAZOP_LOPA_TOPIC_ID:
        upgraded = evaluate_hazop_lopa_sis_evidence(anchor_id, answer_text, status)
        if upgraded is not None:
            status, spans = upgraded
            evidence_mode = "bounded_hazop_lopa_sis_relation"
            clear_spans_on_missing = True
            matched_any = True

    if topic_id == IIOT_SMART_FACTORY_TOPIC_ID:
        upgraded = evaluate_iiot_smart_factory_evidence(anchor_id, answer_text, status)
        if upgraded is not None:
            status, spans = upgraded
            evidence_mode = "bounded_iiot_smart_factory_relation"
            clear_spans_on_missing = True
            matched_any = True

    rejected_pattern = REJECTED_CLAUSE_POLICIES.get(key)
    if rejected_pattern is not None and any(
        rejected_pattern.fullmatch(_normalize(clause))
        for clause in re.split(r"[.!?。\n]+", answer_text)
    ):
        status = "MISSING"
        clear_spans = True
        matched_any = True

    if not matched_any:
        return None
    return AnchorDomainPolicyResult(
        status=status,
        evidence_mode=evidence_mode,
        clear_spans=clear_spans,
        clear_spans_on_missing=clear_spans_on_missing,
        spans=spans,
        metadata=metadata,
    )
