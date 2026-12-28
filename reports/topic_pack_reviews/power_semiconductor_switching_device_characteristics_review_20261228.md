# Topic Pack Review Report: power_semiconductor_switching_device_characteristics (2026-12-28)

- Topic ID: `power_semiconductor_switching_device_characteristics`
- Reviewer: `gemini-4-neon` (delegated AI review)
- Review Scope: Repair copy-paste contamination from `industrial_wireless_hart_isa100` in existing `a01`–`a05` statements, `README.md`, `model_answer.json`, `logic_check.json`, and `docs/topic_sheets/`, and add `a06` (MOSFET body diode & WBG SiC/GaN) and `a07` (gate drive, thermal & protection).
- Primary Sources:
  - 『원리로 이해하는 전력전자공학 2판』 Chapter 2 (전력용 반도체 스위치)
  - Mohan, Undeland & Robbins, *Power Electronics: Converters, Applications, and Design*
  - Rashid, *Power Electronics: Circuits, Devices, and Applications*
  - IEC 60747 series (*Semiconductor devices*)

## Source Alignment & Scope Boundary Verification
- **기존 Topic 경계**: `power_electronics_converters_motor_drive_control`의 7개 exclusive 문항 및 `rectifier_source_inductance_commutation_overlap`의 정류기 파형·중복각 범위를 침범하지 않도록 단독 `'전력변환기'`, `'인버터'`, `'정류기'`, `'PWM'` alias를 배제했다.
- **오염 제거**: 기존 파일에 잔존하던 `WirelessHART`, `ISA100.11a`, `TDMA`, `RF 사이트 서베이`, `배터리` 문구와 잘못 연결된 `source_sheet`를 전면 제거·교정했다.
- **온톨로지 비충돌**: `fact_anchor.json`의 `keywords`/`core_terms`는 `grading_ontology/engineering_concepts.json`의 exact alias와 0건 충돌하도록 다단어 구문으로 작성했다.
- **Fact Anchors (7건)**: `a01`~`a05`(ID 유지, 내용 복구·보강) + `a06`~`a07`(신규).
- **오답·과장 규칙 (4건)**: `PSW-E001`~`PSW-E004` 및 인용·부정 가드를 반영했다.

## Decision
- **APPROVED** for Topic Pack source registration and generated rubric bank promotion (`fact_registry` 승격은 별도 1차 출처 정밀 대조 후 진행).
