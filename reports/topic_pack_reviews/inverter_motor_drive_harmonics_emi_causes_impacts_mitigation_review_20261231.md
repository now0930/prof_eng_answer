# Topic Pack Review Report: inverter_motor_drive_harmonics_emi_causes_impacts_mitigation (2026-12-31, v3)

- Topic ID: `inverter_motor_drive_harmonics_emi_causes_impacts_mitigation`
- Reviewer: `gemini-4-neon` (delegated AI review)
- Revision: `3` (기존 `imhe_01`~`imhe_07` Anchor ID 유지 + `imhe_08_standards_and_quantitative_criteria` 추가)
- Primary Sources:
  - IEEE Std 519 (*IEEE Standard for Harmonic Control in Electric Power Systems*)
  - IEC 61800-3 (*Adjustable speed electrical power drive systems — Part 3: EMC requirements and specific test methods*)
  - IEC 60034-17 / IEC 60034-25 (*Converter-fed induction motors*)
  - Mohan, Undeland & Robbins, *Power Electronics: Converters, Applications, and Design*
  - 『원리로 이해하는 전력전자공학 2판』 Chapter 3·Chapter 6

## v3 Refinement Summary
- **결정론적 오답/불변조건 3종 추가 (`IMHE-E006` ~ `IMHE-E008`)**:
  - `IMHE_WRONG_HARMONIC_ORDER_6TH` (`imhe_e006_wrong_characteristic_harmonic_order`): 3상 6-펄스 정류기 특성 고조파를 `5·6·11·13차`(6차 포함)로 잘못 서술하는 오류 검출. 3·6·9차 영상분(3n) 구분 서술은 오탐하지 않도록 경계화.
  - `IMHE_POSITIVE_SEQ_HARMONIC_OVERSPEED` (`imhe_e007_positive_sequence_harmonic_overspeed_drive`): 정상분 고조파(`6n+1`)가 목표 속도보다 빠르게 설비를 구동한다고 단정하는 오류 검출. 동기속도가 기본파의 `(6n+1)`배라 슬립(s)이 커져 토크 리플·추가 손실·발열을 유발한다는 물리적 근거 반영.
  - `IMHE_INPUT_FILTER_ROLE_CONFUSION` (`imhe_e008_input_filter_role_confusion`): 인버터 입력단 리액터/LPF의 핵심 목적을 외부 고조파 유입 방지로 혼동하는 오류 검출. 정류부 고조파의 계통 유출 억제·파형 개선이 핵심임을 명시하고 부수적 효과를 병기한 문장은 오탐하지 않도록 가드 추가.
- **`logic_check.json` `machine_contract` 및 `deterministic_checks.enabled: true` 연결**: 3개 전용 `violation_only: true` 오류 요구 ID(`imhe_err_wrong_characteristic_harmonic_order`, `imhe_err_positive_seq_harmonic_overspeed`, `imhe_err_input_filter_role_confusion`)와 `invariant_bindings`(`major`, ceiling `15.0`)로 분리해 결정론적 `WRONG` 판정과 `logic_check_evaluation.findings` 및 위반 `source_span`/`evidence_text`를 기록하면서도 `imhe_01`/`imhe_04`/`imhe_06`의 정당한 긍정 서술 점수를 보존.
- **LaTeX `\frac{dv}{dt}` / `\frac{di}{dt}` 인식 보강 (`imhe_02`)**: `I = C \frac{dv}{dt}` 표기가 스위칭(`IGBT`/`Commutation`) 맥락과 함께 쓰일 때 정당하게 `SATISFIED`로 인정되도록 확장.
- **누락 핵심 요소 보강 (`imhe_04`, `imhe_06`, `imhe_07`, `imhe_08`)**:
  - 영상분(`3n`: 3·6·9차) 고조파 영향(중성선 과전류·변압기 과열) 반영.
  - 전동기 본체 영향(베어링 전식 Bearing Current/EDM, 서지 전압·부분방전 기반 권선 절연 열화) 반영 및 통신 채널 반사파와의 분리.
  - EMI 전용 대책(CM/DM 초크 EMI 필터, 출력 `dv/dt`·정현파/사인파 필터, 실드 케이블 360° 본딩) 반영.
  - 국제 규격 및 정량 기준(`imhe_08_standards_and_quantitative_criteria`, `importance: "optional"`): `IEEE Std 519`(PCC 기준 THD/TDD), `IEC 61800-3`(설치 환경 범주 C1~C4 방출·내성), `IEC 60034-17/25`.
- **온톨로지 비충돌 유지**: 신규/수정 `keywords`·`core_terms`는 `grading_ontology/engineering_concepts.json` exact alias와 0건 충돌을 유지한다.
- **개인정보 분리**: 사적 답안·세션 ID·호스트 경로 미포함 확인.

## Decision
- **APPROVED** for Topic Pack v3 update and generated rubric bank promotion (`fact_registry` 승격은 별도 1차 출처 정밀 대조 후 진행).
