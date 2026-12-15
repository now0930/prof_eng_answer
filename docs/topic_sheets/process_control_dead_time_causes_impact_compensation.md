# Topic Sheet: process_control_dead_time_causes_impact_compensation

## 1. 메타정보
- Topic ID: `process_control_dead_time_causes_impact_compensation`
- Title: 공정제어시스템 불감시간(Dead Time) 발생 원인, 제어 성능 영향 및 개선 방안
- Question Type: `DIAGNOSIS_ACTION`
- Difficulty: `DESIGN_EVALUATION`
- Importance: `HIGH`
- Primary Sources:
  - D. E. Seborg, T. F. Edgar, D. A. Mellichamp & F. J. Doyle III (*Process Dynamics and Control*: time delay, transport lag $L=d/v$, controllability ratio $L/\tau$, Smith predictor, feedforward)
  - K. Ogata (*Modern Control Engineering*: transportation lag $e^{-Ls}$, phase lag $-\omega L$, gain/phase margin reduction)
  - K. J. Åström & T. Hägglund (*Advanced PID Control*: dead-time-dominant process control, detuning, Smith predictor mismatch sensitivity)
  - ISA-51.1 (*Process Instrumentation Terminology*: dead time definition distinct from time constant / dynamic lag)

## 2. 기존 Topic 경계 및 중복 방지
- `bode_frequency_response_stability_margin_bandwidth`: Bode 선도 기반 위상여유·이득여유 계산 및 공정제어계 불감시간의 위상여유/대역폭/현장검증 문항을 소유한다. 본 Topic은 `routing_aliases`에 단독 `불감시간`, `시간지연`, `Dead Time`, `공정제어계 불감시간`, `위상여유`, `대역폭`을 두지 않아 기존 Bode 안정여유 계약 및 파라미터 식별 기권 계약을 침범하지 않는다.
- `control_valve_deadband_stiction_response_time_positioner_dynamic_performance`: 제어밸브의 dead time vs dynamic time(T63/T86) 응답시험 단독 문항을 소유한다.
- `pid_controller_tuning_sequence_gain_effects`: 단독 PID 튜닝 순서 및 P/I/D 이득 영향 문항을 소유한다.
- `process_control_loop_architecture_cascade_ratio_feedforward_override_split_range`: Cascade·Ratio·Feedforward·Override·Split-range 제어구조 일반 비교 문항을 소유한다.
- 주의: `fact_anchor.json`의 `keywords`/`core_terms`에는 `grading_ontology/engineering_concepts.json`의 기존 alias와 정확히 일치하는 용어를 두지 않는다.

## 3. Fact Anchors (DT-01 ~ DT-07)
1. `dt_01_dead_time_definition_and_transfer_model` (`must`): 불감시간(Dead Time, $L$ 또는 $\theta$)은 입력(조작량) 변화 시점부터 출력(제어변수)의 최초 응답이 나타나기 전까지의 순수 지연 시간으로 응답 시작 후의 동적 시정수($\tau$)와 구분되며, 라플라스 영역 전달함수 $G_d(s)=e^{-Ls}$는 주파수응답 크기 $|G_d(j\omega)|=1$을 유지한 채 주파수에 비례하는 위상지연 $-\omega L\;\text{rad}$를 추가한다.
2. `dt_02_dead_time_generation_sources_in_control_loop` (`must`): 제어루프 내 불감시간은 크게 ① 공정 수송지연(배관·컨베이어 이동 $L=d/v$, 혼합/유동 지연), ② 센서·분석기(Analyzer)의 샘플링·신호처리 및 샘플 배관 이송 지연, ③ 제어기(PLC/DCS)의 스캔 주기 및 네트워크 통신 지연, ④ 최종제어요소(FCE: 제어밸브의 Deadband·Stiction·공압 이송/작동 지연)의 4개 경로에서 복합 발생한다.
3. `dt_03_stability_phase_lag_and_performance_degradation` (`must`): 불감시간 증가는 추가 위상지연($-\omega L$)을 유발해 이득교차주파수 부근의 위상여유(PM)와 이득여유(GM)를 급격히 축소시켜 진동·헌팅·불안정화를 초래하며, 제어성능 지표인 Stability(안정성), Tracking(목표치 추종 지연·정착시간 증가), Regulation(외란 억제 지연 및 최대편차 확대)을 동시에 저하시킨다(통상 무차원 지연비 $L/\tau$가 클수록 PID 제어 난이도 급증).
4. `dt_04_process_and_hardware_dead_time_reduction` (`must`): 불감시간 자체가 큰 공정에서는 소프트웨어 보상 이전에 물리적·하드웨어적 불감시간($L$) 감소를 우선 검토한다 — 즉 검출단(센서)을 조작점에 근접 배치해 수송거리 $d$를 단축하고, 샘플링 라인 유속 $v$ 증대·고속 인라인 계기 채택으로 계측 지연을 줄이며, 밸브 포지셔너·볼륨 부스터 적용 및 스틱션 저감으로 FCE 초기 응답 지연을 낮추고 PLC/통신 주기를 단축한다.
5. `dt_05_smith_predictor_dead_time_compensation` (`must`): 물리적 저감이 제한적인 불감시간 지배 공정에는 내부 공정모델과 지연모델을 이용해 특성방정식에서 지연항 $e^{-Ls}$을 소거하는 스미스 예측기(Smith Predictor)를 적용하여 높은 제어이득과 빠른 응답을 확보할 수 있으나, 플랜트-모델 불일치(Model Mismatch: 공정 이득이나 불감시간 $L$ 변동)에 민감하므로 강인성 검증이 필수이다.
6. `dt_06_advanced_control_strategies_ff_cascade_mpc` (`must`): 운전·제어 측면에서는 외란이 공정 출력에 나타나기 전 선제 보상하는 피드포워드(Feedforward), 빠른 하위 루프로 외란을 격리하는 캐스케이드(Cascade), 미래 예측 및 다변수 제약 처리가 가능한 모델예측제어(MPC) 및 IMC를 적용하며, 일반 PID 루프에서는 비례이득 감소·적분시간 연장 등 보수적 튜닝(Detuning)으로 안정여유를 확보한다.
7. `dt_07_field_verification_and_robustness_boundaries` (`important`): 수송지연은 유량·운전 부하에 따라 가변적($L=d/v$)이므로 전 운전범위에서의 모델 불일치 민감도, 구동기 포화·변화율 제한(Rate Limit), 계단·외란 응답 시험을 통해 실제 위상여유 및 안정성 개선 효과를 현장 검증해야 한다.

## 4. 오답 및 과장 판정 규칙 (DT-E001 ~ DT-E005)
- `dt_e001_dead_time_phase_lead_or_no_stability_effect` (`fatal`, ceiling 13): 순수 불감시간 $e^{-Ls}$가 위상진상(+)을 만들거나, 위상여유 및 안정성에 아무런 영향을 미치지 않는다고 주장한다.
- `dt_e002_dead_time_conflated_with_time_constant` (`major`, ceiling 14): 불감시간($L$)을 1차 시정수($\tau$)와 완전히 동일한 개념으로 혼동하여 응답 시작 지연과 동적 상승 속도를 구분하지 못한다.
- `dt_e003_higher_pid_gain_fixes_large_dead_time` (`major`, ceiling 14): 불감시간이 클수록 PID 비례·미분 이득을 무조건 최대로 높이면 항상 지연 없이 안정적으로 추적·제어된다고 주장한다.
- `dt_e004_smith_predictor_immune_to_mismatch` (`major`, ceiling 14): 스미스 예측기(Smith Predictor)는 공정 이득이나 불감시간 $L$이 변하는 모델 불일치(Model Mismatch) 상황에서도 성능 저하나 불안정성이 전혀 발생하지 않는다고 단정한다.
- `dt_e005_dead_time_software_only_ignore_hardware` (`major`, ceiling 14): 불감시간은 공정 배관·센서 위치·밸브 등 물리적·하드웨어 설비 개선 없이 오직 제어기 소프트웨어만으로 물리적 지연 $L=d/v$ 자체를 없앨 수 있다고 주장한다.
