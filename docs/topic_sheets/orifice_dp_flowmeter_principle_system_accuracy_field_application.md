# Topic Sheet: orifice_dp_flowmeter_principle_system_accuracy_field_application

## 1. 메타정보
- Topic ID: `orifice_dp_flowmeter_principle_system_accuracy_field_application`
- Title: 오리피스 차압식 유량계의 기본원리·계측시스템 구성·측정 정확도 영향요인 및 현장 적용
- Question Type: `PRINCIPLE_INTERPRETATION`
- Difficulty: `FIELD_APPLICATION`
- Importance: `HIGH`
- Primary Sources:
  - ISO 5167-1:2022 / ISO 5167-2:2022, *Measurement of fluid flow by means of pressure differential devices inserted in circular cross-section conduits running full — Part 1: General principles and requirements / Part 2: Orifice plates*
  - ASME MFC-3M, *Measurement of Fluid Flow in Pipes Using Orifice, Nozzle, and Venturi*
  - Tony R. Kuphaldt, *Lessons in Industrial Instrumentation*, "Differential Pressure Flow Measurement"
  - IEC 61511-1, *Functional safety — Safety instrumented systems for the process industry sector* (SIF verification & proof-test boundary)

## 2. 기존 Topic 경계 및 중복 방지
- `flow_measurement_meter_principles_velocity_selection`: 배관 유량계 전반(차압식·층류식·터빈·와류·전자기·초음파·코리올리스·열식 등)의 측정원리 비교, 체적/질량유량 정의, 저장량 변화 순유량, 유량계 종합 선정 기준 및 도압관 막힘 진단 보류(`scope_unresolved`) 경계를 소유한다.
- `differential_pressure_level_measurement_density_compensation_wet_leg_dry_leg_remote_seal_error`: 탱크/드럼 차압식 액위 측정, wet/dry leg, 밀도 보상 및 원격 다이어프램 씰 오차를 소유한다.
- `instrumentation_installation_wiring_impulse_tubing_inspection_codes`: 계장 튜빙·도압관 배관 시공, 굽힘, 경사, 지지, 압력 시험 및 현장 검사 기준을 소유한다.
- `final_control_element_sil_sis_esd_valve_partial_stroke_test` 및 `sil_target_determination_risk_reduction_and_lifecycle`: SIF 설계, SIL 목표 결정, PFDavg/PFH 검증 및 Proof Test 체계 자체를 소유한다.
- 본 Topic(`orifice_dp_flowmeter_principle_system_accuracy_field_application`)은 **오리피스 차압식 유량계 단독 25점 종합 문항군**으로서, **① 연속방정식·베르누이·vena contracta·$\Delta P \propto Q^2$ 및 제곱근 연산 원리**, **② 오리피스판·압력 탭·도압관·차압전송기·신호처리기/DCS 계측시스템 구성(단일 개소 제곱근 연산)**, **③ 유체 밀도·점도·온도·압력 변화 및 보정**, **④ 상류 유동 교란·직관부 길이($\beta$비·표준 근거)·오리피스 기하/방향/모서리·압력 탭 확인**, **⑤ 제곱근 관계로 인한 저유량 차압 급감(유량 1/2 → 차압 1/4)·SNR·영점 오차·제한적 turndown**, **⑥ 도압관 막힘·누설·기포·응축액·동결 방지 및 영점 점검**, **⑦ 무작위/계통 오차 구분 및 교정 주기 단축만으로 SIL/SIF 입증 불가 경계**를 소유한다.
- 주의: 본 Topic의 `fact_anchor.json`에는 단독 `"오리피스"` 키워드를 넣지 않아 `flow_measurement_meter_principles_velocity_selection`의 기존 온톨로지(`orifice_plate`) 소유권과 충돌하지 않도록 유지한다.

## 3. Fact Anchors (ODP-01 ~ ODP-07)
1. `odp_01_bernoulli_continuity_square_root_principle` (ODP-01): 연속방정식($Q=Av$)과 베르누이 원리에 따라 배관 내 오리피스판으로 유로를 축소하면 vena contracta 부근에서 유속이 증가하고 정압이 감소하여 상·하류 차압($\Delta P$)이 발생한다. 유량과 차압은 대략 $\Delta P \propto Q^2$ ($Q \propto \sqrt{\Delta P/\rho}$)의 비선형 관계이므로 유량 지시에는 차압 신호의 제곱근 연산이 필요하다.
2. `odp_02_measurement_system_architecture_signal_chain` (ODP-02): 오리피스 차압 유량 계측시스템은 1차 요소(오리피스판·상/하류 압력 탭), 도압관(impulse line)·밸브 매니폴드, 2차 계기(차압전송기: 다이어프램 변위/정전용량·압저항 변환 및 4–20 mA 등 전기신호 출력), 신호처리기/DCS로 구성된다. 제곱근(Square Root) 연산은 차압전송기 또는 DCS 중 한 곳에서만 적용해야 하며 중복 적용을 피한다.
3. `odp_03_fluid_properties_density_viscosity_compensation` (ODP-03): 유체 밀도($\rho$)·점도($\mu$)·압축성 변화는 Reynolds수, 방출계수($C_d$), 기체 팽창계수($\epsilon$) 및 차압-유량 환산식에 직접 영향을 준다. 온도·압력 변동으로 밀도가 변하는 유체(특히 기체·증기)는 온도·압력 보정 또는 질량유량 보상을 적용해야 정확도를 유지할 수 있다.
4. `odp_04_installation_straight_run_geometry_orientation` (ODP-04): 상류 엘보·밸브·티 등 배관 부속품은 편류와 선회(swirl)를 유발하므로, $\beta$비($d/D$)·상류 장애물 형상·ISO 5167 등 계기 표준에 따라 충분한 상·하류 직관부 길이를 확보해야 하며 배관 조건과 무관하게 `3~5D`와 같이 고정 단축해서는 안 된다. 현장 설치 시 오리피스판의 유동 방향(베벨 방향)·동심도·상류 직각 모서리 상태·압력 탭 위치와 구경을 확인한다.
5. `odp_05_operating_range_turndown_low_flow_error` (ODP-05): $\Delta P \propto Q^2$ 관계로 인해 유량이 1/2로 감소하면 차압은 약 1/4로 줄어드므로(1/3이면 약 1/9), 저유량 구간에서는 신호 대 잡음비(SNR)가 급락하고 영점 오차와 제곱근 기울기 증폭에 의한 측정 오차가 커진다. 따라서 최소·최대 운전유량에 맞춰 전송기 span을 선정하고 오리피스 유량계의 제한적 turndown(일반적으로 약 3:1~4:1 범위, 다중 전송기 사용 시 확장)을 검토해야 한다.
6. `odp_06_field_impulse_line_diagnostics_zero_check` (ODP-06): 현장 운전 시 도압관(impulse line) 막힘, 누설, 액체 배관 내 기포 포집, 기체·증기 배관 내 응축액 축적, 동결은 차압 편향이나 응답 지연을 일으킨다. 유체 상(액체·기체·증기)에 따른 도압관 경사·벤트/드레인·씰 포트 배치를 확인하고, 정기적 영점(zero) 확인·균압(equalizing) 점검·진단을 수행해야 한다.
7. `odp_07_error_classification_and_sis_sil_boundary` (ODP-07): 반복 측정은 우연(무작위) 오차의 분산 평가 및 정밀도 확인에 유효하지만 편향·영점 이동·설치 교란 등 계통 오차를 제거하지 못하므로 주기적 교정과 현장 점검이 필요하다. 또한 계측기가 안전계장기능(SIF)에 포함될 때 SIL 등급 만족 여부는 교정·점검 주기 단축만으로 결정·입증되지 않으며, 전체 SIF 아키텍처·고장률·PFDavg·proof-test 기준에 따라 검증해야 한다.

## 4. 오답 및 과장 판정 규칙 (ODP-E001 ~ ODP-E006)
- ODP-E001: 오리피스 차압 유량계에서 유량이 차압에 선형 비례($Q \propto \Delta P$)하거나 제곱근 처리가 불필요하다고 단정한다.
- ODP-E002: 상류 곡선부·엘보 이후 직관부가 배관 조건·$\beta$비와 무관하게 `3~5D`면 충분하다고 단정한다.
- ODP-E003: 유량이 절반이 되어도 차압이 절반만 감소한다거나 오리피스 저유량 오차·turndown 제약이 없다고 단정한다.
- ODP-E004: 반복 측정만으로 계통 오차를 제거하거나 없앨 수 있다고 단정한다.
- ODP-E005: 교정 또는 점검 주기를 단축하기만 하면 SIL 등급이 자동 만족·입증된다고 단정한다.
- ODP-E006: 유체 밀도·점도·온도·압력이 변해도 차압 유량 측정 정확도에 영향이 없거나 보정이 불필요하다고 단정한다.
