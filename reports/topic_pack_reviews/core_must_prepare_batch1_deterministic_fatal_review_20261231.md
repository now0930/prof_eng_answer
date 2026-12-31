# CORE_MUST_PREPARE Batch 1 Deterministic Fatal Checks AI Review (2026-12-31)

## Scope
- `fluid_power_hydraulic_pneumatic_systems_circuit_principles_selection` (managed `topic_status.v2` pack; 2 bounded deterministic fatal rules added)
- Plus 9 unmanaged `CORE_MUST_PREPARE` packs in the same PR (`bode_frequency_response_stability_margin_bandwidth`, `nyquist_stability_criterion_gain_phase_margin`, `routh_hurwitz_stability_criterion_gain_range`, `lead_lag_compensator_phase_margin_steady_state_error`, `control_valve_sizing_cv_kv_reynolds_liquid_selection`, `control_valve_deadband_stiction_response_time_positioner_dynamic_performance`, `control_valve_types_globe_rotary_body_actuator_selection`, `hazop_lopa_ipl_risk_reduction_sil_target_allocation`, `hipps_overpressure_protection_relief_system_2oo3_1oo2_architecture`).

## Review Basis (`fluid_power_hydraulic_pneumatic_systems_circuit_principles_selection`)
- Preserved all existing `fact_anchor.json`, `model_answer.json`, `topic_importance.json`, `llm_profile`, and `topic_aliases`.
- Added 2 strictly bounded, Korean-negation-safe deterministic rules grounded directly in existing `llm_profile.fatal_conditions`:
  1. `fluid_power_e001_hydraulic_uses_gas`: detects claims that hydraulic systems use gas/compressed air as their working fluid.
  2. `fluid_power_e002_pneumatic_uses_liquid`: detects claims that pneumatic systems use liquid oil as their working fluid.
- Verified 0 regex matches against own-pack `fact_anchor.json` statements and non-misconception `model_answer.json` strings.
- Verified 3-way precision (misconception triggers, negation suppressed, correct statement not triggered) via `tests/test_core_must_prepare_deterministic_fatal_batch1.py`.

## Verification Status (Issue #32 v1.1)
- Review method: `ai` (`gemini-4-neon`)
- Semantic accuracy on real learner submissions: `NOT_ESTABLISHED`
- Human final Fact approval / production deployment: `NOT_RUN`
