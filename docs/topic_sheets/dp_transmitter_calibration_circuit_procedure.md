# Topic Sheet: dp_transmitter_calibration_circuit_procedure

## 1. 메타정보
- Topic ID: `dp_transmitter_calibration_circuit_procedure`
- Title: 차압전송기(DP Transmitter)의 교정회로와 교정절차
- Question Type: `IMPLEMENTATION_EVALUATION`
- Difficulty: `DESIGN_EVALUATION`
- Importance: `HIGH`
- Primary Sources:
  - ISA-51.1 (*Process Instrumentation Terminology*: LRV, URV, span, zero shift, hysteresis, repeatability)
  - IEC 61298-1 / IEC 61298-2 (*Process measurement and control devices — General methods and procedures for evaluating performance*: upscale/downscale testing, deadband/hysteresis)
  - IEC 60381-1 (*Analogue signals for process control systems — Direct current signals*: 4–20 mA loop, load resistance)
  - ISO/IEC 17025 & NIST Traceability Principles (As-Found/As-Left records, Test Uncertainty Ratio / reference traceability)

## 2. 기존 Topic 경계 및 중복 방지
- `dp_transmitter_manifold_bleed_pressure_test_pulsation_isolation`: 단독 3-valve manifold 조작절차·pulsation snubber 문항을 소유한다. 본 Topic은 단독 `DP transmitter`, `차압전송기`, `3-valve manifold` alias를 두지 않는다.
- `pressure_measurement_sensor_bourdon_diaphragm_piezoresistive_dp_selection_error`: 압력/차압 센서 선정 및 일반 오차원리 문항을 소유한다.
- `control_system_operations_maintenance_calibration_inspection_spares_kpi`: 전사 검교정 관리체계·교정주기 결정 기준을 소유하므로 단독 `검교정 주기`를 두지 않는다.
- 주의: `fact_anchor.json`의 `keywords`/`core_terms`에는 `grading_ontology/engineering_concepts.json`의 기존 alias와 정확히 일치하는 용어(예: `HART` 단독이나 ontology exact alias)를 두지 않는다.

## 3. Fact Anchors (DPC-01 ~ DPC-06)
1. `dpc_01_calibration_purpose_and_lrv_urv_output_mapping` (`must`): 차압전송기 교정은 기준 차압 입력에 대해 설정된 측정범위(LRV~URV)와 4–20 mA DC 출력(및 디지털 출력)의 선형 대응 관계를 검증하고 허용오차 이내로 조정하는 절차이다.
2. `dpc_02_calibration_loop_circuit_and_reference_equipment` (`must`): 교정회로는 DC 24 V 루프 전원, HART 통신 저항(통상 250 Ω 부하저항) 및 정밀 전류계(멀티미터)를 직렬로 연결하고, 전송기 고압측(H) 포트에 소급성이 확보된 기준 압력 발생기(핸드펌프·압력 교정기)를 인가하며 저압측(L) 포트는 대기압 개방 또는 기준압에 연결해 구성한다.
3. `dpc_03_pre_calibration_isolation_manifold_and_venting` (`must`): 현장 교정 전 인터록·트립 영향을 방지하기 위해 제어기 루프 바이패스 및 안전 조치를 시행하고, 3-valve/5-valve 매니폴드 차단(H/L Block 폐쇄, Equalizing 개방) 후 잔압·배수·배기(Vent/Drain)와 도압관 막힘·누설·수두(Head) 이상 유무를 먼저 점검한다.
4. `dpc_04_five_point_upscale_downscale_linearity_hysteresis` (`must`): 0%·25%·50%·75%·100%(4·8·12·16·20 mA)의 5점 상승(Upscale) 및 하강(Downscale) 시험을 수행하여 직선성(Linearity), 히스테리시스(Hysteresis), 반복성 및 영점 복귀 오차를 확인한다.
5. `dpc_05_zero_span_trim_and_smart_transmitter_distinction` (`must`): 하한 입력(LRV) 출력 오차는 Zero 조정으로, 상한 입력(URV) 기울기 오차는 Span 조정으로 상호 간섭을 고려해 반복 보정하며, 스마트/HART 전송기에서는 센서 특성 교정(Sensor Trim), 레인지 변경(Reranging), 아날로그 출력 교정(D/A Trim)을 구분해 적용한다.
6. `dpc_06_as_found_as_left_records_traceability_and_restoration` (`important`): 조정 전 As-Found와 조정 후 As-Left 데이터를 기록하고 기준기 소급성(불확도비 TUR ≥ 4:1 권장) 및 OOT(허용오차 이탈) 영향 평가를 문서화한 뒤, 매니폴드를 정상 측정 상태로 안전하게 복구하고 제어실(DCS/PLC) 지시값 일치 여부를 최종 확인한다.

## 4. 오답 및 과장 판정 규칙 (DPC-E001 ~ DPC-E004)
- `dpc_e001_zero_span_inverted` (`fatal`, ceiling 13): Zero 조정이 URV(상한) 기울기를, Span 조정이 LRV(하한) 평행 이동을 조정한다고 반대로 서술한다.
- `dpc_e002_no_250ohm_hart_or_parallel_supply` (`major`, ceiling 14): 4–20 mA 전류 측정을 위해 전류계를 전원/전송기와 병렬 연결하거나 HART 통신 시 루프 저항이 전혀 필요 없다고 잘못 서술한다.
- `dpc_e003_ignore_as_found_or_upscale_only` (`major`, ceiling 14): 조정 전 As-Found 기록 없이 바로 조정하거나 상승(Upscale) 시험만으로 히스테리시스까지 완전히 검증된다고 단정한다.
- `dpc_e004_unsafe_manifold_isolation` (`major`, ceiling 14): 공정 가동 중 인터록 바이패스나 Equalizing 조작·잔압 배출 없이 매니폴드 차단 밸브나 플러그를 임의 분리해도 무방하다고 서술한다.
