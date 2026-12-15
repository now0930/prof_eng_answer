# process_control_dead_time_causes_impact_compensation

## 개요
- 제목: 공정제어시스템 불감시간(Dead Time) 발생 원인, 제어 성능 영향 및 개선 방안
- 문항 유형: `DIAGNOSIS_ACTION` / 난이도: `DESIGN_EVALUATION` / 중요도: `HIGH`
- 주 출처:
  - D. E. Seborg, T. F. Edgar, D. A. Mellichamp & F. J. Doyle III (*Process Dynamics and Control*)
  - K. Ogata (*Modern Control Engineering*)
  - K. J. Åström & T. Hägglund (*Advanced PID Control*)
  - ISA-51.1 (*Process Instrumentation Terminology*)

## 소유 범위 및 기존 Topic 경계
- 본 Topic Pack은 **공정제어시스템의 불감시간(Dead Time) 발생 원인, 제어 성능·안정성 영향 및 개선 방안** 문항군으로서, **① 불감시간 정의·전달함수 $e^{-Ls}$**, **② 제어루프 4대 발생 경로(공정 수송 $L=d/v$·센서/분석기·제어기 스캔/통신·최종제어요소 밸브 지연)**, **③ 위상지연 $-\omega L$에 의한 안정여유 축소 및 Stability/Tracking/Regulation 성능 저하($L/\tau$ 난이도)**, **④ 물리적·하드웨어적 불감시간 저감(센서 위치·유속·포지셔너/부스터·스캔 단축)**, **⑤ 스미스 예측기(Smith Predictor) 원리와 모델 불일치 민감도**, **⑥ Feedforward/Cascade/MPC 및 보수적 PID 튜닝**, **⑦ 유량 연동 지연 변동·포화·현장 검증**을 평가한다.
- Bode 선도 위상여유/이득여유 계산 및 공정제어계 불감시간의 위상여유·대역폭·현장검증 문항은 `bode_frequency_response_stability_margin_bandwidth` 소유 범위를 유지한다.
- 제어밸브 단독 dead time vs dynamic time 응답시험 문항은 `control_valve_deadband_stiction_response_time_positioner_dynamic_performance` 소유 범위를 유지한다.
- 단독 PID 튜닝 순서 및 Cascade/Feedforward 루프 구조 비교 문항은 각각 `pid_controller_tuning_sequence_gain_effects` 및 `process_control_loop_architecture_cascade_ratio_feedforward_override_split_range` 소유 범위를 유지한다.
