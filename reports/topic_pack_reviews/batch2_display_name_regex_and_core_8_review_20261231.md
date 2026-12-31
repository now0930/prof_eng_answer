# Batch 2 Display Name, Bounded Regex, and CORE_MUST_PREPARE 8-Pack AI Review (2026-12-31)

## Managed `topic_status.v2` Packs Reviewed
1. `industrial_ethernet_opcua_interoperability` (2 greedy `.*` patterns bounded to `[^.,;\n]{0,24}` with trailing Korean negation lookahead)
2. `industrial_wireless_hart_isa100` (1 greedy `.*` pattern bounded to `[^.,;\n]{0,24}` / `[^.,;\n]{0,16}` with trailing Korean negation lookahead)
3. `dp_transmitter_manifold_bleed_pressure_test_pulsation_isolation` (2 bounded, negation-safe deterministic fatal rules added: `dp_man_e001_bleed_with_process_open`, `dp_man_e002_equalizer_open_in_normal_op`)

## Companion Changes in Same PR
- Restored copy-pasted `llm_profile.display_name` (and `deterministic_checks.topic_name` on `plc_dcs_scada_...`) on `bode_frequency_response_stability_margin_bandwidth` and `plc_dcs_scada_remote_io_architecture_redundancy_availability_reliability`.
- Bounded all remaining 26 greedy `.*` patterns across `pid_controller_tuning_sequence_gain_effects`, `second_order_lag_response_by_damping_ratio`, and `temperature_measurement_error_heat_transfer`, and fixed 5 unmatched `examples_or_patterns` in `pid_controller_tuning_sequence_gain_effects`.
- Added 14 bounded deterministic fatal rules across 7 unmanaged `CORE_MUST_PREPARE` packs (`control_valve_cavitation_...`, `balanced_trim_...`, `control_valve_fluid_forces_...`, `control_valve_gas_sizing_...`, `control_valve_noise_...`, `control_valve_severe_service_...`, `final_control_element_sil_sis_...`).

## Verification Basis
- All existing `fact_anchor.json`, `model_answer.json`, `topic_importance.json`, `llm_profile`, and `score_policy` rules preserved.
- Zero regex matches against own-pack `fact_anchor.json` statements and non-misconception `model_answer.json` strings.
- Zero greedy `.*` patterns and 100% matching `examples_or_patterns` across all enabled packs.
- Review method: `ai` (`gemini-4-neon`).

## Status Separation (Issue #32 v1.1)
- Semantic accuracy on real learner submissions: `NOT_ESTABLISHED`
- Human final Fact approval / production deployment: `NOT_RUN`
