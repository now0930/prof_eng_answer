# instrumentation_fmea_fta_failure_analysis_procedure_application_differences

## 개요
- 제목: FMEA(고장모드 영향분석)와 FTA(결함수 분석)의 수행절차 및 활용상 차이점
- 문항 유형: `COMPARE_SELECTION` / 난이도: `FIELD_APPLICATION` / 중요도: `HIGH`
- 주 출처:
  - IEC 60812, *Failure modes and effects analysis (FMEA and FMECA)*
  - IEC 61025, *Fault tree analysis (FTA)*
  - NASA, *Guideline for Failure Modes and Effects Analysis and Risk Assessment* (GSFC-HDBK-8004)
  - NASA, *Fault Tree Handbook with Aerospace Applications*
  - David J. Smith, *The Safety Critical Systems Handbook* (4th ed., Chapter 5, "Reliability Modeling Techniques")
  - IEC 61511-1 (*Functional safety — Safety instrumented systems for the process industry sector*, boundary reference)

## 소유 범위 및 기존 Topic 경계
- 본 Topic Pack은 계장 시스템 고장 원인·영향 분석을 위한 FMEA와 FTA 비교·적용 문항군으로서, **① FMEA의 귀납적(Bottom-Up) 정의와 고장모드·영향 중심 본질**, **② FMEA 적용 절차(범위·경계 정의, 고장모드 식별, 영향/원인 분석, 검출/위험평가, 개선조치·검증)**, **③ 계장 루프의 기능·신호범위(4–20 mA)·고장모드·원인 구분 및 도압관 막힘 분석 경계**, **④ FTA의 연역적(Top-Down) 정의와 Top Event·AND/OR 게이트 논리**, **⑤ FTA 적용 절차(모호하지 않은 Top Event 정의, 결함수 전개, 정성·정량 평가, 개선대책 검증)**, **⑥ FMEA vs FTA 활용상 차이점(방향·질문·조합논리·강점/한계)**, **⑦ 수명주기 내 상호 보완 활용 및 신뢰도/SIL 검증 경계**를 평가한다.
- SIS/SIF 정량 신뢰도 모델링(RBD·FTA·Markov 비교, PFDavg/PFH와 demand mode, Voting Architecture, β-factor, Proof Test/Diagnostic Coverage) 단독 문항은 `functional_safety_reliability_modeling_fta_markov_rbd_ccf_pfd_pfh` 소유 범위를 유지한다.
- HAZOP·LOPA·IPL 및 Target SIL 할당은 `hazop_lopa_ipl_risk_reduction_sil_target_allocation`, HIPPS 과압보호 Voting 구조는 `hipps_overpressure_protection_relief_system_2oo3_1oo2_architecture`, SIL 수명주기 목표 결정은 `sil_target_determination_risk_reduction_and_lifecycle` 소유 범위를 유지한다.
- False positive 방지: 하나의 FTA 트리가 단일 Top Event를 기준으로 전개된다고 설명하는 것은 정상이며, 오개념을 인용해 부정·교정하는 표현은 오답으로 판정하지 않는다.
