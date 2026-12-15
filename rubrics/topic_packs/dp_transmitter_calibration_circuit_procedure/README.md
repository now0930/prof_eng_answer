# dp_transmitter_calibration_circuit_procedure

## 개요
- 제목: 차압전송기(DP Transmitter)의 교정회로와 교정절차
- 문항 유형: `IMPLEMENTATION_EVALUATION` / 난이도: `DESIGN_EVALUATION` / 중요도: `HIGH`
- 주 출처:
  - ISA-51.1 (*Process Instrumentation Terminology*)
  - IEC 61298-1 / IEC 61298-2 (*Evaluating performance of process measurement and control devices*)
  - IEC 60381-1 (*Analogue signals for process control systems: 4–20 mA*)
  - ISO/IEC 17025 & NIST Traceability Principles

## 소유 범위 및 기존 Topic 경계
- 본 Topic Pack은 **차압전송기의 교정회로와 교정절차** 문항군으로서, **① 기준 차압 vs LRV~URV·4–20 mA 대응 및 허용오차 조정**, **② DC 24 V 전원·250 Ω 루프저항·정밀전류계·HART·기준압 인가 교정회로**, **③ 인터록 바이패스·매니폴드 차단/Equalizing/Vent·Drain 격리**, **④ 5점(0/25/50/75/100%) 상승·하강 직선성·히스테리시스·반복성 시험**, **⑤ Zero/Span 반복 조정 및 Smart Sensor/D/A Trim·Reranging 구분**, **⑥ As-Found/As-Left 기록·소급성(TUR)·안전 복귀 및 제어실 일치 확인**을 평가한다.
- 단독 3-valve manifold 조작절차·pulsation snubber 문항은 `dp_transmitter_manifold_bleed_pressure_test_pulsation_isolation` 소유 범위를 유지한다.
- 압력·차압 센서 선정 및 일반 오차원리 문항은 `pressure_measurement_sensor_bourdon_diaphragm_piezoresistive_dp_selection_error` 소유 범위를 유지한다.
- 전사 검교정 관리체계 및 교정주기 결정 기준 문항은 `control_system_operations_maintenance_calibration_inspection_spares_kpi` 소유 범위를 유지한다.
