# Topic Pack Review Report: inverter_motor_drive_harmonics_emi_causes_impacts_mitigation (2026-12-30, v2)

- Topic ID: `inverter_motor_drive_harmonics_emi_causes_impacts_mitigation`
- Reviewer: `gemini-4-neon` (delegated AI review)
- Revision: `2` (기존 `imhe_01`~`imhe_07` Anchor ID 유지)
- Primary Sources:
  - IEC 61800-3 (*EMC requirements for adjustable speed electrical power drive systems*)
  - IEEE Std 519 (*Harmonic control in electric power systems*)
  - IEC 60034-17 / IEC 60034-25 (*Converter-fed induction motors*)
  - Mohan, Undeland & Robbins, *Power Electronics: Converters, Applications, and Design*
  - 『원리로 이해하는 전력전자공학 2판』 Chapter 3·Chapter 6

## v2 Refinement Summary
- **동손·철손 및 모터/케이블 구분 반영 (`imhe_04`)**: 동손($P_{cu}=I^2R$, 3상 케이블 $P_{cable}=3I_{\mathrm{rms}}^2R$, $R=\rho L/A$; 표피·근접효과에 따른 교류 저항 증가)과 철손(히스테리시스 $P_h \propto fB_{\max}^n$, 와전류 $P_e \propto f^2B_{\max}^2t^2$; 적층 강판으로 와전류 저감)을 구분하고, 모터에서는 둘 다 발생하지만 일반 전력 케이블에서는 철손이 해당하지 않음을 명시했다.
- **반사파 오버슈트와 손실의 물리적 인과 구분 (`imhe_04`)**: 반사파·전압 오버슈트의 직접 위험은 권선 분포정수 특성에 따른 첫 번째 턴 부근 전압 집중 및 턴 간 절연 전계 스트레스·부분방전·절연 열화이며, 반사파 오버슈트가 곧바로 동손·철손 증가나 정상 절연 턴 간 직접 도전성 전류를 의미하지 않음을 명시했다.
- **입력단/출력단 저감 역할 분리 및 거리 감쇠 물리 근거 (`imhe_06`, `imhe_07`)**: 입력단 저감(6-펄스 5·7·11·13차: AC/DC 리액터·다중펄스·AFE·AHF)과 출력단 저감(PWM·dv/dt·공통모드: dv/dt 필터·정현파 LC 필터·CM 초크·축 접지) 역할을 구분하고, 원거리장 $1/d^2$·근거리장 $1/d^3$ 감쇠 특성을 보강했다.
- **오답 규칙 추가 (`IMHE-E005`)**: 일반 전력 케이블 철손 단정, 반사파 오버슈트 = 동손/철손 증가 직접 동일시, 정상 절연 턴 간 직접 도전성 전류 단정, 통신선만 영향/전동기 무관 단정에 대해 인용·부정 가드를 갖춘 결정론적 오답 판정을 추가했다.
- **온톨로지 비충돌 유지**: `fact_anchor.json`의 `keywords`/`core_terms`는 수정하지 않아 `grading_ontology/engineering_concepts.json` exact alias와 0건 충돌을 유지한다.
- **앵커 인벤토리 호환성**: 기존 7개 Anchor ID(`imhe_01`~`imhe_07`)를 그대로 유지한다.
- **개인정보 분리**: 사적 답안·세션 ID·호스트 경로 미포함 확인.

## Decision
- **APPROVED** for Topic Pack v2 update and generated rubric bank promotion (`fact_registry` 승격은 별도 1차 출처 정밀 대조 후 진행).
