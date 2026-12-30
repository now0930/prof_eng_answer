# Topic Sheet — OT 사이버보안, 심층방어, Allowlisting, 공급망 보안 및 사고대응

## 1. Topic metadata

- `topic_id`: `ot_cybersecurity_defense_in_depth_allowlisting_supply_chain_incident_response`
- `SW_NUMBER`: `SW-09`
- `LANE`: `SOFTWARE_LLM_LANE_B`
- `question_type`: `PROBLEM_SOLVE`
- `difficulty`: `DESIGN_EVALUATION`
- `selection_importance`: `HIGH`

## 2. Scope와 Ownership

SW-09는 OT cyber threat, defense in depth, segmentation, identity·access, supply chain, monitoring, incident response와 trusted recovery를 담당한다.

SW-06은 일반 Configuration, MOC, Release, Backup, Rollback과 Migration 운영관리이다. SW-09는 malicious compromise에 대한 보안통제와 trusted recovery이다. SW-07은 Protocol 기능과 상호운용성이다. SW-08은 Latency, Jitter, Determinism, time synchronization 정확도와 fault recovery 성능이다.

## 3. 대표 문제

1. IT 보안과 OT 보안의 차이를 가용성, 안전 및 공정연속성 관점에서 설명하시오.
2. IEC 62443의 Zone and Conduit 개념을 활용한 OT 심층방어 구조를 설명하시오.
3. Industrial DMZ, Firewall 및 Unidirectional gateway의 역할과 적용조건을 비교하시오.
4. OT 환경의 Application Allowlisting, Least privilege, Authentication 및 Authorization을 설명하시오.
5. Vendor 원격 유지보수에 Jump server, MFA와 Session recording을 적용하는 방안을 제시하시오.
6. Legacy 제어시스템의 Patch 및 Vulnerability 관리와 Compensating control을 설명하시오.
7. OT 공급망 보안에서 Supplier assurance, SBOM과 Firmware integrity의 관계를 설명하시오.
8. 이동식매체, Logging, 시간동기화와 침해탐지 관리방안을 설명하시오.
9. OT Cyber incident의 Detection, Containment, Eradication 및 Recovery 절차를 설명하시오.
10. Ransomware에 대비한 Backup, Trusted recovery와 Business continuity 방안을 제시하시오.

## 4. 핵심 개념과 보안목표

OT 보안은 availability와 safety를 우선 고려하되 integrity, confidentiality와 recoverability를 함께 만족시켜야 한다. 제품 하나가 아니라 asset inventory, risk assessment, Zone and Conduit, identity, monitoring과 response를 여러 계층으로 결합한다.

## 5. Asset inventory와 위험평가

Asset inventory에는 PLC·DCS·SIS·HMI뿐 아니라 firmware, software, account, communication path, owner와 criticality가 포함된다. SUC와 data flow를 정의하고 threat, vulnerability, consequence와 residual risk를 공정 시나리오로 평가한다.

## 6. 심층방어와 접근통제

Zone and Conduit, segmentation, Industrial DMZ, Firewall와 필요한 경우 unidirectional gateway를 구성한다. Endpoint에는 Allowlisting과 secure baseline을 적용한다. 원격접속에는 고유 계정, 기본 자격증명 변경·비활성화, 불필요한 권한 제거, 원격활동 모니터링과 계획된 접속에 대한 운전원 인지를 포함한다. 로그의 상세수준은 OT 장치 기능과 관찰 대상 이벤트에 맞추며 화면녹화 또는 완전한 세션 재구성을 보편 의무로 단정하지 않는다.

## 7. Patch·Legacy와 공급망

Patch는 exploitability, exposure, 공정영향, 시험과 rollback을 기준으로 결정한다. Legacy에는 compensating control을 적용한다. Supplier assurance, SBOM, firmware provenance와 update channel integrity를 계약·검증·운영절차로 연결한다.

## 8. Monitoring과 Incident response

Logging, 공통 time source, network·endpoint·process anomaly correlation으로 detection과 triage를 수행한다. Incident response는 containment, eradication, trusted recovery를 구분하며 SIS와 interlock의 안전기능을 보호한다.

## 9. Backup·Recovery와 Business continuity

Online backup 하나로는 destructive attack에 충분하지 않다. Offline 또는 immutable copy, 분리 credential, restore test, clean baseline과 integrity verification을 적용한다. Incident 중에는 safe shutdown, local·manual operation, reduced production과 recovery priority를 사전 정의한다.

## 10. Fatal·Warn·False positive 기준

### Fatal 핵심

- **sw09_fatal_it_controls_direct**: IT 보안통제는 가용성·안전·운전영향 검토 없이 OT에 그대로 즉시 적용해야 한다.
  - 교정: OT는 공정안전과 가용성 제약을 포함해 위험기반으로 통제를 적용해야 한다.
- **sw09_fatal_inventory_optional**: 자산목록이 없어도 방화벽과 백신만 있으면 OT 보안관리가 가능하다.
  - 교정: 자산·버전·연결·owner를 알아야 위험과 통제를 관리할 수 있다.
- **sw09_fatal_flat_network_safe**: Flat network는 통신이 단순하므로 segmentation보다 보안성이 높다.
  - 교정: Segmentation과 zone-conduit로 lateral movement와 blast radius를 줄여야 한다.
- **sw09_fatal_dmz_any_any**: Industrial DMZ가 있으면 IT와 OT 사이 any-any 양방향 연결도 안전하다.
  - 교정: DMZ는 직접세션을 줄이고 중계서비스와 최소허용 정책을 적용해야 한다.
- **sw09_fatal_firewall_perimeter_only**: 경계 Firewall 한 대가 있으면 내부 access control과 monitoring은 불필요하다.
  - 교정: 심층방어는 경계·내부구간·endpoint·identity·monitoring 통제를 결합한다.
- **sw09_fatal_ids_prevents_all**: IDS 또는 IPS를 설치하면 모든 침해가 자동 예방되고 tuning도 필요 없다.
  - 교정: 탐지·차단 한계와 false positive, 공정영향을 검증해야 한다.
- **sw09_fatal_allowlisting_solves_all**: Allowlisting을 적용하면 malware, insider와 공급망 위험이 모두 제거된다.
  - 교정: Allowlisting은 미승인 실행을 줄이는 한 계층이며 유지관리와 다른 통제가 필요하다.
- **sw09_fatal_shared_admin**: 운영편의를 위해 모든 엔지니어가 공용 administrator 계정을 사용하는 것이 적절하다.
  - 교정: 개인 식별계정, least privilege, 역할분리와 privileged activity monitoring이 필요하다.
- **sw09_fatal_auth_equals_authz**: Authentication에 성공하면 Authorization 검토 없이 모든 제어명령을 허용해도 된다.
  - 교정: 신원검증과 권한결정을 분리하고 최소권한을 적용해야 한다.
- **sw09_fatal_direct_vendor_access**: Vendor가 인터넷에서 PLC로 상시 직접 접속하게 하면 신속한 유지보수와 보안을 동시에 달성한다.
  - 교정: 승인된 시간제 remote access, jump server, MFA, 기록과 target 제한이 필요하다.
- **sw09_fatal_mfa_only**: MFA만 적용하면 endpoint 상태와 session 통제 없이도 remote access가 완전히 안전하다.
  - 교정: MFA는 endpoint trust, authorization, session monitoring과 결합해야 한다.
- **sw09_fatal_patch_immediate_universal**: 최신 patch는 시험과 rollback 준비 없이 모든 OT 자산에 즉시 적용해야 한다.
  - 교정: Exploitability와 운전영향, vendor support, test와 rollback을 평가해야 한다.
- **sw09_fatal_legacy_no_control**: Legacy system은 기능제약 때문에 보안통제를 전혀 적용할 수 없다.
  - 교정: Segmentation, allowlisting, broker, monitoring과 physical control 같은 보완통제를 적용한다.
- **sw09_fatal_compensating_zero_risk**: Compensating control을 하나 적용하면 원래 취약점의 residual risk는 0이 된다.
  - 교정: 보완통제의 coverage와 residual risk를 평가하고 정기 검증해야 한다.
- **sw09_fatal_sbom_proves_secure**: SBOM이 제공되면 제품의 모든 component가 신뢰되고 취약점이 없다는 뜻이다.
  - 교정: SBOM은 구성요소 가시성을 제공할 뿐 위험·진위·노출은 별도 검증한다.
- **sw09_fatal_signed_is_safe**: Digital signature가 유효한 firmware는 취약점과 악성기능이 절대 없다.
  - 교정: 서명은 출처와 무결성의 한 증거이며 보안성과 호환성은 별도 검토한다.
- **sw09_fatal_usb_scan_complete**: 이동식매체를 백신으로 한 번 검사하면 이후 사용과 이동경로는 통제할 필요가 없다.
  - 교정: 승인·격리·hash·transfer log·재검사와 폐기까지 관리해야 한다.
- **sw09_fatal_logs_without_time**: 장치별 시간이 달라도 로그파일만 모으면 사건순서와 원인을 정확히 재구성할 수 있다.
  - 교정: 공통 time source와 clock health가 포렌식 timeline에 필요하다.
- **sw09_fatal_online_backup_ransomware**: 운영망에 항상 연결된 writable backup만 있으면 ransomware와 destructive attack 복구가 보장된다.
  - 교정: Offline·immutable copy, 분리 credential과 restore test가 필요하다.
- **sw09_fatal_restore_equals_eradication**: Backup restore가 성공하면 persistence, stolen credential과 altered logic도 자동 제거되어 incident가 종결된다.
  - 교정: Containment·eradication·credential reset·integrity verification 후 trusted recovery를 수행해야 한다.

### Warn/Major 핵심

- **sw09_major_asset_scope_missing**: 자산목록을 언급하지만 firmware, account, data flow, owner와 criticality가 빠진다.
  - 보완: 물리·논리 자산, 책임자와 공정중요도를 함께 관리한다.
- **sw09_major_zone_conduit_missing**: 방화벽 제품만 나열하고 Zone, Conduit, trust boundary와 허용 data flow가 없다.
  - 보완: SUC와 data flow를 기준으로 구역·경계를 설계한다.
- **sw09_major_remote_session_missing**: MFA만 제시하고 jump server, 승인시간, target 제한 또는 사용자·시간·대상·결과를 재구성할 수 있는 활동기록·audit trail이 없다.
  - 보완: NIST가 권고하는 원격활동 모니터링 및 계획된 접속에 대한 운전원 인지를 설명한다. 로그 방식은 OT 장치 기능과 관찰 대상 이벤트에 맞추며, 보편적인 화면녹화·완전 재구성 요건으로 확대하지 않는다.
- **sw09_major_patch_exception_missing**: Patch 적용만 설명하고 시험, outage, rollback, exception과 보완통제가 없다.
  - 보완: 위험기반 patch decision과 미적용 보완책을 제시한다.
- **sw09_major_legacy_control_missing**: Legacy 문제를 언급하지만 compensating control과 residual risk 관리가 없다.
  - 보완: 기술제약에 맞는 다층 보완통제를 설계한다.
- **sw09_major_supply_contract_missing**: 공급망 위험을 언급하지만 계약요건, provenance, support와 breach notification이 없다.
  - 보완: Supplier assurance evidence와 책임을 계약화한다.
- **sw09_major_sbom_use_missing**: SBOM을 요구하지만 vulnerability correlation, exposure와 update action으로 연결하지 않는다.
  - 보완: SBOM을 위험판정과 response workflow에 연결한다.
- **sw09_major_media_workflow_missing**: USB 금지만 제시하고 승인, scanning station, transfer log와 exception이 없다.
  - 보완: 사용 가능한 통제 workflow를 설계한다.
- **sw09_major_logging_usecase_missing**: 로그 수집만 제시하고 time sync, retention, correlation, alert와 response owner가 없다.
  - 보완: 탐지 use case와 forensic evidence 요구를 정의한다.
- **sw09_major_incident_role_missing**: Incident 단계는 나열하지만 운전·안전·보안·vendor 역할과 decision authority가 없다.
  - 보완: 역할·연락·승인·evidence handling을 사전 정의한다.
- **sw09_major_trusted_restore_missing**: Backup은 언급하지만 offline/immutable copy, credential 분리, restore test와 clean recovery가 없다.
  - 보완: 공격에 견디는 backup과 trusted recovery를 검증한다.
- **sw09_major_exercise_metric_missing**: 정책과 절차만 있고 시나리오 기반 훈련·복구 연습 및 사후 개선조치가 없거나, 선택한 시간지표의 측정 경계가 없다.
  - 보완: 훈련·복구 연습 결과를 개선조치에 연결한다. MTTD·containment time·복구성공률 등 지표는 조직의 목적에 맞게 선택하고, 시간지표에는 시작·종료 기준과 기록 출처·모집단을 정의한다.

### False positive

- Availability와 safety를 우선한다고 해서 confidentiality를 무시한 것으로 단정하지 말고 위험균형을 설명했는지 확인한다.
- Zone이 반드시 물리적으로 분리되어야 하는 것은 아니며 논리통제와 독립성이 요구를 충족하면 인정한다.
- 모든 OT 경계에 DMZ가 필요한 것은 아니므로 data flow와 trust boundary에 따른 대안을 인정한다.
- Firewall에서 일부 양방향 세션을 허용해도 업무목적·최소범위·상태추적이 명확하면 무조건 오류로 보지 않는다.
- Unidirectional gateway가 적합하지 않은 양방향 제어·유지보수 요구에서는 다른 통제를 선택한 답안을 인정한다.
- IPS를 inline으로 쓰지 않아도 공정위험 때문에 passive IDS를 선택하고 대응절차를 갖추면 인정한다.
- Allowlisting이 모든 장치에 적용되지 않아도 지원대상·예외·보완통제가 명확하면 인정한다.
- MFA를 적용하지 못하는 legacy target은 jump server에서 강제하고 내부권한을 제한하는 설계를 인정한다.
- 화면 녹화 방식 하나를 모든 장치에 요구하지 않는다. 반대로 MFA만으로 NIST가 권고하는 원격활동 모니터링을 대체한다고 보지 않는다.
- GUI가 없는 장치에서 Command Log와 Session Metadata로 동일 수준의 추적성과 재구성 가능한 Audit Trail을 확보한 경우를 인정한다.
- MTTC 대신 Mean Time to Contain, Time to Containment, Containment Completion Time 또는 확산 억제 완료시간을 사용해도 측정 시작·종료 경계를 명확히 제시하면 동등 표현으로 인정한다.
- Patch를 즉시 적용하지 않아도 exploitability, exposure, 시험과 compensating control 근거가 있으면 인정한다.
- SBOM 형식이나 표준명이 달라도 component·version·dependency와 vulnerability response에 활용하면 인정한다.
- Removable media를 완전 금지하지 않아도 승인된 operational workflow와 evidence가 있으면 인정한다.
- Backup이 online copy를 포함해도 별도 offline 또는 immutable recovery tier와 분리 credential이 있으면 인정한다.
- Containment를 위해 network isolation을 사용해도 safety·availability 평가와 eradication 후속절차가 있으면 인정한다.
- Business continuity에서 hold-last 또는 manual mode를 제시해도 hazard analysis와 시간제한이 있으면 인정한다.
- SW-06 변경·Backup, SW-07 통신, SW-08 복원력을 언급해도 cyber threat와 control 관점의 근거로 제한되면 범위이탈로 보지 않는다.

## 11. Routing·Focused regression

### Routing alias

- OT 사이버보안 심층방어 공급망 사고대응
- operational technology defense in depth incident response
- OT asset inventory zone conduit security architecture
- industrial DMZ firewall unidirectional gateway design
- OT application allowlisting least privilege access control
- industrial remote access jump server MFA session recording
- OT patch vulnerability legacy compensating control
- industrial control system supply chain risk management
- SBOM firmware integrity vendor assurance for control systems
- removable media logging monitoring incident triage OT
- OT cyber incident containment eradication trusted recovery
- offline immutable backup business continuity industrial control
- IEC 62443 zone conduit security level architecture
- NIST SP 800-82 OT security controls
- PLC DCS SIS cybersecurity segmentation
- vendor remote maintenance security control
- OT privileged access management engineering workstation
- industrial cybersecurity tabletop recovery exercise
- legacy PLC security compensating safeguards
- cyber safety coordination SIS interlock protection
- OT security monitoring forensic timeline time synchronization
- supply chain SBOM vulnerability disclosure support lifecycle
- industrial control ransomware recovery clean baseline
- OT defense architecture risk assessment data flow
- ot_cybersecurity_defense_in_depth_allowlisting_supply_chain_incident_response

### Focused regression

- 40 anchors, 20 fatal, 12 major, 10 question pattern 검증
- Zone and Conduit, DMZ, Allowlisting, Jump server, MFA, SBOM와 trusted recovery marker 검증
- Deterministic rule 비활성화, semantic verification과 C single-owner 검증
- SW-06·SW-07·SW-08 boundary 검증
- Topic Pack quality, JSON, whitespace, EOF와 7개 ownership 검증

## 12. 모범답안

### 1. 보안목표와 자산경계

OT는 생산과 안전을 직접 제어하므로 기밀성만이 아니라 가용성, 무결성, 안전과 복구가능성을 함께 보호해야 한다. 먼저 PLC, DCS, SIS, HMI, historian, engineering workstation, network device, firmware, account와 data flow를 inventory화한다. 공정영향과 복구우선순위로 criticality를 정하고 SUC와 trust boundary를 확정한다.

### 2. 위험평가와 심층방어

Threat, vulnerability, consequence와 existing safeguard를 공정 시나리오에 연결한다. 유사한 보안요구의 자산을 Zone으로 구성하고 Zone 간 허용 통신만 Conduit로 통제한다. Segmentation은 lateral movement와 blast radius를 줄이며 물리·논리 우회경로와 common access path까지 확인해야 한다.

### 3. 경계통제와 감시

IT와 OT 사이 직접세션을 줄이기 위해 Industrial DMZ에 historian relay, patch staging, remote access broker와 file transfer 기능을 분리한다. Firewall은 default deny와 업무목적·owner·expiry를 가진 최소허용 rule로 운영한다. 필요한 경우 unidirectional gateway를 적용하고 IDS·IPS는 false positive와 공정영향을 검증한다.

### 4. Endpoint·Identity·Remote access

Engineering workstation과 server에는 Application Allowlisting과 secure baseline을 적용한다. 사용자·service·application에는 least privilege를 적용하고 Authentication과 Authorization을 구분한다. Vendor 원격접속은 승인된 time window에 Jump server와 MFA를 거쳐 수행하며, 위험도와 접속방식에 적합한 화면·명령·transaction·engineering change·jump server 기록 중 적절한 수단 또는 조합으로 활동을 추적하고 file transfer 통제와 emergency termination을 적용한다.

### 5. Patch·Legacy·공급망

Patch와 vulnerability는 CVSS만이 아니라 exploitability, exposure, safety·availability 영향, vendor support, 시험과 rollback을 종합해 처리한다. Patch가 불가능한 legacy system은 segmentation, allowlisting, access broker, monitoring과 physical control로 보완한다. Supplier에는 secure development, vulnerability disclosure, update support와 breach notification을 계약하고 SBOM과 firmware provenance를 검증한다.

### 6. 이동식매체와 탐지

Removable media는 승인매체, scanning station, write protection, content hash, transfer log와 quarantine으로 통제한다. Authentication, privileged action, configuration change, remote session, network alert와 process anomaly를 기록한다. 모든 event는 공통 time source와 clock health를 이용해 correlation하고 triage에서 scope, severity와 safety impact를 판단한다.

### 7. 사고대응과 안전조정

Incident response plan에는 운전·안전·보안·vendor의 역할과 decision authority를 정의한다. Detection 후 containment로 확산과 공정영향을 제한하고 eradication으로 persistence, malicious account와 altered logic을 제거한다. 대응 중 SIS, interlock과 emergency shutdown의 독립성을 유지하고 evidence를 보존한다.

### 8. Trusted recovery와 지속성

Restore는 incident 종결과 같지 않다. Offline 또는 immutable backup, 분리 credential, clean baseline, integrity check, credential reset과 staged restore를 통해 trusted recovery를 수행한다. Business continuity에는 안전정지, local·manual operation, reduced production과 recovery priority를 포함한다. Tabletop·technical drill·recovery exercise로 대응과 복구를 점검하고 사후 개선조치를 관리한다. MTTD·containment time·restore success 등 지표는 필요에 따라 선택하며, 시간지표에는 조직별 시작·종료 기준과 기록 출처·모집단을 명시한다.

<!-- BEGIN CANONICAL_FACT_ANCHORS_SYNC (auto-generated by scripts/sync_topic_sheets.py; do not edit manually) -->
## Canonical Fact Anchors Snapshot (`rubrics/topic_packs/ot_cybersecurity_defense_in_depth_allowlisting_supply_chain_incident_response/fact_anchor.json`)

- **topic_id**: `ot_cybersecurity_defense_in_depth_allowlisting_supply_chain_incident_response`
- **title_ko**: OT 사이버보안, 심층방어, Allowlisting, 공급망 보안 및 사고대응
- **question_type**: `PROBLEM_SOLVE` | **difficulty**: `DESIGN_EVALUATION` | **anchors**: `40`

- `sw09_security_objectives` (`core`): NIST SP 800-82 Rev. 3은 OT 보안이 성능·신뢰성·안전 요구를 고려해야 하며, 보안위험 분류에서 기밀성·무결성·가용성의 영향을 평가하고 OT에서는 가용성이 일반적으로 가장 큰 우려라고 설명한다. 보안 요구를 배정할 때 성능과 안전 영향도 고려한다.
- `sw09_asset_inventory` (`core`): NIST SP 800-82 Rev. 3은 OT 자산관리에서 장치·시스템·시설과 그 상대적 중요도를 식별·관리하고, 하드웨어 세부정보, 설치된 software·firmware와 version, vendor 정보, asset owner 및 운영·정비·보안 책임을 기록하며 구성 변경에 따라 inventory를 갱신하도록 권고한다.
- `sw09_criticality_classification` (`core`): NISTIR 8179의 criticality analysis는 조직 목표에 대한 중요도와 시스템·구성요소의 부적절한 운영 또는 손실이 목표에 미칠 영향을 기준으로 프로그램·시스템·구성요소의 우선순위를 정한다. NIST SP 800-82 Rev. 3은 OT 위험관리 전략의 참고자료로 이 모델을 인용한다.
- `sw09_risk_assessment` (`core`): NIST SP 800-82 Rev. 3은 OT 위험평가에서 위협과 취약성, 그로 인한 피해 및 불리한 사건의 발생가능성을 식별·평가하고, 물리적·디지털 영향과 공정·안전 영향을 함께 고려하도록 안내한다.
- `sw09_system_under_consideration` (`core`): NIST SP 800-82 Rev. 3의 OT risk management tasks는 stakeholder asset 식별·우선화, authorization boundary 결정, 처리·저장·전송 정보유형 파악과 시스템·네트워크 data flow 및 interconnection 문서화를 포함한다.
- `sw09_zone_conduit` (`core`): IEC 62443-3-2:2020은 IACS의 System under Consideration(SUC)을 정의하고 이를 zones와 conduits로 분할한 뒤 각 zone·conduit의 risk를 평가하고 target security level과 보안요구를 문서화하도록 요구한다.
- `sw09_segmentation` (`core`): NIST SP 800-82 Rev. 3은 IT·OT 장치를 관리권한, trust level, 기능 중요도, data flow, 위치 등의 기준으로 구분·분리하도록 권고하며, levels·tiers·zones를 이용한 segmentation으로 접근을 제어하면서 운전성능과 안전을 고려한다. Firewall 규칙은 인접 segment 사이의 허용 연결로 제한한다.
- `sw09_industrial_dmz` (`core`): NIST SP 800-82 Rev. 3은 DMZ 네트워크 구조로 corporate/enterprise와 OT 사이의 direct traffic을 방지하고, enterprise와 operations-management level 간 통신은 DMZ 내 서비스를 통과하도록 구성하며 해당 서비스를 monitoring·protection 하여 OT로의 pivot을 방지하도록 안내한다.
- `sw09_firewall_policy` (`core`): NIST SP 800-82 Rev. 3은 firewall rules가 인접 level·tier·zone 사이의 연결만 허용하도록 구성하고, inbound·outbound 통신 모두 authorized communication만 통과하도록 정의할 것을 권고한다. 관리되지 않은 lower-level outbound 연결은 위험이 될 수 있다.
- `sw09_unidirectional_gateway` (`core`): NIST SP 800-82 Rev. 3은 unidirectional gateway/data diode를 하드웨어상 단일방향 전송만 허용해 반대 방향 통신을 지원하지 않는 장치로 설명하며, OT에서 enterprise 방향의 데이터 송신은 허용하고 enterprise에서 OT로의 유입 경로를 차단하는 예를 제시한다.
- `sw09_ids_ips_monitoring` (`core`): NIST SP 800-82 Rev. 3은 네트워크 모니터링에서 IDS·IPS와 행동 이상탐지 도구가 비정상·의심 트래픽 경보를 지원하고, OT의 정상 통신 기준선과 센서 시험·튜닝이 중요하다고 설명한다. 센서의 장애 동작(fail-safe/fail-open)과 OT 성능영향도 배치 전에 고려한다.
- `sw09_allowlisting` (`core`): NIST SP 800-82 Rev. 3은 application allowlisting을 host에서 실행이 허용된 application을 제한하는 추가 보호수단으로 설명하며, 올바르게 구성하면 비인가 application이 host에서 실행되지 않는다고 명시한다.
- `sw09_least_privilege` (`core`): NIST SP 800-82 Rev. 3은 RBAC 같은 논리적 접근통제가 separation of duties와 least privilege를 지원하며 OT 사용자 권한을 각자의 업무에 필요한 범위로 제한할 수 있다고 설명한다.
- `sw09_authentication` (`core`): NIST SP 800-82 Rev. 3은 identity management가 user·device·service용 식별수단과 credential을 관리하고, OT credential lifecycle의 issuance·revocation·update를 고려하며, 접근 전 person·process·device를 식별·인가하도록 설명한다.
- `sw09_authorization` (`core`): NIST SP 800-82 Rev. 3은 논리적 접근통제가 시스템·데이터·네트워크 접근을 제한하며 ACL은 허용·거부 규칙, RBAC는 role·hierarchy·constraint, ABAC는 subject·object attribute에 따른 접근결정을 지원한다고 설명한다.
- `sw09_remote_access` (`core`): NIST SP 800-82 Rev. 3은 원격접속 요청·활성화 절차를 문서화·공유하고, 정당한 business need가 있는 경우에만 필요한 범위로 제공하며 안전·보안통제를 우회하지 않도록 한다. 필요 종료 후 권한을 제거하고 원격활동을 모니터링하도록 권고한다.
- `sw09_jump_server` (`core`): NISTIR 7966은 승인된 jump server를 SSH trust relationship을 통해 다른 시스템으로 제한적으로 이동해야 하는 경우의 예로 든다. 이를 사용할 때는 접근을 정당화·승인하고 trust relationship을 문서화하며, SSH key 사용을 기록하고 공유 jump-server 계정 사용자의 권한이 종료되면 그 계정에 저장된 private key를 교체하도록 설명한다. 이는 SSH 접근관리 지침이며 모든 OT jump server의 보편 설계요건 목록은 아니다.
- `sw09_mfa` (`core`): NIST SP 800-82 Rev. 3은 두 개 이상의 authentication factor를 MFA로 정의하고 OT 원격접속의 accepted best practice로 제시한다. 다만 OT component의 factor 지원 여부, 접속 유형과 보완통제를 고려해 적용 위치·요건을 정하도록 한다.
- `sw09_secure_remote_session` (`core`): NIST SP 800-82 Rev. 3은 원격접속에서 고유 사용자명과 복잡한 암호 사용, 기본 자격증명 변경·비활성화, 불필요해진 접근권한 제거, 원격활동 모니터링, 계획된 접속에 대한 운전원 인지 등을 고려하도록 한다. OT 환경에서 연결을 시작하거나 원격접속 장치를 식별해 비인가 사용 시 신속히 끊을 수 있는 방안도 제시하며, 원격접속 해제 기능은 OT 운전에 영향을 주지 않아야 한다.
- `sw09_patch_management` (`core`): NIST SP 800-82 Rev. 3은 가능한 경우 OT patch를 sandbox/test 환경에서 production 전에 시험하고, 환경의 scheduled maintenance window에 적용을 계획하며 대상 OT component/system의 recovery plan을 마련하도록 권고한다. OT zone·tier별 availability 차이는 patch 적용 가능성에도 영향을 준다.
- `sw09_vulnerability_management` (`core`): NIST SP 800-82 Rev. 3은 취약점 식별에 자동·수동 기법과 수동·능동 스캔을 사용할 수 있다고 설명한다. 스캔은 새 취약점 포착을 위해 지속 수행할 수 있으나, OT 구성요소·통신에 미칠 영향을 오프라인 사전시험 등으로 평가한 뒤 운영환경 적용 여부를 결정한다.
- `sw09_legacy_compensating_control` (`core`): NIST SP 800-82 Rev. 3은 OT에서 기준 통제를 성능·안전·신뢰성 문제로 구현할 수 없거나 기술적으로 적합하지 않을 때 동등하거나 비교 가능한 보호를 제공하는 보완통제를 고려하도록 한다. 보완통제는 잔여위험 수용과 기능 저하 간 위험기반 절충으로 선정하고, 원 통제의 구현 불가 사유, 대체통제의 보호효과 및 잔여위험 수용을 OT 보안계획에 문서화한다.
- `sw09_secure_configuration_baseline` (`core`): NIST SP 800-82 Rev. 3은 OT 장치의 승인된 기준 구성(baseline configuration)을 문서화하고, OT에 변경을 배포하기 전에 변경을 문서화·시험·승인하도록 권고한다. 불필요한 기능·서비스·port·protocol은 노출 저감을 위해 비활성화할 수 있지만, 필수 운전기능에 미치는 영향을 먼저 시험해야 한다.
- `sw09_security_change_control` (`core`): NIST SP 800-82 Rev. 3은 OT 구성관리 절차가 조직의 MOC(Management of Change) 관행과 정렬되어야 한다고 설명한다. 시스템 수명주기 동안 구성을 초기화·변경·모니터링·감사하고, OT에 변경을 배포하기 전 문서화·시험·승인하는 절차를 적용한다.
- `sw09_supply_chain_risk` (`important`): NIST SP 800-82 Rev. 3은 OT 공급망 위험의 예로 counterfeit, 무단 생산, 악의적 내부자, tampering, theft, 악성 software·hardware 삽입과 부실한 제조·개발 관행을 들며, 이를 식별·평가·관리하고 공급자·제3자 계약, 평가, response·recovery planning도 다루도록 한다.
- `sw09_supplier_assurance` (`important`): NIST SP 800-82 Rev. 3은 vendor OT hardware·software·firmware의 authenticity를 확인할 serial number, checksum, digital certificate·signature 등 식별정보를 기록·추적하고, OEM 또는 authorized reseller 경로를 고려하며 공급자를 지속적으로 평가·검토하도록 권고한다.
- `sw09_sbom` (`important`): NIST SP 800-82 Rev. 3은 SBOM이 software component와 상호 dependency를 식별해 보고된 software vulnerability가 특정 device에 영향을 주는지 판단하는 데 도움을 줄 수 있다고 설명한다.
- `sw09_software_firmware_integrity` (`important`): OT 소프트웨어·펌웨어는 신뢰할 수 있는 배포 경로와 버전을 확인하고, 신뢰된 공급자가 제공한 서명·인증서 또는 검증 기준 해시를 적용 가능한 방식으로 대조한다. 격리 시험은 호환성과 기능을 확인하는 데 사용할 수 있다. 진위와 무결성은 배포 출처 및 검증값의 신뢰성으로 별도 확인한다.
- `sw09_removable_media` (`important`): NIST SP 800-82 Rev. 3은 OT 이동식 매체 사용을 정책에 따라 제한하고, 배포·취급 표시, 안전한 보관·운송, sanitization·파기·폐기를 포함한 취급 절차를 마련하도록 한다. OT에 연결된 노드에서는 비인가 이동식 매체 사용을 허용하지 않으며, 악성코드 유입이나 정보 손실 방지를 위해 절차적 또는 기술적 통제를 사용할 수 있다.
- `sw09_logging` (`important`): NIST SP 800-82 Rev. 3은 OT log entry에 장치 식별자와 timestamp, 발생 위치·event type·source, 관련 user/system account와 event outcome 등을 포함하도록 설명하며, 기록 항목은 장치 capability와 필요한 event에 맞게 선택한다.
- `sw09_time_synchronization_forensics` (`important`): NIST SP 800-82 Rev. 3은 OT 장치 간 event correlation을 위해 공통 primary time source로 내부 clock을 동기화하고 log의 timestamp 형식을 일관되게 유지하도록 권고하며, 예시 형식 요소로 timezone과 daylight-saving 표기를 든다.
- `sw09_detection_triage` (`important`): NIST SP 800-82 Rev. 3은 탐지 프로세스가 이상 이벤트를 적시에 식별하고 담당자에게 알리도록 역할·절차·도구를 유지·시험하며 지속 개선하도록 설명한다. OT 네트워크의 정상 상태를 이해하고 보안 담당자가 경보를 해석해 일시적 조건과 공격을 구분한다.
- `sw09_incident_response_plan` (`important`): NIST SP 800-82 Rev. 3은 OT incident response plan에 역할과 책임, 대응 workflow, incident type·severity 분류, 핵심 내부·외부 연락처, 정보공유 정책, 내부·외부 communication을 포함하도록 설명한다.
- `sw09_containment_eradication` (`important`): NIST SP 800-82 Rev. 3은 OT 사고 대응에 탐지·분석·격리(containment)·제거(eradication)·복구·사후활동을 포함하고, 감염 시스템 격리나 네트워크 분리 같은 조치 전에 공정 성능·안전 영향과 대응 대안을 위험평가하도록 설명한다.
- `sw09_trusted_recovery` (`important`): Trusted recovery를 위한 NIST SP 800-82 Rev. 3의 OT 복구 권고는 사이버 사고에 손상된 자산·서비스를 사고 전 상태로 되돌리고, 관련 system state·data·configuration·program을 정기 백업하며 복구계획을 조직에 적절한 주기로 시험하도록 한다.
- `sw09_backup_recovery_security` (`important`): NIST SP 800-82 Rev. 3은 위험기반 OT backup plan에 백업 대상 파일, 주기, 복제본 수, 위치(예: offline 또는 off-site)와 보존기간을 정하도록 설명하며, immutable storage는 read-only 방식의 데이터 무결성 보강 선택지로 제시한다.
- `sw09_business_continuity` (`important`): NIST SP 800-82 Rev. 3은 사이버 사고로 인한 중대한 운영중단에 대비해 OT 조직이 Business continuity(BCP)와 재해복구계획(DRP)을 마련하고, 복구목표에서 재가동 전 인명·환경 안전을 우선하도록 설명한다.
- `sw09_safety_coordination` (`important`): NIST SP 800-82 Rev. 3은 OT 안전시스템이 주 OT와 독립적으로 구현되기도 하지만 제어·안전 기능이나 네트워크를 결합하는 구성도 있다고 설명한다. 조직은 침해위험에 맞는 충분한 분리를 확보하고, 적용하는 보안통제가 안전시스템에 부정적 영향을 주는지 평가해야 한다.
- `sw09_exercise_metrics` (`important`): NIST SP 800-82 Rev. 3은 재해복구계획 시험을 위해 tabletop exercise로 재해 시나리오를 모의할 수 있다고 설명하며, 사고대응 개선에는 현재·과거 탐지 및 대응 활동에서 얻은 교훈을 반영하도록 한다. 해당 절은 MTTD나 containment time의 보편적 산식 또는 모든 훈련에 필수인 지표를 규정하지 않는다.
- `sw09_lifecycle_decommissioning` (`important`): NIST SP 800-82 Rev. 3은 OT 구성요소의 수명 종료 시 자산 폐기 프로그램을 두고, 폐기 전에 중요 데이터·매체를 wiping, sanitizing 또는 파기하는 방안을 포함하도록 한다. 이 프로그램의 대상에는 이동식 매체, 모바일 장치와 일반 OT 하드웨어가 포함된다.
<!-- END CANONICAL_FACT_ANCHORS_SYNC -->
