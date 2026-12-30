# GPIB와 SCPI 계측 장비 통신

- **topic_id**: `gpib_scpi_instrumentation_communication`
- **question_type**: `PRINCIPLE_INTERPRETATION`
- **difficulty**: `FIELD_APPLICATION`
- **anchor_count**: `5`
- **source**: repaired 2026-12-31 (removed WirelessHART copy-paste contamination)

## 요약
IEEE-488 GPIB 병렬 버스 구조·3선 핸드셰이크, 역할(Controller/Talker/Listener) 및 SCPI 표준 명령어 체계를 다룬다.

## 핵심 Fact Anchors
- `gpib_scpi_instrumentation_communication_a01`: GPIB(General Purpose Interface Bus, IEEE-488)는 오실로스코프·DMM·전원공급기 등 계측 장비를 연결하는 8비트 병렬 디지털 통신 인터페이스로, 최대 15대 장비 연결과 버스 길이 제약(약 20m 이하)의 특성을 가진다.
- `gpib_scpi_instrumentation_communication_a02`: IEEE-488 버스는 8개의 데이터선(DIO1~8), 3개의 데이터 전송 핸드셰이크선(DAV, NRFD, NDAC), 5개의 인터페이스 관리선(ATN, IFC, REN, SRQ, EOI)으로 총 16개 신호선을 사용하며, 3선 비동기 핸드셰이크로 가장 느린 수신기 속도에 맞춰 무손실 전송을 보장한다.
- `gpib_scpi_instrumentation_communication_a03`: GPIB 버스 위의 장비는 버스를 제어하고 주소를 지정하는 Controller(통상 1대의 Active Controller), 데이터를 송신하는 Talker(동시 1대 활성), 데이터를 수신하는 Listener(동시 다수 가능) 및 일반 Device 역할로 구분되며 고유 주소(0~30)로 식별된다.
- `gpib_scpi_instrumentation_communication_a04`: SCPI(Standard Commands for Programmable Instruments)는 ASCII 문자 기반의 계층형 트리 명령어 체계(예: :MEASure:VOLTage:DC?, *IDN?, *RST)로, 제조사가 달라도 공통 기능의 측정·설정·오류조회 명령을 표준화하여 시험 소프트웨어 재사용성을 높인다.
- `gpib_scpi_instrumentation_communication_a05`: GPIB는 물리·링크 계층 통신 인터페이스이고 SCPI는 응용 계층 제어 명령어 체계로 명확히 구분된다. 따라서 SCPI 명령은 GPIB뿐 아니라 RS-232, USB(USBTMC), LAN(VXI-11/HiSLIP/Raw Socket) 등 다양한 인터페이스 위에서 VISA 추상화 계층을 통해 동일하게 사용할 수 있다.

## 주요 오개념 경계
- `gpib_e001_scpi_only_gpib` (major, ceiling 14): SCPI 명령어가 GPIB 물리 케이블에서만 동작하고 USB/LAN에서는 불가능하다고 단정한다.
- `gpib_e002_multiple_talkers` (major, ceiling 14): 한 GPIB 버스에서 여러 Talker가 동시에 데이터를 송신해도 충돌하지 않는다고 주장한다.
