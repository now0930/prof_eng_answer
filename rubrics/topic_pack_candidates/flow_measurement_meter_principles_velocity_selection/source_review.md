# DP-flow impulse-line diagnostic candidate source review

Base: 2341a1cfe8d5ba83e79961aa28a53b8c26c7c67b. Scope: existing flow_measurement_meter_principles_velocity_selection; no new runtime authority. Review type: GPT-6.2 source-grounded candidate review, not an official approval transaction. No private study text, user answer, session, score or provider payload is included.

## Independent public evidence

- [Yokogawa, Impulse Line Blocking Diagnosis](https://www.yokogawa.com/library/resources/application-notes/impulse-line-blocking-diagnosis/), Introduction and Impulse-line-blocking Diagnostic Technique (1)–(2), Note. Describes pressure conveyance, fluctuation changes in DP and individually sensed static pressure, flow dependence and a low-viscosity-liquid limitation of its specific implementation.
- [Emerson, How to Setup Plugged Impulse Line Diagnostics](https://www.emersonautomationexperts.com/2018/measurement-instrumentation/howto-setup-plugged-impulse-line-diagnostics/), 2018-05-14, statistical process monitoring and learned baseline. CV is a DP-flow application example, not a requirement for every instrument.
- [Emerson, Rosemount 3051S Reference Manual](https://www.emerson.com/is/content/emerson/en/measurement-instrumentation/technical/products/pressure/documents/doc-rosemount-3051s-00809-0100-4801.pdf), 00809-0100-4801, December 2025, §7.1.3 pp. 139–142 (text inspected; page-image retrieval failed). Defines CV as standard deviation divided by mean and lists non-blockage causes of changes; individual side localization is not guaranteed by this diagnostic. The specific March 2018 technical note was not independently retrieved in full; do not claim verification of its particular filter or product details.
- Elementary calculation under constant trapped pressure and constant head: with actual ΔP=PH−PL, the single-side error is PH(t0)−PH(t) or PL(t)−PL(t0). Both-side reading is constant only in that idealization. For positive ΔP with unchanged K and density, the existing square-root formula yields the corresponding flow indication. Common-mode cancellation follows subtraction of equal components. No assumed sign of subsequent pressure change. CV near zero mean is ill-conditioned by its definition.

## Candidate dispositions

- `flow_dp_impulse_line_blockage_response`: general bounded core candidate; pressure transmission and conditional dynamic response; review partial blockage attenuation separately. Runtime admission: pending.
- `flow_dp_impulse_line_blockage_single_side_error`: general bounded core candidate; calculation from signed DP definition; no universal error direction. Runtime admission: pending.
- `flow_dp_impulse_line_blockage_both_side_error`: general bounded core candidate; same calculation, idealized trapped pressure. Runtime admission: pending.
- `flow_dp_impulse_line_diagnostic_pressure_variation`: general bounded core candidate; Yokogawa static/DP fluctuation comparison and Emerson baseline; sensor availability and stable conditions. Runtime admission: pending.
- `flow_dp_impulse_line_blockage_common_mode`: explicit-demand or application candidate; algebraic common-mode cancellation; do not universalize direction. Runtime admission: pending.
- `flow_dp_impulse_line_diagnostic_cv`: explicit-demand or application candidate; Emerson §7.1.3 and ratio calculation; optional only. Runtime admission: pending.
- `flow_dp_impulse_line_diagnostic_limits`: explicit-demand or application candidate; both first-party sources; instrument capability and process causes bound inference. Runtime admission: pending.
- `flow_dp_impulse_line_diagnostic_baseline`: explicit-demand or application candidate; Emerson learned and verified baseline; no fixed settings. Runtime admission: pending.

## Ownership and excluded facts

Compared inventory paths and detailed adjacent anchors: pressure_measurement_sensor_bourdon_diaphragm_piezoresistive_dp_selection_error / impulse_line_installation_error owns generic installation; dp_transmitter_manifold_bleed_pressure_test_pulsation_isolation owns isolation/test hardware; differential_pressure_level_measurement_density_compensation_wet_leg_dry_leg_remote_seal_error has dp_level_impulse_line_blockage_leak_bubble and dp_level_impulse_line_freezing_and_heat_tracing excluded from general scoring. Do not remove those exclusions or transfer identical claims. Existing flow_dp_primary_element_conditions and flow_dp_conversion_conditions own conversion principles, referenced conceptually only for blockage questions. Do not demand the entire meter-principle contract for a diagnostic question.

## Integration checklist (not run)

1. Inspect candidate vs canonical source, resolve overlap and review independently; only admit verified generic facts. Keep product-specific parameters, unverified filter settings and fixed alarm thresholds out of general scoring.
2. Use the existing managed approval workflow, approved Fact Registry format and current source-hash mechanism. The candidate pack is not a scoring input. Do not hand-edit generated banks, bypass exclusions, fabricate reviewer identity or promote by editing metadata.
3. Review `proposed_ontology_mapping.json` against existing concepts and predicates; implement bounded canonical claim/evidence mappings and test exact positive, negative, partial and conditional natural-language claims. Do not treat keyword hits as semantic proof; do not add unconditional fatal rules or infer missing conditions. Preserve existing A/B/C and bounded D/E.
4. Verify exact and paraphrased symptom+diagnostic questions, generic DP flow, DP level, pressure installation, diagnostic-only and combined questions; valid/partial/wrong/uncertain statements, no duplicate scoring. Verify formula variants and genuine linear misconception. Keep old scope HOLD regressions for absent/unapproved mappings; add active-scope regression after admission. CV optional for general question, mandatory only if explicitly requested. Use only synthetic fixtures in Git; actual replay stays private.
5. In isolated checkout: run managed approve-topic (actual reviewer identity and report), validate-all, full validate-topic-pack-release --all with official generation as required, generated freshness, non-promote release gate and complete offline pytest. Report real counts and SHA. Regrade privately after validated deployment, preserving original result. No main merge or service restart authorized here.

Validation: source candidate review performed; local repository clone unavailable (DNS); pytest, approval, generated rebuild, registry admission and real replay NOT_RUN.
