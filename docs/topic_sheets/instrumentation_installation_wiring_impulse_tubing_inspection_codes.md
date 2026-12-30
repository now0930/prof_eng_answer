# 계측설비 설치·배선·도압배관·시공검사 및 기술기준

## 1. Topic identity

- Topic ID: `instrumentation_installation_wiring_impulse_tubing_inspection_codes`
- Criterion: `IC-2027-W-4-9`
- Lane: `SOFTWARE_LLM_LANE_A`
- Primary Question Type: `IMPLEMENTATION_EVALUATION`
- Difficulty: `FIELD_APPLICATION`
- Historical frequency: 사용하지 않음

## 2. 출제 의도

이 Topic은 cable tray나 impulse tubing 항목을 단순 나열하는 문제가 아니다. 승인된 설계의도가 실제 현장 설치에 정확히 구현되었는지 평가하고, 부적합을 inspection·punch·as-built evidence로 닫을 수 있는지를 평가한다.

핵심 답안 흐름은 다음과 같다.

`승인기준 확인 → 현장 설치 → 배선·도압배관 품질 → 검사·Punch → As-built reconciliation`

본 Topic은 이 종합 설치·인수 흐름을 중심 문제 단위로 유지한다. Cable-only, impulse-line-only,
punch-only 질문은 각각 해당 subset만 필수로 평가한다. `model_answer.json`의 선택된 pattern이
문항별 필수 anchor를 정하며, 33개 fact anchor 전체를 모든 답안에 공통 요구하지 않는다.

## 3. 설치 기준의 출발점

설치 전에 적용 법규·인허가 요구, project Design Basis/specification, approved drawing, hook-up/termination drawing, vendor instruction과 적용 표준을 확인한다.

문서 간 요구사항이 충돌하면 현장 작업자가 임의로 선택하지 않는다. Clarification, technical query 또는 deviation 등 승인된 절차로 기준을 확정한 후 시공한다.

## 4. 기기 위치와 접근성

Instrument의 location, elevation, orientation과 tapping point는 승인도면과 현장 간섭조건을 확인한다.

다음 작업이 가능한 접근성이 필요하다.

- Calibration
- Isolation
- Drain / vent
- Manifold operation
- Terminal inspection
- Maintenance replacement

구조물, piping, hot surface, vibration source와의 간섭도 확인한다.

## 5. Cable route와 mechanical protection

계장 cable은 승인된 tray·conduit·support route를 따른다.

- Sharp edge와 crushing 방지
- Excessive pulling tension 방지
- Minimum bend radius 준수
- Heat source와 water accumulation 위험 회피
- Mechanical damage 위험부 protection
- Cable support와 entry strain 관리

Power, motor/VFD와 low-level instrumentation cable의 segregation은 Topic 1의 EMC 설계를 현장에서 구현하는 사항이다. 설치자가 임의로 separation philosophy를 변경하지 않는다.

## 6. Cable gland와 terminal

Cable gland는 cable OD, armour/shield 구조와 enclosure entry에 적합해야 한다.

Unused entry는 승인된 blanking/sealing 방법으로 닫아 enclosure integrity를 유지한다.

Terminal 작업은 conductor를 손상시키지 않는 stripping length와 승인된 ferrule/lug를 사용한다. Loose strand, 과도한 conductor 노출과 접촉불량을 방지한다.

Cable, core, terminal, JB와 instrument tag는 도면과 일치하도록 양단에서 식별한다.

Spare core는 프로젝트 wiring philosophy에 따라 식별·절연·정리한다.

## 7. Shield와 특별 회로의 설치 경계

Shield의 one-end/both-end/360-degree termination을 선택하는 것은 Topic 1의 grounding/EMC 설계 범위이다.

본 Topic에서는 승인된 shield termination drawing이 실제 gland/JB/panel에서 올바르게 구현되었는지 확인한다.

Intrinsic-safety 또는 hazardous-area 회로는 승인된 segregation, terminal, gland/seal 조건을 보존한다. 회로 분류나 방폭기기 선정 자체는 별도 Topic의 소유이다.

## 8. Impulse tubing 공통 원칙

Impulse tubing은 가능한 짧고 단순한 route로 구성한다.

다음을 확인한다.

- Process service와 material compatibility
- Pressure / temperature rating
- Proper fitting assembly
- Internal cleanliness
- Sufficient support
- Vibration fatigue 방지
- Thermal expansion 허용
- Pocket·high point·low point 관리
- Mechanical damage protection
- Root valve / manifold / drain / vent accessibility

## 9. Service별 slope와 transmitter 위치

Impulse line slope는 모든 service에 동일하지 않다.

### Liquid service

Impulse path가 liquid-filled 상태를 유지하고 trapped gas가 측정오차를 만들지 않도록 routing, venting과 transmitter elevation을 결정한다.

### Gas service

Condensate가 impulse path에 고여 hydrostatic error를 만들지 않도록 condensate의 drain-back 방향과 transmitter elevation을 결정한다.

### Steam service

High-temperature steam이 transmitter에 직접 전달되지 않도록 condensate를 이용한 pressure transmission 철학을 적용한다. DP에서는 high/low 측 hydrostatic head가 불필요하게 달라지지 않도록 구성한다.

따라서 “모든 impulse line은 무조건 위로/아래로 slope한다”는 식의 절대 규칙은 부적절하다.

## 10. DP impulse path

DP transmitter의 high/low side는 두 pressure path의 차이를 측정한다. 따라서 두 impulse path에 불필요한 elevation, temperature 또는 liquid-column 차이가 생기면 측정값에 bias가 추가될 수 있다.

다음을 관리한다.

- Route asymmetry 최소화
- Unwanted pocket 방지
- Similar thermal exposure
- Proper support
- Correct high/low connection
- Manifold / vent / drain arrangement
- Cleanliness와 leak integrity

## 11. Installation inspection

Inspection은 최소 다음 chain을 가진다.

1. 적용도면·자재·tag 확인
2. Location / orientation / accessibility 확인
3. Cable route / gland / termination / identification 확인
4. Impulse tubing / fitting / support / manifold 확인
5. Required continuity 및 승인된 시험 확인
6. Punch 등록
7. Corrective action
8. Reinspection
9. Closure evidence
10. As-built reconciliation

Sensitive electronics가 연결된 회로의 insulation-related test는 기기 허용조건과 승인 절차를 확인한다.

## 12. FAT와 현장검사의 차이

FAT는 panel, software, logic, communication 등 공장단계 acceptance evidence가 될 수 있다.

그러나 FAT는 다음 현장 시공품질을 증명하지 않는다.

- Actual cable route
- Field gland/seal
- Junction-box termination
- Instrument mounting
- Impulse tubing slope
- Manifold / root connection
- Field support
- Punch closure
- As-built condition

따라서 field installation inspection은 별도로 필요하다.

## 13. Ownership boundary

### Topic 1 — Power / grounding / shielding / EMC

`instrumentation_power_grounding_shielding_ups_ground_loop_emc`

Grounding topology, shield termination philosophy와 EMC mitigation 선정은 Topic 1이 소유한다. Topic 2는 그 승인 설계의 physical installation을 소유한다.

### Design Basis / Code governance

`instrumentation_system_design_basis_codes_standards_specification_deviation_management`

적용 법규·표준 edition, Design Basis, project specification과 deviation governance는 이 Topic이 소유한다. Topic 2는 확정된 요구사항의 field implementation을 소유한다.

### P&ID / Loop documents

`pid_piping_instrumentation_diagram_symbols_tags_loops_control_narrative`

P&ID symbol, tag, loop와 control narrative의 설계는 해당 Topic이 소유한다. Topic 2는 승인도서와 hook-up/termination document를 현장에 구현한다.

### Hazardous area / Ex / IS selection

`hazardous_area_explosion_protection_intrinsic_safety_equipment_selection`

위험장소 분류와 Ex/IS equipment selection은 해당 Topic이 소유한다. Topic 2는 승인된 installation condition을 보존한다.

### FAT / SAT / Commissioning

`control_software_project_engineering_documents_fat_sat_commissioning_acceptance`

전체 FAT/SAT/commissioning acceptance는 해당 Topic이 소유한다. Topic 2는 field installation inspection, punch와 as-built evidence를 소유한다.

## 14. 고득점 답안 조건

고득점 답안은 다음을 포함한다.

- Applicable document hierarchy
- Field location / accessibility
- Cable route / gland / terminal 품질
- Service-specific impulse tubing
- DP high/low hydrostatic bias
- Inspection / punch / reinspection
- As-built reconciliation
- FAT와 field evidence의 구분
- 인접 Topic과 ownership boundary

## 15. Code/Standard policy

실제 프로젝트의 법규·표준 edition과 project specification은 관할 authority, 산업, client requirement와 계약조건에 따라 달라질 수 있다.

따라서 이 Topic Pack은 특정 edition 번호를 고정하지 않는다. 답안에서는 **적용 기준을 확인하고 승인된 설치 요구를 현장에 구현하며 inspection evidence로 검증하는 원칙**을 중심으로 평가한다.

Historical frequency는 근거가 없으므로 사용하지 않는다.

<!-- BEGIN CANONICAL_FACT_ANCHORS_SYNC (auto-generated by scripts/sync_topic_sheets.py; do not edit manually) -->
## Canonical Fact Anchors Snapshot (`rubrics/topic_packs/instrumentation_installation_wiring_impulse_tubing_inspection_codes/fact_anchor.json`)

- **topic_id**: `instrumentation_installation_wiring_impulse_tubing_inspection_codes`
- **title_ko**: 계측설비 설치·배선·도압배관·시공검사 및 기술기준
- **question_type**: `IMPLEMENTATION_EVALUATION` | **difficulty**: `FIELD_APPLICATION` | **anchors**: `33`

- `iiwic_scope_chain` (`core`): 계측설비 설치 품질은 설계도서·기기 요구사항을 현장 배치, 배선, cable entry/termination, impulse tubing, 식별·접근성, 검사기록과 as-built 상태로 구현하고 검증하는 end-to-end installation chain으로 평가한다.
- `iiwic_document_hierarchy` (`core`): 설치 작업은 적용 법규·인허가 요구, 프로젝트 Design Basis와 specification, 승인도면, vendor instruction, 적용 표준의 관계를 확인하고 충돌 시 임의 판단하지 않고 승인된 deviation 또는 clarification 절차로 해결한다.
- `iiwic_install_per_approved_drawings` (`core`): 기기 위치, elevation, orientation, tapping point, cable route와 tubing route는 승인도면 및 현장 간섭조건을 기준으로 시공하고 변경사항은 red-line과 as-built에 반영한다.
- `iiwic_accessibility_maintainability` (`core`): 계기는 운전·교정·분리·배수·vent·점검이 가능한 접근성을 확보하고, 주변 구조물·배관·열원·진동원과의 간섭 및 정비공간을 확인한다.
- `iiwic_environment_installation_protection` (`core`): Enclosure, cable gland, conduit/tubing entry와 sealing은 현장 물·먼지·부식·온도·진동 조건 및 승인된 보호등급/인증 조건을 훼손하지 않도록 설치한다.
- `iiwic_cable_route_mechanical_protection` (`core`): 계장 cable은 tray·conduit·support의 허용경로를 따르고 날카로운 모서리, 과도한 인장, 압착, 열원, 침수 가능부와 기계적 손상을 피하도록 배치한다.
- `iiwic_cable_separation_execution` (`core`): 전력·motor/VFD 회로와 저레벨 계장·통신 회로의 분리거리와 교차방식은 승인된 wiring/EMC 설계와 프로젝트 기준에 따라 현장에서 유지하며 임의로 동일 tray에 혼재시키지 않는다.
- `iiwic_bend_radius_tension` (`important`): Cable의 최소 bend radius와 허용 pulling tension은 cable 제작사와 프로젝트 기준을 따르며 과도한 굽힘·인장으로 conductor, insulation, shield 또는 optical element를 손상시키지 않는다.
- `iiwic_gland_entry_integrity` (`core`): Cable gland와 entry fitting은 cable 외경·armour/shield 구조·enclosure entry에 적합한 형식을 사용하고, 사용하지 않는 entry는 승인된 blanking/sealing 방식으로 닫아 enclosure integrity를 유지한다.
- `iiwic_terminal_quality` (`core`): Terminal 작업은 승인된 stripping 길이, ferrule/lug와 체결방법을 적용하여 conductor 손상, loose strand, 과도한 노출, 접촉불량과 단락 가능성을 방지한다.
- `iiwic_wire_identification` (`core`): Cable·core·terminal·junction box·instrument tag는 도면과 일치하도록 식별하고, 양단 식별과 변경 이력이 유지되어 loop tracing과 유지보수가 가능해야 한다.
- `iiwic_spare_core_treatment` (`important`): Spare core와 사용하지 않는 conductor는 프로젝트 wiring philosophy에 따라 식별·절연·정리하여 노출 도체가 다른 terminal이나 enclosure와 우발 접촉하지 않게 한다.
- `iiwic_shield_execution_boundary` (`core`): Shield의 one-end/both-end/360-degree termination 방식 자체는 전원·접지·EMC 설계 Topic의 결정사항이며, 설치 Topic은 승인된 shield termination drawing을 올바른 위치·방법으로 구현하고 continuity/분리 상태를 검사한다.
- `iiwic_intrinsic_safety_segregation_execution` (`core`): 본질안전 회로 등 특별 분리·식별이 요구되는 회로는 승인된 hazardous-area/IS 설계와 적용 규정에 따라 cable route, terminal, gland와 segregation을 구현하며 설치자가 회로 분류를 임의 변경하지 않는다.
- `iiwic_impulse_line_general` (`core`): Impulse tubing/line은 압력 전달 지연·오차·누설을 줄이도록 가능한 짧고 단순하게 배치하고 충분히 지지하며, pocket·고점/저점·열영향·진동·기계적 손상을 process service에 맞게 관리한다.
- `iiwic_impulse_slope_service_specific` (`core`): Impulse line의 slope와 transmitter elevation은 gas, liquid, steam 등 service와 condensate/gas pocket 거동에 따라 달라지므로 모든 service에 동일 방향의 slope를 적용해서는 안 된다.
- `iiwic_liquid_service_principle` (`important`): Liquid pressure/DP service에서는 impulse path가 액으로 유지되고 trapped gas가 측정오차를 만들지 않도록 routing·venting·transmitter 위치를 service 조건에 맞게 구성한다.
- `iiwic_gas_service_principle` (`important`): Gas service에서는 condensate가 impulse path에 고여 hydrostatic error를 만들지 않도록 condensate 배출 방향과 transmitter 위치를 process 조건에 맞게 구성한다.
- `iiwic_steam_service_principle` (`core`): Steam service에서는 transmitter를 고온 steam에 직접 노출하지 않고 condensate를 이용한 pressure transmission과 양측 hydrostatic head의 일관성을 확보하도록 설치 철학을 적용한다.
- `iiwic_dp_pair_symmetry` (`core`): DP measurement의 high/low impulse paths는 불필요한 길이·elevation·thermal 차이를 최소화하고 동일 service condition을 유지하여 두 경로의 hydrostatic/dynamic bias가 과도하게 달라지지 않게 한다.
- `iiwic_tubing_fittings_integrity` (`core`): Tubing과 fitting은 재질·size·pressure/temperature rating·process compatibility를 확인하고, 절단면 정리·청정도·올바른 fitting assembly로 leak와 particle ingress를 방지한다.
- `iiwic_root_manifold_drain_vent` (`core`): Root valve, manifold, drain/vent point는 P&ID·hook-up drawing과 service 요구에 맞게 접근 가능하도록 설치하고 flow direction·port 기능·tagging이 현장 상태와 일치하는지 검사한다.
- `iiwic_support_thermal_vibration` (`important`): Impulse tubing과 field cable support는 진동 피로, 처짐, thermal expansion과 nozzle/instrument에 전달되는 기계적 load를 줄이도록 배치하며 rigid over-constraint도 피한다.
- `iiwic_cleanliness_pressure_boundary` (`core`): 공정과 연결되는 impulse tubing은 service에 필요한 청정도와 내부 이물 관리가 필요하며, pressure boundary의 누설 확인은 승인된 시험·검사 절차와 안전조건에 따라 수행한다.
- `iiwic_installation_inspection_sequence` (`core`): 시공검사는 문서·자재 적합성→위치/방향/접근성→배선·termination→tubing·support→tagging→누설/continuity 등 설치검사→punch closure→as-built evidence의 순서로 추적 가능하게 수행한다.
- `iiwic_continuity_insulation_boundary` (`core`): Cable continuity와 필요한 insulation/loop-related checks는 회로 특성 및 연결기기 허용조건을 확인한 승인 절차로 수행하며, 민감한 전자기기에 부적절한 시험전압을 임의 인가하지 않는다.
- `iiwic_punch_classification` (`core`): Inspection punch는 안전·기능·품질 영향과 commissioning 가능 여부를 기준으로 분류하고 책임자·조치·재검사·closure evidence를 남겨 단순 서명으로 미완료 항목을 종료하지 않는다.
- `iiwic_fat_sat_boundary` (`core`): FAT 합격은 field cable routing, gland, impulse tubing, support와 현장 시공품질을 증명하지 않으며, 전체 SAT/commissioning acceptance 절차는 `control_software_project_engineering_documents_fat_sat_commissioning_acceptance` Topic이 소유한다.
- `iiwic_design_basis_boundary` (`core`): 어떤 법규·표준 edition과 프로젝트 specification을 채택하고 deviation을 승인하는 상위 governance는 `instrumentation_system_design_basis_codes_standards_specification_deviation_management` Topic이 소유하며, 본 Topic은 승인된 기준의 field implementation/inspection을 소유한다.
- `iiwic_pid_document_boundary` (`important`): P&ID 계기기호·tag·loop/control narrative의 설계 자체는 `pid_piping_instrumentation_diagram_symbols_tags_loops_control_narrative` Topic이 소유하고, 본 Topic은 해당 승인도서와 hook-up/termination document를 현장에 구현한다.
- `iiwic_hazardous_area_boundary` (`core`): 위험장소 분류와 방폭/본질안전 기기 선정 자체는 `hazardous_area_explosion_protection_intrinsic_safety_equipment_selection` Topic이 소유하고, 본 Topic은 승인된 Ex/IS installation condition, gland/seal/segregation을 현장에서 보존한다.
- `iiwic_topic1_boundary` (`core`): 전원계통, grounding topology, shield termination philosophy와 EMC mitigation 선정은 `instrumentation_power_grounding_shielding_ups_ground_loop_emc` Topic이 소유하며, 본 Topic은 승인된 wiring/grounding/shield drawing의 물리적 시공 적합성을 검사한다.
- `iiwic_asbuilt_final_acceptance` (`core`): 최종 설치 수락은 현장 상태와 tag/terminal/cable/tubing record, punch closure 및 as-built가 일치해야 하며, 변경사항이 문서에 반영되지 않은 상태를 정상 completion으로 보지 않는다.
<!-- END CANONICAL_FACT_ANCHORS_SYNC -->
