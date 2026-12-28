# Topic Pack Review Report: voltage_source_inverter_half_bridge_three_phase_pwm (2026-12-28)

- Topic ID: `voltage_source_inverter_half_bridge_three_phase_pwm`
- Reviewer: `gemini-4-neon` (delegated AI review)
- Primary Sources:
  - 『원리로 이해하는 전력전자공학 2판』 Chapter 6 (6.1~6.2, 6.4)
  - Mohan, Undeland & Robbins, *Power Electronics: Converters, Applications, and Design*
  - Rashid, *Power Electronics: Circuits, Devices, and Applications*

## Source Alignment & Scope Boundary Verification
- **기존 Topic 경계**: `power_electronics_converters_motor_drive_control`의 7개 exclusive 대표 문항(특히 VSI/CSI·PWM 일반 비교 문항)을 침범하지 않도록 하프 브리지 RL 응답·SPWM/과변조·3상 6-스텝 전압관계·SVPWM·SHE·전류제어 심화 문항에 한정했다.
- **수식/경계 정확성**: 극전압 $V_{dc}/2$, 선간전압 RMS $\sqrt{2/3}V_{dc}$, 선간 기본파 RMS $(\sqrt{6}/\pi)V_{dc}$ 구분 및 선간전압 vs 극전압 3배수 고조파 경계를 명시했다.
- **온톨로지 비충돌**: `keywords`/`core_terms`와 `engineering_concepts.json` exact alias 충돌 0건.
- **Fact Anchors (7건)**: `vsi_01`~`vsi_07`.
- **오답·과장 규칙 (4건)**: `VSI-E001`~`VSI-E004` 및 인용·부정 가드를 반영했다.

## Decision
- **APPROVED** for Topic Pack source registration and generated rubric bank promotion (`fact_registry` 승격은 별도 1차 출처 정밀 대조 후 진행).
