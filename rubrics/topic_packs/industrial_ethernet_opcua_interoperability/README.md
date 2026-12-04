# industrial_ethernet_opcua_interoperability

- **제목**: 산업용 이더넷·OPC UA 및 상호운용성
- **문제 유형**: `PRINCIPLE_INTERPRETATION`
- **난이도 / 중요도**: `FIELD_APPLICATION` / `HIGH`
- **Topic Sheet**: `docs/topic_sheets/industrial_ethernet_opcua_interoperability.md`

## 포함 범위

- 사무용 이더넷 대비 산업용 이더넷 요구사항 및 주요 프로토콜(PROFINET, EtherNet/IP, EtherCAT) 구조 비교
- OPC UA 정보 모델, 주소 공간, 내장 보안, Client-Server/PubSub 및 역할 경계
- 게이트웨이·프로토콜 변환 시 매핑·지연·진단 손실 고려사항
- Device Profile, GSDML/EDS/DD/FDI 기반 상호운용성 계층 및 Conformance vs Interoperability 구분

## Ownership 경계

- Fieldbus vs Industrial Ethernet vs 무선 3자 비교·선정 및 Brownfield 전환 총론은 `industrial_wired_wireless_communication_fieldbus_ethernet_interoperability_selection`이 소유한다.
- 직렬·필드버스 원리·시공·장애 진단은 `fieldbus_serial_reliability_diagnostics`가 소유한다.
