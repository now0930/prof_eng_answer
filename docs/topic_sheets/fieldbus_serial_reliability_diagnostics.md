# 산업용 필드버스·직렬통신 원리, 신뢰성 요인 및 장애 진단

## 0. Topic identity

- Topic ID: `fieldbus_serial_reliability_diagnostics`
- Question Type: `DIAGNOSIS_ACTION`
- Difficulty: `FIELD_APPLICATION`
- Selection importance: `HIGH`
- Reference: IEC 61158 / IEC 61784, ISO 11898 (CAN), TIA/EIA-485, Lessons In Industrial Instrumentation

## 1. 출제 의도

산업용 필드버스 및 직렬 멀티드롭 통신의 물리계층·매체접근제어(MAC) 원리를 설명하고,
시공·배선·종단·접지·트래픽 조건이 통신 신뢰성에 미치는 영향을 분석한다.
현장에서 노드 탈락, 통신 속도 저하, 에러율 상승 등 장애가 발생했을 때
자가진단·구간 분리·전기적 측정으로 원인을 규명하고 조치할 수 있어야 한다.

## 2. 직접 포함 범위

1. 아날로그(4–20 mA) 대비 디지털 필드버스 전환 배경(노이즈 내성, 다중 노드, 배선 절감, 자가진단)
2. 차동 신호(Differential signaling) 기반 물리계층 원리(RS-485, CAN, IEC 61158-2 MBP 구분)
3. 동기/비동기 직렬 전송 및 산업용 통신 특성(짧은 프레임, 결정적 주기 송수신, 낮은 지터)
4. 버스 접근 제어(MAC) 방식 구분(Master-Slave/Polling, Token-Passing, CAN 비파괴 비트 중재 Dominant/Recessive)
5. 대표 필드버스 프로토콜과 물리계층 매핑(PROFIBUS-DP/PA, FOUNDATION Fieldbus H1, DeviceNet, Modbus RTU, CC-Link)
6. 통신 신뢰성 저하 요인: 트렁크·스퍼 길이 상한과 전송속도 트레이드오프
7. 종단저항(Termination resistor) 임피던스 정합과 신호 반사, 토폴로지(데이지체인 vs 과도한 분기)
8. 케이블 규격·전원선 이격·실드 단일점 접지(접지 루프 방지) 및 버스 전원 예산/전압 강하
9. 대역폭·부하 증가 시 잠재 시공 결함 발현 메커니즘(CRC 에러, 재전송, 노드 탈락/재접속)
10. 현장 장애 진단 절차: 자가진단(에러 카운터·상태 LED), 최대 부하/속도별 에러율 분석, 전원·최원단 종단 전압·종단저항·실드 전류 측정, 버스 분석기/오실로스코프 구간 분리

## 3. Ownership 제외

- Fieldbus vs Industrial Ethernet vs 산업용 무선 비교·선정, OPC UA, 게이트웨이, Brownfield 전환, Device Profile/DD/GSDML 상호운용성: `industrial_wired_wireless_communication_fieldbus_ethernet_interoperability_selection`
- 실시간성·TSN·시간동기화·이중화 절체: `industrial_network_realtime_determinism_time_synchronization_fault_recovery_resilience`
- 플랜트 전역 접지·UPS·EMC 일반론: `instrumentation_power_grounding_shielding_ups_ground_loop_emc`
- 4–20 mA 아날로그 전류루프: `analog_current_loop_4_20ma_two_wire_active_passive_troubleshooting`

## 4. 핵심 Fact

- RS-485(TIA/EIA-485)와 CAN(ISO 11898)은 모두 차동 신호 기반 멀티드롭 버스이지만 서로 다른 물리계층·트랜시버 규격이며, CAN은 RS-485 기반이 아니다.
- 버스 접근 제어 방식은 프로토콜마다 다르다: CAN/DeviceNet은 Dominant/Recessive 비파괴 비트 중재를 사용하고, Modbus RTU는 Master-Slave, PROFIBUS-DP는 Master-Slave + Token-Passing을 사용한다.
- 트렁크 누적 길이와 스퍼(분기) 길이가 규격을 초과하거나 종단저항이 누락·중복되면 임피던스 부정합으로 신호 반사가 발생하여 고속·고부하 구간에서 CRC 에러와 노드 탈락이 급증한다.
- 필드버스 실드는 저주파 접지 루프 전류 유입을 막기 위해 원칙적으로 단일점(한쪽) 접지를 적용하며, 전원선과 물리적으로 이격 포설한다.
- 현장 진단은 자가진단(에러율·상태 LED)으로 이상 노드를 좁힌 뒤, 최원단 종단 전압·버스 전원·종단저항·실드 전류 측정 및 구간 분리(이분 탐색/부품 교체 검증)로 물리계층과 프로토콜 결함을 구분한다.

## 5. 대표 오답과 false-positive 경계

- CAN 통신이 RS-485 물리계층에 기반한다(또는 RS-485가 CAN 기반이다).
- 모든 산업용 필드버스가 중앙 조율기 없이 Dominant/Recessive 비트 중재로만 동작한다.
- 종단저항은 설치하지 않아도 통신 속도가 느리면 항상 문제가 없다.
- 실드는 노이즈 차단을 위해 항상 양단 직접 접지해야 한다.
- 디지털 통신은 에러가 발생하지 않으므로 시공 품질이나 전원선 이격은 무관하다.
- 고주파 EMC 대응을 위해 한쪽은 직접 접지, 반대쪽은 캐패시터(용량성) 접지를 적용하는 조건부 설명은 허용한다.

## 6. 답안 전개

1. 필드버스 도입 배경 및 계층별(물리·MAC·프로토콜) 구분
2. 직렬·필드버스 통신 원리(차동 신호, 주기 송수신, 버스 중재/폴링)
3. 통신 신뢰성에 영향을 미치는 설계·시공 요인(길이·속도·종단저항·접지·전원·트래픽)
4. 현장 장애 진단 절차 및 계측 검증(자가진단·부하 테스트·전기적 측정·구간 분리)
