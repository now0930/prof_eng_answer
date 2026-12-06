# dcs_plc_process_automation_distributed_control

## 개요
- 제목: PLC와 DCS 비교·분산제어 구조·이중화 및 공정 자동화 적용
- 문항 유형: `COMPARE_SELECTION` / 난이도: `FIELD_APPLICATION` / 중요도: `HIGH`
- 주 출처: *Lessons in Industrial Instrumentation, Version 2.32* (`liii_2v32.pdf`: Chapter 12, §10.4 p.743~745, §29.13.4 p.2377~2379, §29.13.5 p.2383~2386, §29.14 p.2387~2391)

## 소유 범위 및 기존 Topic 경계
- 본 Topic Pack은 PLC와 DCS의 정의·구조·적용 차이, PLC/DCS 핵심 구성, DCS 분산제어와 단일 고장점(SPOF) 완화, DCS 이중화와 가용성 한계, 연속공정 자동화에서의 DCS 적용 이유, PLC·DCS 기능 중첩 및 선정 기준, BPCS(DCS)와 SIS/SIL 경계를 평가한다.
- SCADA·PC 기반 제어·Remote I/O·RAM 신뢰도 지표 중심 문항은 기존 `plc_dcs_scada_remote_io_architecture_redundancy_availability_reliability` 소유 범위를 유지한다.
- 원서에서 직접 확인되지 않은 세부 항목(PLC CPU 스캔 세부 순서, 특정 통신 프로토콜 규격, SIS의 상세 SIL 설계·계산 기준)은 별도 표준 근거 확보 전까지 확정 Fact로 승격하지 않는다.
