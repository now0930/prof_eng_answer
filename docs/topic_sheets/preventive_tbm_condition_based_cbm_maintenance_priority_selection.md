# Topic Sheet: preventive_tbm_condition_based_cbm_maintenance_priority_selection

## 1. 메타정보
- Topic ID: `preventive_tbm_condition_based_cbm_maintenance_priority_selection`
- Title: 예방보전(TBM)과 상태기반보전(CBM)의 차이점 및 적용 우선순위 선정방안
- Question Type: `IMPLEMENTATION_EVALUATION`
- Difficulty: `DESIGN_EVALUATION`
- Importance: `HIGH`
- Primary Sources:
  - ISO 14224:2016, *Petroleum, petrochemical and natural gas industries — Collection and exchange of reliability and maintenance data for equipment* (§§3.7–3.8, §§3.77–3.78 maintenance taxonomy)
  - IEC 60300-3-11, *Dependability management — Part 3-11: Application guide — Reliability centred maintenance (RCM)* (consequence classification, age-related vs random failure, P-F interval, RCM decision logic)
  - SAE JA1011 / SAE JA1012, *Evaluation Criteria for Reliability-Centered Maintenance (RCM) Processes* / *A Guide to the Reliability-Centered Maintenance (RCM) Standard* (on-condition vs scheduled restoration/discard vs failure-finding vs redesign)
  - ISO 17359, *Condition monitoring and diagnostics of machines — General guidelines* (criticality audit, cost-benefit, condition parameters, review/feedback)
  - ISO 55001 / ISO 31000, *Asset management* & *Risk management* (risk-informed prioritization, cost-risk-performance balance, continual improvement)

## 2. 기존 Topic 경계 및 중복 방지
- `control_system_operations_maintenance_calibration_inspection_spares_kpi`: 전사 O&M 거버넌스(자산대장, 검교정·OOT, 예비품 관리, MTBF·MTTR·Availability KPI, CMMS/EAM 데이터 품질)를 소유한다. 본 Topic은 `routing_aliases`에 단독 `"예방정비"`, `"유지보수"`, `"MTBF MTTR"`, `"계측제어 운영 유지보수"`를 두지 않아 기존 O&M 거버넌스 문항군을 가로채지 않는다.
- `smart_positioner_diagnostics_valve_signature_predictive_maintenance`: 스마트 포지셔너 진단, 밸브 시그니처(static/dynamic) 및 영문 `"Time-based, condition-based와 predictive maintenance"` 비교 문항을 소유한다. 본 Topic은 스마트 포지셔너·밸브 시그니처 alias 및 해당 영문 패턴을 배제한다.
- `industrial_ai_machine_learning_anomaly_predictive_maintenance_model_lifecycle`: 산업용 AI/ML 기반 이상탐지 및 예지보전 모델 생애주기 문항을 소유한다. 본 Topic은 `"AI 예지보전"`, `"머신러닝"` 등 ML 모델 생애주기 alias를 두지 않는다.
- `control_valve_maintenance_inspection_troubleshooting_overhaul_reassembly_testing`: 제어밸브 분해점검·트림/패킹 교체·오버홀 절차를 소유한다.
- `reliability_block_diagram_importance_analysis_redundancy_design` 및 `instrumentation_fmea_fta_failure_analysis_procedure_application_differences`: RBD 작성절차·부품 중요도·중복설계 및 FMEA·FTA 고장분석 기법을 소유한다.
- 본 Topic(`preventive_tbm_condition_based_cbm_maintenance_priority_selection`)은 **예방보전(TBM)과 상태기반보전(CBM)의 차이점 및 적용 우선순위 선정방안 문항군**으로서, **① TBM과 CBM의 정의·트리거 기준축 대비(PM/CM/PdM 포함)**, **② 고장 패턴(마모형 vs 무작위)과 P-F 구간에 따른 기술적 적용 조건**, **③ 비용 구조(과잉보전·작업유발고장 vs 초기 센서·진단투자) 및 생애주기비용(LCC) 상충**, **④ 설비 중요도·고장 결과(Plant Shutdown·안전·다운타임) 선행 스크리닝 및 비중요 설비 CM(Run-to-Failure) 분리**, **⑤ 중요 설비 내 상태 측정·열화 추적 가능성과 수명 모델(R(t)/MTBF) 유무에 따른 CBM/TBM/재설계 분기 논리**, **⑥ 단계적 우선순위 선정 절차 및 다기준 의사결정 매트릭스**, **⑦ 적용 후 모니터링·피드백·보전 기법 전환(PDCA 및 가동률 관점)**을 소유한다.
- 주의: 본 Topic의 `fact_anchor.json` `keywords`/`core_terms`에는 `grading_ontology/engineering_concepts.json`의 기존 alias와 정확히 일치하는 용어(예: 단독 `"MTTR"`, `"PFDavg"`)를 두지 않아 온톨로지 소유권 충돌을 방지한다. 또한 개인 학습 대화나 시험 답안 이력을 정본 Fact Anchor에 혼합하지 않는다.

## 3. Fact Anchors (TCBM-01 ~ TCBM-07)
1. `tbm_cbm_01_tbm_cbm_definition_and_trigger_basis` (TCBM-01): ISO 14224 및 IEC 60300-3-11 기준에서 예방보전(PM)은 열화와 고장확률을 낮추기 위한 고장 전 활동이다. 시간기반보전(TBM: Time-Based Maintenance)은 경과 시간·운전시간·사용횟수 등 일정 주기(age/schedule)를 트리거로 계획 교체·복원하며, 상태기반보전(CBM: Condition-Based Maintenance)은 진동·온도·전류·윤활유·초음파 등 설비의 물리적 상태 지표를 주기적 또는 연속 감시해 열화 징후·기준치 초과 시 보전을 수행한다. 사후보전(CM: 고장 후 복구)과 구분되며, CBM의 상태 감시 데이터와 이력·운전변수가 축적되면 잔존수명(RUL) 예측 기반 예지보전(PdM)의 토대가 된다.
2. `tbm_cbm_02_failure_pattern_pf_interval_and_applicability` (TCBM-02): TBM과 CBM은 대상 설비의 고장 패턴과 열화 가시성에 따라 기술적 적용 조건이 다르다. TBM(정기 복원·교체)은 마모·노후 등 사용시간에 따라 고장률이 증가하는 연령 의존형(Wear-out) 고장 패턴과 유효한 수명 분포·마모 한계가 식별될 때 효과적이며, 고장률이 일정한 무작위(Random) 고장이나 초기고장에 일괄 적용하면 불필요한 과잉정비와 분해·재조립 과정의 작업유발고장을 늘릴 수 있다. CBM(상태감시)은 잠재고장(P)에서 기능고장(F)으로 진행하는 동안 측정 가능한 물리적 열화 징후와 충분한 P-F 구간이 존재하고, 감시·점검 주기가 P-F 구간보다 충분히 짧게(통상 P-F/2 이하) 설정될 때 성립한다.
3. `tbm_cbm_03_cost_structure_tradeoff_and_risk_comparison` (TCBM-03): 비용 구조와 위험 측면에서 TBM과 CBM 중 어느 한쪽이 모든 설비에 무조건 저렴하지 않다. TBM은 초기 센서·계측·진단 시스템 투자비와 분석 부담이 낮고 일정 계획이 단순하지만, 잔존수명이 남은 건전 부품을 조기 교체하는 과잉보전 비용과 정비 개입에 따른 인적·초기 고장 위험이 수반된다. CBM은 불필요한 부품 교체와 돌발 정지(비계획 다운타임)를 줄여 유지보수 수행비용을 낮출 수 있으나, 센서·데이터 수집·진단 알고리즘/모델 구축 및 전문 분석 인력에 대한 초기·운영 투자비용이 들므로 대상 설비의 생애주기비용(LCC)과 기대 편익을 비교해 선정해야 한다.
4. `tbm_cbm_04_asset_criticality_and_consequence_first_screening` (TCBM-04): 보전 전략 우선순위 선정에서는 먼저 설비 중요도(Criticality)와 고장 결과(Failure Consequence)를 평가해야 한다. 안전·환경 영향, 플랜트 정지(Plant Shutdown) 및 공정 중단 위험, 예상 다운타임과 생산 손실, 예비품 조달 리드타임이 큰 핵심 설비를 우선 대상으로 선별하고, 반대로 고장 영향이 경미하고 온라인 전환·교체나 사후 복구가 용이한 비중요·단순 설비는 열화 측정이 가능하더라도 고비용 CBM/TBM 대상에서 제외해 사후보전(CM/Run-to-Failure)으로 관리함으로써 보전 자원을 최적화한다. 단순히 설비 단가나 설치된 센서 수만으로 적용 우선순위를 정하지 않는다.
5. `tbm_cbm_05_measurability_degradation_predictability_decision_logic` (TCBM-05): 중요 설비(고장 시 플랜트 정지 등 큰 영향)로 판별된 대상 내부에서는 상태 측정 가능성과 열화 예측 가능성에 따라 보전 전략을 분기한다. ① 진동·온도·전류 등 상태 지표를 측정할 수 있고 열화 추세(P-F 구간)를 추적·예측할 수 있는 설비는 **CBM을 우선 적용**한다. ② 열화 징후 측정이 어렵거나 P-F 구간이 너무 짧지만, 통계적·경험적 마모 수명 모델(예: R(t), MTBF, 와이블 수명 분포)이 확보된 경우에는 고장 전 선제 교체를 위해 **TBM을 적용**한다(즉 TBM은 수명·신뢰도 모델이 없을 때가 아니라 마모형 수명 근거가 있을 때 적합하다). ③ 급작스러운 파단·순수 무작위 고장으로 열화 추적도 연령 기반 수명 예측도 곤란하거나 숨은고장(Hidden Failure)이 지배적이면 TBM/CBM만으로는 부족하므로 고장탐지시험(Proof Test)·이중화·공정 재설계를 검토한다.
6. `tbm_cbm_06_priority_selection_procedure_and_evaluation_matrix` (TCBM-06): 현장 적용 우선순위 선정은 '분석 → 판단 → 전략 배정'의 단계적 절차로 수행한다. ① 시스템 경계·설비 목록 정의 및 중요도·고장 결과(Plant Shutdown·안전·다운타임) 평가, ② 고장 모드별 고장 패턴(마모형/무작위)과 상태 감시·열화 추적 가능성(P-F 구간·센서/진단 가용성) 및 수명 모델(R(t)/MTBF) 평가, ③ 예비품 보유·리드타임, 교체·수리 소요시간, 정비창(Maintenance Window) 및 투자 대비 효과(LCC/ROI) 검토, ④ 중요도 × 열화추적가능성·경제성 매트릭스 또는 RCM 의사결정 논리에 따라 설비별 CBM·TBM·CM·재설계/이중화 전략을 확정한다.
7. `tbm_cbm_07_dynamic_feedback_monitoring_and_strategy_transition` (TCBM-07): TBM·CBM·CM 전략 배정은 한 번 결정하면 영구 고정되는 것이 아니라 운전 중 지속적인 모니터링과 피드백을 통해 동적으로 재조정한다. 고장 이력, 진단 오경보·미탐지율, 예비품 수급·가격 변화, 수명 모델(R(t)) 정확도, 수리 소요시간, 설비 구조 변경 및 실제 가동률·비용 실적을 정기 검토해 기대 효과가 낮거나 비용이 과다하면 보전 기법을 수정(예: 센서·진단 데이터 축적에 따른 TBM→CBM 전환, 상관성·경제성 미달 시 CBM→TBM/CM 조정)하며, 단순 보전 자체를 넘어 설비 가동률 향상·유지를 목표로 전문 인력·원격 감시·진단 고도화를 연계한다.

## 4. 오답 및 과장 판정 규칙 (TCBM-E001 ~ TCBM-E006)
- TCBM-E001 (`fatal`, ceiling 13): TBM과 CBM의 기준축(시간/주기 vs 물리적 상태 감시)을 반대로 설명하거나, CBM을 고장 발생 후 수리하는 사후보전(CM)과 동일시한다.
- TCBM-E002 (`major`, ceiling 14): 설비 중요도·초기 투자비·열화 측정 가능성과 무관하게 CBM이 모든 설비에 무조건 가장 저렴하거나 항상 우월하다고 단정한다.
- TCBM-E003 (`major`, ceiling 14): 측정 가능한 상태 변화나 열화 징후(P-F 구간)가 전혀 없는 갑작스러운 파단·순수 무작위 고장도 CBM만으로 사전 포착·예방할 수 있다고 단정한다.
- TCBM-E004 (`major`, ceiling 14): 신뢰도·수명 모델(R(t)·MTBF)을 알 수 없거나 적용이 어려울수록 TBM이 적합하다고 논리를 뒤집어 설명하거나, 마모 경향 없는 무작위 고장에 주기 교체가 최선이라고 주장한다.
- TCBM-E005 (`major`, ceiling 14): 설비 중요도·고장 결과나 열화 추적 가능성을 배제한 채 설비 구매 단가나 설치된 센서 수 하나만으로 적용 우선순위가 결정된다고 주장한다.
- TCBM-E006 (`major`, ceiling 14): 한 번 정한 TBM/CBM 전략은 운전 조건·데이터 변화에도 변경할 수 없다고 보거나, 모든 설비는 고장 후 수리(CM/Run-to-Failure)만 수행하면 된다고 주장한다.

<!-- BEGIN CANONICAL_FACT_ANCHORS_SYNC (auto-generated by scripts/sync_topic_sheets.py; do not edit manually) -->
## Canonical Fact Anchors Snapshot (`rubrics/topic_packs/preventive_tbm_condition_based_cbm_maintenance_priority_selection/fact_anchor.json`)

- **topic_id**: `preventive_tbm_condition_based_cbm_maintenance_priority_selection`
- **title_ko**: 예방보전(TBM)과 상태기반보전(CBM)의 차이점 및 적용 우선순위 선정방안
- **question_type**: `IMPLEMENTATION_EVALUATION` | **difficulty**: `DESIGN_EVALUATION` | **anchors**: `7`

- `tbm_cbm_01_tbm_cbm_definition_and_trigger_basis` (`must`): ISO 14224 및 IEC 60300-3-11 기준에서 예방보전(PM)은 고장·성능저하 확률을 줄이기 위해 고장 전에 수행하는 보전이다. 시간기반보전(TBM: Time-Based Maintenance)은 경과 시간·운전시간·사용횟수 등 정해진 주기를 트리거로 계획 교체·복원을 수행하며, 상태기반보전(CBM: Condition-Based Maintenance)은 진동·온도·전류·윤활유·초음파 등 설비의 물리적 상태 지표를 주기적·연속적으로 모니터링해 열화 징후·기준치 초과 시 보전을 수행한다. 두 기법 모두 고장 발생 후 복구하는 사후보전(CM)과 구분되며, CBM의 상태 감시 데이터와 운전이력이 축적되면 잔존수명(RUL) 예측 기반 예지보전(PdM)의 토대가 된다.
- `tbm_cbm_02_failure_pattern_pf_interval_and_applicability` (`must`): TBM과 CBM은 대상 설비의 고장 패턴과 열화 가시성에 따라 기술적 성립 조건이 다르다. TBM(정기 복원·교체)은 마모·피로·노후처럼 사용시간에 따라 고장률이 증가하는 연령 의존형(Wear-out) 고장 패턴과 유효한 수명 분포·마모 한계가 식별될 때 적합하며, 고장률이 일정한 무작위(Random) 고장이나 초기고장에 일괄 적용하면 불필요한 과잉정비와 분해·조립 과정의 작업유발고장을 늘릴 수 있다. CBM(상태감시)은 잠재고장(P)에서 기능고장(F)으로 진행하는 동안 측정 가능한 물리적 열화 징후와 충분한 P-F 구간(Potential-to-Functional failure interval)이 존재하고, 점검·감시 주기가 P-F 구간보다 충분히 짧게(통상 P-F/2 이하) 설정될 때 성립한다.
- `tbm_cbm_03_cost_structure_tradeoff_and_risk_comparison` (`must`): 비용 구조와 위험 측면에서 TBM과 CBM 중 어느 한 기법이 모든 설비에 무조건 저렴하거나 우월하지 않다. TBM은 센서·신호처리·진단 플랫폼 초기 투자비와 분석 인력 부담이 작고 일정 수립이 단순하지만, 잔존수명이 충분한 건전 부품을 조기 교체하는 과잉보전 비용과 정비 개입에 따른 인적 오류·초기 고장 위험이 수반된다. CBM은 불필요한 부품 교체와 돌발 정지(비계획 다운타임)를 줄여 유지보수 수행비용을 절감할 수 있으나, 계측 센서·데이터 수집·진단 모델 구축 및 운영·분석 역량에 초기·운영 투자비용(CAPEX/OPEX)이 발생하므로 생애주기비용(LCC)과 기대 편익을 비교해 선정해야 한다.
- `tbm_cbm_04_asset_criticality_and_consequence_first_screening` (`must`): 보전 적용 우선순위 선정에서는 먼저 설비 중요도(Criticality)와 고장 결과(Failure Consequence)를 선행 평가해야 한다. 안전·환경 영향, 플랜트 정지(Plant Shutdown) 및 공정 중단 위험, 예상 다운타임·생산 손실, 예비품 조달 리드타임이 큰 중요 설비를 우선 관리 대상으로 선별한다. 반대로 고장 영향이 경미하고 온라인 전환·교체나 사후 복구가 용이한 비중요·단순 설비는 열화 측정이 가능하더라도 고비용 CBM/TBM을 일괄 적용하지 않고 사후보전(CM/Run-to-Failure)으로 분류해 보전 자원을 집중한다. 단순히 설비 구매 단가나 설치된 센서 수만으로 적용 우선순위를 정하지 않는다.
- `tbm_cbm_05_measurability_degradation_predictability_decision_logic` (`must`): 중요도 평가로 선별된 핵심 설비 내부에서는 상태 측정 가능성과 열화 추적·예측 가능성에 따라 보전 기법을 공학적으로 분기한다. ① 진동·온도·전류 등 상태 지표를 측정할 수 있고 열화 추세(P-F 구간)를 추적·예측할 수 있는 설비는 이상 징후 기반 선제 대응을 위해 CBM을 우선 적용한다. ② 상태 측정이 어렵거나 P-F 구간이 너무 짧지만 통계적·경험적 마모 수명 모델(예: 신뢰도 모델 R(t), MTBF, 와이블 수명 분포)이 확보된 경우에는 고장 전 선제 교체를 위해 TBM(주기 교체·복원)을 선정한다. 즉 TBM은 수명·신뢰도 모델을 모를 때 대안으로 쓰는 기법이 아니라 신뢰할 수 있는 마모형 수명 근거가 있을 때 성립한다. ③ 급작스러운 파단·순수 무작위 고장으로 열화 추적도 연령 기반 수명 예측도 곤란하거나 숨은고장(Hidden Failure)이 지배적이면 TBM/CBM 단독 적용에 그치지 않고 고장탐지시험(Proof Test)·이중화·공정 재설계를 병행한다.
- `tbm_cbm_06_priority_selection_procedure_and_evaluation_matrix` (`must`): 예방보전과 상태기반보전의 적용 우선순위 선정은 '설비 분석 → 의사결정 판단 → 전략 배정'의 단계적 절차로 수행한다. ① 시스템 경계·대상 설비를 식별하고 고장 결과·중요도(안전·플랜트 정지·예상 다운타임·생산 손실)를 평가해 핵심 대상을 구분한다. ② 각 고장 모드의 고장 패턴(마모형 vs 무작위), 상태 감시·열화 추적 가능성(센서·진단 가용성 및 P-F 구간), 수명 모델(R(t)·MTBF) 유무를 판별한다. ③ 예비품 보유·조달 리드타임, 교체·수리 소요시간, 정비창(Maintenance Window) 및 생애주기비용(LCC/ROI)을 검토한다. ④ 중요도와 열화 추적 가능성·경제성을 결합한 의사결정 매트릭스 또는 RCM 논리 트리로 설비별 CBM·TBM·CM·재설계/이중화 적용 우선순위와 실행 계획을 확정한다.
- `tbm_cbm_07_dynamic_feedback_monitoring_and_strategy_transition` (`important`): TBM·CBM·CM 보전 전략은 한 번 배정한 뒤 영구 고정하는 것이 아니라 운전 중 모니터링과 피드백을 통해 지속적으로 재평가·수정한다. 실제 고장·정지 이력, 상태감시 알람 적중률·오경보율, 예비품 수급·가격 변화, 수명 모델(R(t)) 정확도, 수리 소요시간, 설비 구조 변경 및 가동률·비용 실적을 정기 점검해 기대 효과가 낮거나 비용이 과다하면 보전 기법을 전환한다(예: 센서·이력 축적에 따른 TBM→CBM 고도화, 상관성·경제성 부족 시 CBM→TBM/CM 조정). 또한 단순 보전 행위 자체보다 설비 가동률 향상·유지를 목적으로 전문 인력, 원격 진단, 스마트 센서 등 실행 체계를 정비한다.
<!-- END CANONICAL_FACT_ANCHORS_SYNC -->
