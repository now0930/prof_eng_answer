# fieldbus_serial_reliability_diagnostics

- **제목**: 산업용 필드버스·직렬통신 원리, 신뢰성 요인 및 장애 진단
- **문제 유형**: `DIAGNOSIS_ACTION`
- **난이도 / 중요도**: `FIELD_APPLICATION` / `HIGH`
- **Topic Sheet**: `docs/topic_sheets/fieldbus_serial_reliability_diagnostics.md`

## 포함 범위

- 아날로그(4-20 mA) 대비 디지털 필드버스 전환 배경
- 차동 신호 물리계층(RS-485, CAN, IEC 61158-2 MBP) 및 프로토콜별 MAC(Master-Slave, Token-Passing, CAN 비파괴 비트 중재) 구분
- 트렁크·스퍼 길이, 전송속도, 종단저항 임피던스 정합, 실드 단일점 접지, 전원선 이격, 고부하 시 잠재 시공 결함 발현
- 자가진단(에러율·LED), 최대 부하/속도별 에러율 분석, 최원단 종단전압·실드 전류 측정, 구간 분리 기반 현장 장애 진단

## Ownership 경계

- Fieldbus vs Industrial Ethernet vs 산업용 무선 비교·선정, OPC UA, 게이트웨이, Brownfield 전환, Device Profile/DD/GSDML 상호운용성은 `industrial_wired_wireless_communication_fieldbus_ethernet_interoperability_selection`이 소유한다.
