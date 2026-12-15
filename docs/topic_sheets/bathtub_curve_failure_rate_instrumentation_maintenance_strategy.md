# Topic Sheet: bathtub_curve_failure_rate_instrumentation_maintenance_strategy

## 1. 메타정보
- Topic ID: `bathtub_curve_failure_rate_instrumentation_maintenance_strategy`
- Title: 욕조곡선(Bathtub Curve)과 계장시스템 유지보수 전략
- Question Type: `IMPLEMENTATION_EVALUATION`
- Difficulty: `DESIGN_EVALUATION`
- Importance: `HIGH`
- Primary Sources:
  - IEC 60300-3-11 (*Dependability management — Part 3-11: Application guide — Reliability centred maintenance (RCM)*)
  - ISO 14224:2016 (*Petroleum, petrochemical and natural gas industries — Collection and exchange of reliability and maintenance data for equipment*)
  - IEC 61508 / IEC 61511 (*Functional safety — proof testing, self-diagnostics, and common cause failure considerations*)
  - SAE JA1011 / JA1012 (*Evaluation Criteria for / Guide to RCM Standard*: age-related vs random failure, on-condition prerequisites)
  - ISO 17359 / ISO 55001 (*Condition monitoring and diagnostics of machines* & *Asset management*)

## 2. 기존 Topic 경계 및 중복 방지
- `preventive_tbm_condition_based_cbm_maintenance_priority_selection`: TBM과 CBM의 비교 및 설비 중요도 기반 적용 우선순위 결정 절차를 단독으로 소유한다. 본 Topic은 욕조곡선(Bathtub Curve)의 3구간(초기고장기·우발고장기·마모고장기) 고장률 특성과 계장시스템의 생애주기 구간별 보전 전략 연계를 소유하며, 단독 `TBM과 CBM`, `예방보전 상태기반보전` alias를 중복 등록하지 않는다.
- `control_system_operations_maintenance_calibration_inspection_spares_kpi`: 전사 O&M 거버넌스(자산대장, 검교정·OOT, 예비품 관리, MTBF·MTTR·Availability KPI, CMMS/EAM)를 소유한다. 본 Topic은 단독 `유지보수 전략`, `예비품 관리`, `검교정 주기`를 `routing_aliases`에 두지 않는다.
- `reliability_block_diagram_importance_analysis_redundancy_design` 및 `instrumentation_fmea_fta_failure_analysis_procedure_application_differences`: RBD 작성절차·중요도 분석 및 FMEA/FTA 기법을 소유한다.
- 주의: 본 Topic의 `fact_anchor.json` `keywords`/`core_terms`에는 `grading_ontology/engineering_concepts.json`의 기존 alias와 정확히 일치하는 용어(예: 단독 `"MTTR"`, `"proof test interval"`, `"full proof test"`, `"체계적 고장"`, `"systematic failure"`)를 두지 않는다. 개인 학습 이력이나 사설 블로그 내용도 정본 Fact에 포함하지 않는다.

## 3. Fact Anchors (BT-01 ~ BT-07)
1. `bt_01_bathtub_curve_three_regions_definition` (`must`): 욕조곡선(Bathtub Curve)은 계장설비·시스템의 운전시간 경과에 따른 순간 고장률(Hazard/Failure Rate) 변화를 나타내는 대표 신뢰성 모델로, 시간 경과에 따라 고장률이 높고 감소하는 초기고장기(Early/Infant Mortality), 고장률이 비교적 낮고 일정한 우발고장기(Random/Useful Life), 노후화와 열화 누적으로 고장률이 상승하는 마모고장기(Wear-out)의 세 구간으로 구분된다.
2. `bt_02_early_failure_causes_and_burnin_commissioning` (`must`): 초기고장기의 고장은 설계 결함뿐 아니라 제조·조립·설치·배선·초기설정·시운전 오류에서도 발생하므로, Screening·Burn-in 시험, 공장수락시험(FAT)·현장수락시험(SAT), 시운전 점검 및 고장발생 시 고장원인분석(RCA)을 통한 제조사·설계 피드백으로 초기 결함을 조기 검출·제거한다.
3. `bt_03_random_failure_characteristics_and_countermeasures` (`must`): 우발고장기(유효수명 구간)는 일반 욕조곡선 모델에서 고장률이 비교적 일정하고 개별 고장의 발생 시점을 사전 예측하기 어려운 무작위 고장이 지배적이므로, 정기 기능시험과 자체진단으로 잠재고장을 확인하고 열화 징후가 관측되는 고장모드에만 상태감시(CBM)를 적용하며 예측이 어려운 고장에는 이중화·예비품 확보·필요 시 고장 후 교체(Run-to-Failure)를 고장 영향에 맞게 조합한다.
4. `bt_04_wearout_failure_tbm_cbm_and_renewal` (`must`): 마모고장기는 설계수명 도래 또는 사용시간·운전횟수 증가에 따른 부품 노후화와 열화 누적으로 고장률이 증가하는 구간이며, 수명과 고장률의 관계가 확인된 부품에는 예방교체(TBM)를, 열화 상태 측정·추적이 가능한 설비에는 상태기반교체(CBM)를 적용하고 실제 운전환경과 제조사 수명자료를 함께 검토하여 수리·설비갱신 및 단종 부품 예비품 확보를 수행한다.
5. `bt_05_cbm_tbm_observability_and_life_prerequisites` (`must`): 유지보수 전략은 욕조곡선의 구간이나 설비 중요도만으로 일률적으로 배정하지 않고 해당 고장모드의 특성과 열화 관측 가능성에 근거해 선정한다. CBM은 상태를 측정할 수 있고 측정값으로 열화 진행을 추적·예측할 수 있을 때 성립하며, TBM은 사용량·시간과 고장률의 관계가 확인되어 합리적 교체주기를 설정할 수 있을 때 성립한다.
6. `bt_06_holistic_strategy_selection_and_ccf_constraints` (`important`): 계장시스템의 유지보수 전략 선정 시에는 설비 중요도와 고장에 따른 안전·환경·생산 영향, 고장모드 및 열화 특성, 유지보수 비용과 가용도, 이중화 적용 시 공통원인고장(CCF) 배제, 부품·고장모드 단위 차별화 적용을 종합적으로 검토해야 한다.
7. `bt_07_operational_support_spares_obsolescence_and_feedback` (`important`): 구간별 핵심 공학 대책 실행을 뒷받침하기 위해 제조사와의 기술 협업 및 고장 대응시간 단축 체계, 부품별 교체 우선순위 설정, 단종(Obsolescence) 관리 및 예비품 확보, Cold/Warm Standby 대기운용 등 현장 운영 체계를 연계하고 운전·정비 실적 피드백을 통해 전략을 지속 개선한다.

## 4. 오답 및 과장 판정 규칙 (BT-E001 ~ BT-E005)
- `bt_e001_bathtub_regions_failure_rate_inverted` (`fatal`, ceiling 13): 욕조곡선의 구간별 고장률 변화 추세를 뒤집어 설명한다(예: 초기고장기는 고장률이 계속 증가한다거나, 마모고장기는 고장률이 일정하거나 감소한다고 서술).
- `bt_e002_early_failure_design_only` (`major`, ceiling 14): 초기고장의 원인이 오직 설계 단계 결함뿐이며 설치·배선·초기설정·시운전 오류와는 무관하다고 단정한다.
- `bt_e003_blanket_cbm_all_random_failures` (`major`, ceiling 14): 우발고장기의 예측 불가능한 순수 무작위 고장까지 포함해 열화 징후·측정 가능성과 무관하게 모든 우발고장은 일괄적으로 CBM만으로 해결된다고 주장한다.
- `bt_e004_blanket_tbm_without_life_relation` (`major`, ceiling 14): 수명·마모와 고장률의 상관관계가 없는 순수 무작위 고장에도 고정 주기 일괄교체(TBM)가 최선이라고 주장한다.
- `bt_e005_cbm_by_criticality_alone` (`major`, ceiling 14): CBM 적용 여부는 상태 측정·열화 추적 가능성과 무관하게 오직 설비 중요도나 설비 가격만으로 결정된다고 주장한다.
