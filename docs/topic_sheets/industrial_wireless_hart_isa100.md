# 산업용 무선 통신(WirelessHART·ISA100.11a) 원리, 사이트 서베이 및 수명주기 관리

## 0. Topic identity

- Topic ID: `industrial_wireless_hart_isa100`
- Question Type: `PRINCIPLE_INTERPRETATION`
- Difficulty: `FIELD_APPLICATION`
- Selection importance: `HIGH`
- Reference: IEC 62591 (WirelessHART), IEC 62734 (ISA100.11a), IEEE 802.15.4

## 1. 출제 의도

산업용 무선 계측 통신 표준인 WirelessHART(IEC 62591)와 ISA100.11a(IEC 62734)의 메쉬(Mesh) 네트워크,
TDMA, 채널 호핑(Channel Hopping) 원리와 보안 구조를 설명한다.
현장 도입 시 RF 사이트 서베이(Site Survey), 다중경로 페이딩·간섭 대책, 배터리 수명주기 및 갱신 주기 설계,
그리고 안전계장(SIS)·고속 폐루프 제어 적용 한계를 기술사 관점에서 판단할 수 있어야 한다.

## 2. 직접 포함 범위

1. 산업용 무선 계측 도입 배경(배선 곤란 구역, 회전/이동 설비, 임시 모니터링, 배선 비용 절감)
2. IEEE 802.15.4 (2.4 GHz ISM) 기반 물리계층과 산업용 무선 요구사항
3. TDMA(시분할 다중 접속) 및 시간 동기화 기반 충돌 방지
4. 채널 호핑(Channel Hopping)과 블랙리스팅(Blacklisting)을 통한 Wi-Fi 등 2.4 GHz 간섭 회피
5. 자가 구성·자가 치유 메쉬(Self-organizing / Self-healing Mesh) 토폴로지와 다중 경로 이중화
6. WirelessHART(IEC 62591)와 ISA100.11a(IEC 62734)의 아키텍처·상호운용성 차이
7. RF 사이트 서베이(Site Survey): 금속 구조물 차폐, 다중경로 페이딩, 안테나 배치, 게이트웨이 커버리지
8. 배터리 전력 예산 및 수명주기 관리(갱신 주기, 라우팅 홉 부하, 온도 영향, 방폭/본질안전 교체 절차)
9. 산업용 무선 보안(AES-128 암호화, Join/Network/Session Key 관리, 게이트웨이 경계 보호)
10. 적용 한계: 안전계장(SIS/ESD) 및 고속 폐루프 제어 부적합, 모니터링·저속 보조 제어 중심 적용

## 3. Ownership 제외

- 유선·무선·이더넷 3자 비교·선정 총론: `industrial_wired_wireless_communication_fieldbus_ethernet_interoperability_selection`
- 직렬·필드버스 원리·시공·장애 진단: `fieldbus_serial_reliability_diagnostics`
- 산업용 이더넷·OPC UA·상호운용성: `industrial_ethernet_opcua_interoperability`
