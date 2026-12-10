# reliability_block_diagram_importance_analysis_redundancy_design

## 개요
- 제목: 신뢰성 블록도(RBD) 작성절차, 부품 중요도 분석 및 중복설계 적용방안
- 문항 유형: `IMPLEMENTATION_EVALUATION` / 난이도: `DESIGN_EVALUATION` / 중요도: `HIGH`
- 주 출처:
  - IEC 61078, *Reliability block diagrams*
  - Marvin Rausand & Arnljot Høyland, *System Reliability Theory: Models, Statistical Methods, and Applications*
  - IEC 60812, *Failure modes and effects analysis (FMEA and FMECA)*
  - IEC 61025, *Fault tree analysis (FTA)*
  - IEC 61508-6 / IEC 61511-1 (*Functional safety — Voting, CCF/β-factor, diagnostics & proof-test boundary*)
  - NASA, *Fault Tree Handbook with Aerospace Applications* / *System Reliability Engineering*

## 소유 범위 및 기존 Topic 경계
- 본 Topic Pack은 신뢰성 블록도(RBD) 작성절차, 부품 중요도 분석 및 중복설계 적용방안 문항군으로서, **① RBD 성공 논리 정의와 작성 절차(경계·블록 분할·직병렬/k-out-of-n 연결·수식·검증)**, **② FMEA·FTA·RBD·중요도 분석의 출발 질문과 논리 방향 구분**, **③ 계장 루프 기능·신호 형식(4–20 mA)·고장 형태·원인·국부/시스템 영향 구분**, **④ 부품 중요도 분석 지표(Birnbaum·Criticality·Fussell-Vesely·RAW/RRW) 및 직렬/복합 구조 해석**, **⑤ 단일 수치에 의존하지 않는 종합 개선 우선순위 판단 기준**, **⑥ 근거 우선(왜→무엇을→어떻게) 중복설계 및 Voting 구조 선정 상충관계**, **⑦ 공통원인고장(CCF)·단일고장점(SPOF) 한계와 종합 검증 경계**를 평가한다.
- SIS/SIF 정량 신뢰도 모델링(RBD·FTA·Markov 비교, PFDavg/PFH와 demand mode, Voting Architecture, β-factor, Proof Test/Diagnostic Coverage) 단독 문항은 `functional_safety_reliability_modeling_fta_markov_rbd_ccf_pfd_pfh` 소유 범위를 유지한다.
- 계장 시스템 FMEA·FTA 적용 절차 및 활용상 차이점 단독 문항은 `instrumentation_fmea_fta_failure_analysis_procedure_application_differences` 소유 범위를 유지한다.
- PLC·DCS·SCADA·Remote I/O 이중화, Bumpless Transfer 및 RAM(MTBF/MTTR) 문항은 `plc_dcs_scada_remote_io_architecture_redundancy_availability_reliability` 소유 범위를 유지한다.
- False positive 방지: 정적 이진 가정에서 RBD와 FTA 간 논리적 쌍대 변환이 가능하다는 설명, 순수 직렬계 가정에서 최저 신뢰도 부품(예: PLC)의 중요도가 가장 높다는 예시, 오개념을 인용해 부정·교정하는 표현은 오답으로 판정하지 않는다.
