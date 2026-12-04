# 산업용 이더넷·OPC UA 및 상호운용성

## 0. Topic identity

- Topic ID: `industrial_ethernet_opcua_interoperability`
- Question Type: `PRINCIPLE_INTERPRETATION`
- Difficulty: `FIELD_APPLICATION`
- Selection importance: `HIGH`
- Reference: IEC 61158 / IEC 61784, IEC 62541 (OPC UA), Lessons In Industrial Instrumentation

## 1. 출제 의도

산업용 이더넷(PROFINET, EtherNet/IP, EtherCAT 등)의 실시간 전송 구조와 일반 사무용 이더넷의 차이를 설명하고,
OPC UA의 정보 모델·보안·역할 경계(상위 OT/IT 통합 vs 결정적 필드 I/O 제어)를 구분한다.
이기종 기기 통합 시 Device Profile, DD/GSDML/EDS/FDI 기반 상호운용성 계층과 적합성(Conformance) 시험의 차이를 실무 관점에서 제시할 수 있어야 한다.

## 2. 직접 포함 범위

1. 일반 사무용 이더넷 대비 산업용 이더넷 요구사항(결정성, 낮은 지터, 산업 환경 내성, 토폴로지)
2. PROFINET(RT/IRT) 구조와 특징
3. EtherNet/IP 및 CIP(Common Industrial Protocol) 객체 모델
4. EtherCAT의 On-the-fly 프레임 처리와 고속 동기 제어 특성
5. OPC UA 아키텍처(Client-Server, PubSub, 정보 모델, 주소 공간, 내장 보안)
6. OPC UA의 역할 경계(상위 SCADA/MES/클라우드 통합 vs 초고속 결정적 필드 I/O 제어)
7. 이기종 프로토콜 변환 및 게이트웨이 설계 시 데이터 매핑·지연·진단 손실 고려사항
8. Device Profile 및 장치 기술 파일(GSDML, EDS, DD/EDDL, FDT/DTM, FDI)의 역할
9. 상호운용성 수준(물리적 연결, 프로토콜 호환, 기능적·의미적 상호운용성)
10. 적합성(Conformance) 인증과 현장 상호운용성(Interoperability) 검증의 차이

## 3. Ownership 제외

- Fieldbus vs Industrial Ethernet vs 무선 3자 비교·선정, Brownfield 전환 총론: `industrial_wired_wireless_communication_fieldbus_ethernet_interoperability_selection`
- 직렬·필드버스(RS-485, CAN, Modbus RTU) 원리·시공·장애 진단: `fieldbus_serial_reliability_diagnostics`
- TSN·IEEE 1588 PTP 시간동기화·MRP/PRP/HSR 이중화 절체 상세: `industrial_network_realtime_determinism_time_synchronization_fault_recovery_resilience`
- OT 사이버보안 심층 방어·침해 대응 총론: `ot_cybersecurity_defense_in_depth_allowlisting_supply_chain_incident_response`

## 4. 핵심 Fact

- PROFINET(RT/IRT), EtherNet/IP(CIP), EtherCAT은 모두 이더넷 기반이지만 실시간 처리 방식(표준 TCP/UDP 우회, 하드웨어 시간 슬롯, On-the-fly 프레임 처리)과 적용 영역이 다르다.
- OPC UA(IEC 62541)는 플랫폼 독립적인 정보 모델과 내장 보안(인증·암호화·서명)을 제공하는 OT/IT 수직·수평 통합 표준이지만, 단독으로 모든 초고속 결정적 필드 I/O 버스를 대체하지는 않는다.
- Device Profile과 GSDML/EDS/DD/FDI는 엔지니어링 툴이 이기종 장치의 파라미터·진단·데이터 구조를 해석하도록 돕는 핵심 수단이다.
- 개별 기기가 표준 적합성(Conformance) 인증을 통과했더라도 펌웨어 버전, 프로파일 해석 차이, 옵션 기능 불일치로 인해 현장 상호운용성(Interoperability) 문제가 발생할 수 있으므로 통합 시험이 필요하다.

## 5. 대표 오답과 false-positive 경계

- 표준 이더넷 스위치와 TCP/IP만 사용하면 별도 메커니즘 없이 모든 모션 제어의 마이크로초급 결정성이 보장된다.
- OPC UA는 모든 필드버스와 실시간 I/O 프로토콜을 즉시 완전히 대체한다.
- 적합성(Conformance) 인증만 받으면 이기종 벤더 간 현장 상호운용성 시험은 불필요하다.
- OPC UA PubSub과 TSN을 결합해 실시간 제어 영역으로 확장하려는 최신 동향을 조건부로 언급하는 설명은 허용한다.

## 6. 답안 전개

1. 산업용 이더넷 도입 배경 및 주요 프로토콜(PROFINET, EtherNet/IP, EtherCAT) 비교
2. OPC UA 정보 모델·보안 구조 및 역할 경계
3. 이기종 통합을 위한 Device Profile·장치 기술 파일과 상호운용성 계층
4. 적합성 vs 상호운용성 검증 및 현장 적용 시 고려사항
