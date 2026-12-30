# 계장 전원·접지·차폐·UPS·Ground Loop·EMC 진단 및 대책

## 1. Topic identity

- Topic ID: `instrumentation_power_grounding_shielding_ups_ground_loop_emc`
- Criterion: `IC-2027-W-2-6`
- Lane: `SOFTWARE_LLM_LANE_A`
- Focus: 계장 전원·설치·환경·하드웨어·전자오차 중 전원/접지 ownership
- Primary Question Type: `DIAGNOSIS_ACTION`
- Difficulty: `FIELD_APPLICATION`
- Historical frequency: 사용하지 않음

## 2. 출제 의도

이 Topic은 접지 종류를 나열하는 문제가 아니다. 계장 신호가 불안정하거나 noise가 유입되는 현장에서 전원 품질, 기준전위, 접지·본딩, cable shield, ground loop, UPS와 EMC coupling path를 분리 진단하고 안전한 개선대책을 제시할 수 있는지를 평가한다.

핵심 답안 chain은 다음과 같다.

`전원·기준전위 → 접지·본딩 → 차폐·coupling path → ground-loop/EMI evidence → UPS·EMC 대책 → 현장 재검증`

## 3. 전원 품질과 기준전위

계장 전원 문제는 nominal voltage만 확인해서는 부족하다. Voltage sag, interruption, transient, harmonic/noise, source transfer와 DC distribution voltage drop이 실제 신호 이상 시점과 연결되는지 확인해야 한다.

Protective earth(PE)는 감전과 고장전류 안전 경로이다. Signal/reference ground는 측정 및 신호의 기준전위이다. 두 기능을 구분해야 하며 noise 저감을 이유로 PE를 임의 해제하는 것은 허용되지 않는다.

Equipotential bonding은 설비 간 전위차와 공통 임피던스를 줄인다. 고주파에서는 저항뿐 아니라 inductance가 중요하므로 짧고 낮은 임피던스의 접속 경로가 중요하다.

## 4. Single-point와 multi-point grounding

Single-point grounding은 저주파 회로에서 불필요한 loop current를 줄이는 데 유리할 수 있다. 그러나 설비 규모가 커지고 주파수가 높아지면 긴 접지선의 inductive impedance 때문에 등전위 유지가 어려워질 수 있다.

Multi-point grounding은 고주파 EMC에서 낮은 임피던스의 분산 본딩에 유리할 수 있다. 따라서 어느 한 방식이 모든 설비에서 절대적으로 우월하다고 서술하면 안 된다. 주파수, 시스템 topology, cable 길이, enclosure bonding과 common-mode current를 함께 판단한다.

## 5. Ground loop

Ground loop는 둘 이상의 도전성 return path와 지점 간 potential difference가 존재할 때 circulating current가 흘러 신호 기준전위를 교란하는 현상이다.

진단 순서는 다음과 같다.

1. Noise가 발생하는 signal과 operating state를 특정한다.
2. 서로 다른 grounding point 간 potential difference와 common-mode 성분을 확인한다.
3. Cable shield, signal return, equipment bond와 통신 cable 등 복수 return path를 찾는다.
4. Differential measurement와 isolation을 이용해 원인 path를 분리한다.
5. PE를 유지한 상태에서 불필요한 signal-loop path를 제거한다.
6. 대책 전후 waveform과 event를 같은 조건에서 비교한다.

## 6. Shielding

Cable shield는 외부 electric/magnetic field coupling을 줄이는 수단이다. Shield는 PE나 정상 부하전류 return conductor를 대신하지 않는다.

Shield termination은 절대 규칙이 아니다.

- 저주파 analog loop에서는 양단 전위차가 shield current를 만들 수 있어 one-end termination을 사용할 수 있다.
- 고주파 EMC에서는 pigtail의 inductance가 커질 수 있으므로 enclosure 경계의 짧은 360-degree termination과 양단 equipotential bonding이 유리할 수 있다.
- 실제 적용은 cable 구조, signal type, frequency와 plant bonding architecture에 따라 결정한다.

## 7. EMI coupling과 EMC 대책

EMI coupling path는 다음으로 구분한다.

- Conducted coupling
- Radiated coupling
- Capacitive coupling
- Inductive coupling
- Common-impedance coupling

현장 대책은 `source → path → victim`으로 구분한다.

- Source: switching edge, VFD/motor, relay·contactor transient 등 발생원 저감
- Path: cable separation, shield, bonding, filter, enclosure entry 처리
- Victim: differential input, CMRR, isolation, 적절한 filtering과 immunity 확보

EMI filter와 SPD는 단독 부품이 아니라 grounding/bonding architecture와 함께 동작한다. Filter는 enclosure entry 부근에서 우회 coupling을 줄여야 한다. SPD는 접속 lead impedance와 residual overvoltage를 고려하여 coordination한다.

## 8. DC distribution과 redundant power

DC 계장 전원은 power-supply capacity, branch fuse/protection, distribution voltage drop, common return impedance와 load transient를 함께 검토한다.

Power supply를 두 대 사용해도 공통 AC source, 공통 DC bus, ORing module, distribution terminal, cable route가 하나라면 common-cause failure가 남는다. 따라서 redundancy는 단순 장치 개수가 아니라 end-to-end power path로 평가한다.

## 9. UPS

UPS의 핵심 목적은 정전 또는 voltage abnormality 동안 중요 계장 부하를 요구 시간만큼 유지하는 것이다.

UPS sizing은 다음을 함께 고려한다.

- Load W와 VA
- Power factor
- Efficiency
- Inrush / crest characteristic
- Required autonomy time
- Redundancy
- Battery aging
- Environmental derating

UPS가 있다고 해서 surge, EMI, ground loop 또는 galvanic isolation 문제가 자동으로 사라지는 것은 아니다.

Normal, battery, bypass 운전과 transfer 시 neutral/ground reference가 plant grounding architecture와 일관되는지도 확인해야 한다.

## 10. 현장 진단 workflow

1. Symptom을 재현하고 영향 범위를 한정한다.
2. Event time, waveform, spectrum과 operating state를 기록한다.
3. Power quality와 ground-potential/common-mode를 확인한다.
4. Source와 coupling path를 분리한다.
5. Shield·bonding·isolation·filter·UPS·SPD 대책을 원인에 맞게 적용한다.
6. 한 번에 한 변수를 변경한다.
7. Normal, transient, UPS transfer와 주요 noise-source on/off 조건에서 재검증한다.

측정기의 earth clip이나 reference lead 자체가 새로운 ground path를 만들 수 있으므로 measurement reference와 input rating을 확인한다.

## 11. 대표 오답

- “Noise가 생기면 PE를 끊는다.”
- “모든 shield는 한쪽 끝만 접지한다.”
- “Single-point grounding이 모든 주파수에서 항상 최선이다.”
- “UPS 하나면 surge와 EMC 문제가 모두 해결된다.”
- “Power supply 두 대이면 common-cause failure가 없다.”
- “EMC는 filter 하나만 추가하면 해결된다.”

이러한 문장은 적용 조건과 안전 경계를 무시한 절대화이므로 감점 대상이다.

## 12. Lane A ownership boundary

### Topic 2
`instrumentation_installation_wiring_impulse_tubing_inspection_codes`

Cable tray, gland, terminal, impulse tubing, 설치 검사와 code/technical-standard 상세 적용은 Topic 2가 소유한다.

### Topic 3
`instrumentation_environmental_emc_emi_temperature_humidity_vibration_qualification`

EMC emission/immunity qualification의 test method·severity와 temperature/humidity/vibration qualification은 Topic 3가 소유한다.

### Topic 4
`control_hardware_lifecycle_panel_architecture_component_selection_production_verification`

Panel architecture, component selection, HW lifecycle와 prototype/production verification은 Topic 4가 소유한다.

### Topic 5
`electronics_error_noise_drift_tolerance_aging_power_mitigation`

Electronic component-level noise, drift, tolerance, aging, power variation의 error chain은 Topic 5가 소유한다.

## 13. 고득점 답안 조건

고득점 답안은 접지 종류를 나열하는 데 그치지 않는다.

- PE와 signal reference의 safety boundary를 명확히 한다.
- Ground loop의 mechanism과 diagnostic evidence를 제시한다.
- Shield termination을 frequency-dependent rule로 설명한다.
- Source-path-victim EMC chain을 제시한다.
- UPS의 기능 한계와 sizing·bypass/ground reference를 포함한다.
- Before/after evidence와 closed-loop verification을 제시한다.
- Topic 2~5와 ownership 중복을 피한다.

## 14. Source policy

이 Topic은 repository roadmap의 `IC-2027-W-2-6` criterion과 계장 전원·접지·차폐·ground-loop·UPS·EMC의 공학적 기본 원리를 근거로 작성한다.

Historical frequency는 근거가 없으므로 사용하지 않는다. EMC qualification severity, 상세 설치 code, HW lifecycle 및 component-level error chain은 각각 별도 Topic의 ownership으로 남긴다.

<!-- BEGIN CANONICAL_FACT_ANCHORS_SYNC (auto-generated by scripts/sync_topic_sheets.py; do not edit manually) -->
## Canonical Fact Anchors Snapshot (`rubrics/topic_packs/instrumentation_power_grounding_shielding_ups_ground_loop_emc/fact_anchor.json`)

- **topic_id**: `instrumentation_power_grounding_shielding_ups_ground_loop_emc`
- **title_ko**: 계장 전원·접지·차폐·UPS·Ground Loop·EMC 진단 및 대책
- **question_type**: `DIAGNOSIS_ACTION` | **difficulty**: `FIELD_APPLICATION` | **anchors**: `29`

- `ipgse_scope_chain` (`core`): 계장 신호의 전자기 간섭을 진단할 때는 간섭원, 결합경로, 영향을 받는 신호·기기를 구분하고 실제 배선 및 측정을 통해 가능한 원인을 좁힌다.
- `ipgse_pe_signal_reference_boundary` (`core`): 보호접지(PE)는 감전·고장전류 안전 경로이고 signal/reference ground는 계측 기준전위이므로 목적을 구분하며, 잡음 저감을 이유로 보호접지를 임의 해제해서는 안 된다.
- `ipgse_bonding_impedance_frequency` (`core`): EMC용 등전위 본딩망은 구성요소 사이의 고주파 공통모드 귀로 임피던스를 낮추는 데 쓰일 수 있다. 고주파 본딩에서는 접속의 길이·형상·접촉면적과 인덕턴스가 중요하며, 구체적 배치와 치수는 설비·주파수·보호요건에 맞춰 설계한다.
- `ipgse_single_multi_point_conditional` (`core`): Single-point와 multi-point grounding은 주파수, 시스템 규모, 공통모드 전류와 구조에 따라 선택하며 어느 한 방식이 모든 계장 시스템에 항상 우월하지 않다.
- `ipgse_ground_loop_mechanism` (`core`): Ground loop는 둘 이상의 도전성 귀로가 형성되고 지점 간 전위차가 존재할 때 순환전류가 흘러 신호 기준전위를 교란하는 현상으로 해석한다.
- `ipgse_ground_loop_safe_mitigation` (`core`): Ground-loop 대책은 신호 경로의 불필요한 다중 귀로를 제거하고 절연·차동입력·적절한 차폐 접속을 적용하되 PE 같은 안전 접지를 제거하는 방식으로 해결하지 않는다.
- `ipgse_common_differential_mode` (`core`): 계장 잡음은 differential-mode와 common-mode 성분을 구분해야 하며 차동입력의 CMRR, 절연, 필터와 본딩 대책의 효과는 결합 모드에 따라 달라진다.
- `ipgse_shield_not_pe` (`core`): 계장 신호 cable shield와 drain wire는 전자기 결합을 줄이기 위한 경로이므로 기본적으로 보호접지 도체나 정상 부하전류의 귀로로 취급하지 않는다. 다만 특정 power cable의 shield/armor를 PE로 쓰려면 해당 케이블 구조와 도전율이 적용 안전기준의 고장전류·자동 차단 조건을 충족해야 한다.
- `ipgse_shield_termination_frequency` (`core`): 저주파 아날로그 회로의 loop-current 억제와 고주파 EMC의 낮은 임피던스 종단 요구는 다르므로 shield의 one-end 또는 both-end/360-degree termination은 주파수와 본딩 조건에 따라 결정한다.
- `ipgse_cable_separation_coupling` (`important`): 전력·VFD·motor cable과 저레벨 계장 cable의 물리적 분리, 평행구간 최소화와 불가피한 교차 시 적절한 배치는 capacitive·inductive coupling을 줄이는 기본 대책이다.
- `ipgse_emi_coupling_paths` (`core`): 계장 신호의 대표적인 EMI 결합경로에는 공통 임피던스를 통한 전도성 결합, 전계에 의한 용량성 결합, 자계에 의한 유도성 결합, 전자기 방사에 의한 결합이 있다.
- `ipgse_source_path_victim_mitigation` (`core`): EMC 대책은 source의 발생 저감, coupling path의 차단·감쇠, victim의 내성 향상을 조합하며 단일 필터나 단일 접지 변경만으로 모든 문제를 해결한다고 가정하지 않는다.
- `ipgse_filter_entry_bonding` (`important`): Power-line EMI filter는 enclosure power entry 가까이에 설치하고, unfiltered input과 filtered output 배선을 분리하며, 짧고 낮은 임피던스의 chassis bond를 확보해 고주파 우회결합을 줄인다. 구체 배치는 제품 지침과 설치 구조에 따른다.
- `ipgse_spd_coordination` (`important`): Surge protection은 전원·신호 경로의 SPD를 설비의 접지·본딩 체계와 함께 조정하고 접속 리드의 임피던스를 줄여 잔류 과전압과 우회경로를 관리한다.
- `ipgse_power_quality_scope` (`core`): 계장 전원 이상을 분석할 때는 정격전압뿐 아니라 전압 강하·상승, 순간정전, 주파수 및 고조파 등 해당 설비에 관련된 전원품질 항목을 측정한다.
- `ipgse_dc_supply_distribution` (`important`): DC 계장 전원은 power-supply capacity, distribution voltage drop, fuse/branch selectivity, common return impedance와 load transient를 함께 검토해야 한다.
- `ipgse_redundant_supply_boundary` (`important`): Redundant power supply는 단일 전원장치 고장에 대한 가용성을 높일 수 있지만 공통 입력전원, 공통 배선, ORing/diode module, 배터리와 분배반이 공통고장점이면 완전한 이중화가 아니다.
- `ipgse_ups_function_boundary` (`core`): UPS의 주 기능은 정전·전압이상 시 요구된 시간 동안 중요 계장 부하에 전원을 유지하는 것이며 모든 EMC, surge 또는 galvanic-isolation 문제를 자동으로 제거하는 장치는 아니다.
- `ipgse_ups_sizing_factors` (`core`): UPS 선정은 실제 W와 VA, power factor, efficiency, inrush/crest 특성, autonomy time, redundancy, battery aging과 환경 derating을 함께 고려한다.
- `ipgse_ups_bypass_grounding` (`core`): UPS의 normal·battery·bypass 운전과 transfer 시 neutral/ground reference가 설비 접지 체계와 일관되는지 확인해야 하며 topology를 확인하지 않고 neutral을 임의 결선해서는 안 된다.
- `ipgse_symptom_frequency_correlation` (`important`): 50/60 Hz 성분은 전원선·ground-loop coupling의 후보 evidence가 될 수 있고, SMPS/VFD switching은 더 높은 주파수 성분이나 fast-edge transient를 만들 수 있으며, relay·contactor coil 개폐는 coil surge를 일으킬 수 있다. 주파수 스펙트럼과 설비 동작/증상 시각을 비교해 원인 후보를 좁히되 상관을 인과 증명으로 취급하지 않는다.
- `ipgse_measurement_reference_safety` (`core`): 접지·공통모드 측정 전에는 신호원과 계측기의 기준점, 입력 공통모드 범위 및 해당 전기 환경에 필요한 계측기·프로브 정격을 확인한다. 접지형 계측기의 연결이 추가 귀로를 만들 수 있으므로, 차동·절연 등 측정 방식은 신호 접지 구성과 계측기 사양에 맞게 선택한다.
- `ipgse_diagnostic_workflow` (`core`): 계장 신호 잡음의 원인을 찾을 때 FFT 등으로 주파수 특징을 살피고, 실제 배선·신호원·주변 설비를 조사한다. DAQ 단독 기준측정과 구성요소를 한 번에 하나씩 분리·비교하면 계측기·배선·신호원 후보를 구분하는 데 도움이 되며, 조치 후에는 원래 신호의 측정 조건과 성능을 다시 확인한다.
- `ipgse_evidence_before_rewire` (`important`): 잡음 대책을 적용하기 전에는 원시 파형·주파수 spectrum과 관련 운전상태를 기록하고, 접지 기준 차이가 의심되면 해당 계측기의 정격 안에서 전위차와 사건 시각도 확인한다. 변경 후에는 가능한 한 같은 측정 구성·운전상태에서 비교해 대책 효과를 판단하며, 잡음 저감을 위해 보호접지를 임의 해제하지 않는다.
- `ipgse_topic2_boundary` (`core`): Cable tray 시공, gland, terminal, impulse tubing, 설치 검사와 법규·기술기준의 상세 적용은 `instrumentation_installation_wiring_impulse_tubing_inspection_codes` Topic이 소유한다.
- `ipgse_topic3_boundary` (`core`): EMC emission/immunity qualification 시험의 test method·severity와 temperature, humidity, vibration qualification은 `instrumentation_environmental_emc_emi_temperature_humidity_vibration_qualification` Topic이 소유한다.
- `ipgse_topic4_boundary` (`important`): Panel architecture, component selection, hardware lifecycle, prototype·production verification의 전체 개발 절차는 `control_hardware_lifecycle_panel_architecture_component_selection_production_verification` Topic이 소유한다.
- `ipgse_topic5_boundary` (`core`): 전자회로 내부의 noise, drift, tolerance, aging과 power variation이 측정 오차로 전파되는 component-level error chain은 `electronics_error_noise_drift_tolerance_aging_power_mitigation` Topic이 소유한다.
- `ipgse_final_verification` (`core`): 간섭 대책 후에는 안전하고 비교 가능한 측정조건에서 신호 품질과 계측기 정확도·해상도 사양을 확인하고, 조치 전의 측정 기록과 비교하여 개선 여부를 평가한다.
<!-- END CANONICAL_FACT_ANCHORS_SYNC -->
