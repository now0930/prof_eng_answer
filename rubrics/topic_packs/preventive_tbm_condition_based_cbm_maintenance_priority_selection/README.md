# preventive_tbm_condition_based_cbm_maintenance_priority_selection

## 개요
- 제목: 예방보전(TBM)과 상태기반보전(CBM)의 차이점 및 적용 우선순위 선정방안
- 문항 유형: `IMPLEMENTATION_EVALUATION` / 난이도: `DESIGN_EVALUATION` / 중요도: `HIGH`
- 주 출처:
  - ISO 14224:2016 (*Petroleum, petrochemical and natural gas industries — Collection and exchange of reliability and maintenance data for equipment*, §§3.7–3.8, §§3.77–3.78)
  - IEC 60300-3-11 (*Dependability management — Part 3-11: Application guide — Reliability centred maintenance (RCM)*)
  - SAE JA1011 / JA1012 (*Evaluation Criteria for / Guide to RCM Standard*)
  - ISO 17359 (*Condition monitoring and diagnostics of machines — General guidelines*)
  - ISO 55001 / ISO 31000 (*Asset management* & *Risk management*)

## 소유 범위 및 기존 Topic 경계
- 본 Topic Pack은 예방보전(TBM)과 상태기반보전(CBM)의 차이점 및 적용 우선순위 선정방안 문항군으로서, **① TBM과 CBM의 트리거 기준축(시간/주기 vs 물리적 상태 감시) 및 PM/CM/PdM 구분**, **② 고장 패턴(마모형 vs 무작위)과 P-F 구간(< P-F/2 감시 주기) 성립 조건**, **③ 비용 구조(과잉보전·작업유발고장 vs 초기 센서·진단 투자비) 및 생애주기비용(LCC) 상충**, **④ 설비 중요도·고장 결과(Plant Shutdown·안전·다운타임) 선행 스크리닝과 비중요 설비 CM 분리**, **⑤ 중요 설비 내 상태 측정·열화 추적 가능성 및 수명 모델(R(t)) 유무에 따른 CBM/TBM/재설계 분기 논리**, **⑥ 단계적 우선순위 선정 절차·매트릭스**, **⑦ 적용 후 모니터링·피드백 기반 전략 전환 및 가동률 중심 PDCA**를 평가한다.
- 전사 O&M 거버넌스(자산대장, 검교정·OOT, 예비품 관리, MTBF·MTTR·Availability KPI, CMMS/EAM) 단독 문항은 `control_system_operations_maintenance_calibration_inspection_spares_kpi` 소유 범위를 유지한다.
- 스마트 포지셔너 진단·밸브 시그니처 및 영문 Time-based/condition-based/predictive 비교 문항은 `smart_positioner_diagnostics_valve_signature_predictive_maintenance` 소유 범위를 유지한다.
- 산업용 AI/ML 기반 예지보전 모델 생애주기 문항은 `industrial_ai_machine_learning_anomaly_predictive_maintenance_model_lifecycle` 소유 범위를 유지한다.
- False positive 방지: CBM이 불필요한 교체를 줄여 수행 비용이 낮아질 수 있다는 일반 서술, 열화 추적 불가·마모형 수명 모델 보유 설비에 TBM을 적용하는 판단, 오개념을 인용해 부정·교정하는 표현은 오답으로 판정하지 않는다.
