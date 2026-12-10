# Topic Pack Review Report: reliability_block_diagram_importance_analysis_redundancy_design (2026-12-10)

- Topic ID: `reliability_block_diagram_importance_analysis_redundancy_design`
- Reviewer: `gemini-4-neon` (delegated AI review)
- Primary Sources:
  - IEC 61078 (*Reliability block diagrams*)
  - Marvin Rausand & Arnljot Høyland (*System Reliability Theory: Models, Statistical Methods, and Applications*)
  - IEC 60812 (*Failure modes and effects analysis (FMEA and FMECA)*)
  - IEC 61025 (*Fault tree analysis (FTA)*)
  - IEC 61508-6 / IEC 61511-1 (*Functional safety — Voting, CCF/β-factor, diagnostics & proof-test boundary*)
  - NASA (*Fault Tree Handbook with Aerospace Applications* / *System Reliability Engineering*)

## Source Alignment & Scope Boundary Verification
- **기존 Topic 경계**:
  - `functional_safety_reliability_modeling_fta_markov_rbd_ccf_pfd_pfh` (SIS/SIF 정량 신뢰도 모델링: RBD·FTA·Markov 비교, PFDavg/PFH와 demand mode, Voting Architecture, β-factor, Proof Test/Diagnostic Coverage),
  - `instrumentation_fmea_fta_failure_analysis_procedure_application_differences` (계장 시스템 고장 원인 분석을 위한 FMEA·FTA 적용 절차 및 활용상 차이점),
  - `plc_dcs_scada_remote_io_architecture_redundancy_availability_reliability` (PLC·DCS·SCADA·Remote I/O 이중화, Bumpless Transfer 및 RAM/MTBF/MTTR),
  - `hipps_overpressure_protection_relief_system_2oo3_1oo2_architecture` 및 `hazop_lopa_ipl_risk_reduction_sil_target_allocation` (HIPPS 과압보호 및 HAZOP/LOPA/IPL)
  와 소유 영역이 겹치지 않도록 `routing_aliases`에 단독 `"RBD"`, `"FTA"`, `"FMEA"`, `"Markov"`, `"PFDavg"`, `"PFH"`, `"1oo1 1oo2 2oo2 2oo3"`, `"PLC DCS 이중화"`를 배제하고 RBD 작성절차·부품 중요도 분석·근거 기반 중복설계 적용방안 문항군으로 한정했다.
- **온톨로지 비충돌**: `fact_anchor.json`의 `keywords`/`core_terms`가 `grading_ontology/engineering_concepts.json`의 기존 alias와 0건 일치함을 확인했다(`_ontology_anchor_alias_index()` 검증 완료).
- **Fact Anchors (7건)**: `rir_01`~`rir_07`이 각 독립 공학 주장을 원자적으로 소유한다.
- **오답·과장 규칙 (6건)**: `RIR-E001`~`RIR-E006`을 `logic_check.json` 및 bounded domain policy(`grading/evidence/rbd_importance_redundancy_anchor_policy.py`)에 반영한다.
- **개인 학습 이력 분리**: `AGENTS.md` (2026-11-11) 원칙에 따라 개인 시험 답안·자기점검 체크리스트를 제외하고 보편 공학 원리·절차·근거 기준만 정본 Fact로 수록했다.

## Decision
- **APPROVED** for Topic Pack source registration and generated rubric bank promotion (`fact_registry` 승격은 별도 1차 출처 정밀 대조 후 진행).
