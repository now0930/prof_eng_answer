# bathtub_curve_failure_rate_instrumentation_maintenance_strategy

## 개요
- 제목: 욕조곡선(Bathtub Curve)과 계장시스템 유지보수 전략
- 문항 유형: `IMPLEMENTATION_EVALUATION` / 난이도: `DESIGN_EVALUATION` / 중요도: `HIGH`
- 주 출처:
  - IEC 60300-3-11 (*Dependability management — Part 3-11: Application guide — Reliability centred maintenance (RCM)*)
  - ISO 14224:2016 (*Petroleum, petrochemical and natural gas industries — Collection and exchange of reliability and maintenance data for equipment*)
  - IEC 61508 / IEC 61511 (*Functional safety — proof testing, self-diagnostics, and common cause failure considerations*)
  - SAE JA1011 / JA1012 (*Evaluation Criteria for / Guide to RCM Standard*)
  - ISO 17359 / ISO 55001 (*Condition monitoring and diagnostics of machines* & *Asset management*)

## 소유 범위 및 기존 Topic 경계
- 본 Topic Pack은 **욕조곡선(Bathtub Curve)과 계장시스템 유지보수 전략** 문항군으로서, **① 3구간(초기고장기·우발고장기·마모고장기) 고장률 변화 및 정의**, **② 초기고장기(설계·제조·설치·배선·설정·시운전 결함 및 Screening/Burn-in/FAT/SAT/RCA·제조사 피드백)**, **③ 우발고장기(일정한 고장률·무작위 고장 및 기능시험·자체진단·조건부 상태감시·이중화·예비품·Run-to-Failure)**, **④ 마모고장기(노후화·열화 누적 및 TBM/CBM/예방교체·수리갱신·단종 예비품 관리)**, **⑤ CBM 상태측정·열화추적 및 TBM 수명-고장률 관계 성립 조건**, **⑥ 중요도·고장영향·비용·가용도·CCF 및 부품/고장모드별 차별 선정**, **⑦ 제조사 협업·대응시간 단축·교체 우선순위·대기운용·지속 피드백**을 평가한다.
- 단독 TBM vs CBM 차이점·우선순위 선정 문항은 `preventive_tbm_condition_based_cbm_maintenance_priority_selection` 소유 범위를 유지한다.
- 전사 O&M 거버넌스(자산대장, 검교정·OOT, 예비품 관리, MTBF·MTTR·Availability KPI, CMMS/EAM) 단독 문항은 `control_system_operations_maintenance_calibration_inspection_spares_kpi` 소유 범위를 유지한다.
- RBD 작성절차·부품 중요도·중복설계 및 FMEA·FTA 기법 문항은 각각 `reliability_block_diagram_importance_analysis_redundancy_design` 및 `instrumentation_fmea_fta_failure_analysis_procedure_application_differences` 소유 범위를 유지한다.
- False positive 방지: 열화 징후가 관측되는 고장모드에 CBM을 적용하는 서술, 수명 모델이 확인된 마모 부품에 TBM을 적용하는 서술, 오개념을 인용해 부정·교정하는 표현은 오답으로 판정하지 않는다.
