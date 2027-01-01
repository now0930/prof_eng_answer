# Topic Pack Review Report: inverter_motor_drive_harmonics_emi_causes_impacts_mitigation (2027-01-02, v4)

- Topic ID: `inverter_motor_drive_harmonics_emi_causes_impacts_mitigation`
- Reviewer: `copilot-cli-auto` (delegated AI review)
- Review method: `ai`
- Revision: `4`
- Source:
  - https://now0930.pe.kr/wordpress/harmonics-induction-motor-ieee519-thd-tdd-20270101/
  - Article title: 전력계통 고조파가 유도전동기 인버터 구동에 미치는 영향과 IEEE 519-2022의 THD·TDD 관리 기준
  - HTML SHA-256 at review time: `ccf8a3a0d051958d121865c7906a3626c4ba68d56ac45f0e9c40ff85d2edc473`

## Source-to-Topic comparison
- Existing Topic owns inverter input harmonics, PWM harmonics, EMI coupling, motor/system impacts, mitigation and IEEE/IEC quantitative criteria.
- The supplied article directly supplements existing facts rather than introducing a separate Topic owner:
  - 5th harmonic is negative-sequence and creates a reverse field/braking torque.
  - 7th harmonic is positive-sequence and creates a forward field; both have higher relative slip and additional loss/torque ripple.
  - 6th harmonic is zero-sequence in a balanced three-phase system but is not a normal characteristic harmonic of a six-pulse rectifier and should not be treated as the primary neutral-current source.
  - THD uses the present fundamental RMS value, while TDD uses maximum demand load current.
  - IEEE 519-2022 evaluation is performed at PCC and considers voltage THD, individual voltage harmonics, current TDD and individual current harmonics.
- No duplicate owner was created. Three-phase PWM and 6-step/SPWM/SVPWM/SHE theory remains with `voltage_source_inverter_half_bridge_three_phase_pwm`; general grounding and UPS/ground-loop diagnosis remains with `instrumentation_power_grounding_shielding_ups_ground_loop_emc`.

## Bounded changes
- Added the 5th/6th/7th sequence and field-direction distinction to existing `imhe_01` and `imhe_04` accepted explanations.
- Added THD/TDD denominator and PCC evaluation-principle explanations to existing `imhe_08`.
- Added the supplied WordPress article as an unverified Master source reference and learning-source candidate.
- Updated model-answer high-score points, topic importance unlock conditions and revision notes.
- Numeric voltage/TDD limit tables were not promoted as new mandatory facts because direct clause-level verification of the primary standard edition was not included in this change.

## Excluded or held claims
- The article's concrete IEEE 519 limit tables remain scoped/verification-dependent and are not asserted as newly promoted general-scoring facts.
- A new fatal or major rule was not added for 5th/6th/7th classification; existing characteristic-harmonic and positive-sequence overspeed rules remain the scoring boundary.
- No claim that 6th harmonic is a normal six-pulse characteristic harmonic was added.

## Decision
- APPROVED as a learning/content update to the existing Topic Pack after source hash, schema, focused validation and release validation pass.
- Human reviewer confirmation is still recommended before changing canonical Fact scoring or promoting additional numeric standard limits.
