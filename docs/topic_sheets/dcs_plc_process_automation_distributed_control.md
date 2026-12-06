# Topic Sheet: dcs_plc_process_automation_distributed_control

## 1. 메타정보
- Topic ID: `dcs_plc_process_automation_distributed_control` (초안 Pack ID: `dcs_plc`)
- Title: PLC와 DCS 비교·분산제어 구조·이중화 및 공정 자동화 적용
- Question Type: `COMPARE_SELECTION`
- Difficulty: `FIELD_APPLICATION`
- Importance: `HIGH`
- Primary Source: *Lessons in Industrial Instrumentation, Version 2.32* (`liii_2v32.pdf`: Chapter 12, §10.4 p.743~745, §29.13.4 p.2377~2379, §29.13.5 p.2383~2386, §29.14 p.2387~2391)

## 2. 기존 Topic 경계 및 중복 방지
- 기존 `plc_dcs_scada_remote_io_architecture_redundancy_availability_reliability`는 SCADA·PC 기반 제어·Remote I/O·RAM 가용도/신뢰도 전반을 소유한다.
- 본 Topic(`dcs_plc_process_automation_distributed_control`)은 **PLC와 DCS의 정의·구조·적용 차이**, **DCS 분산제어 구조와 단일 고장점(SPOF) 완화**, **DCS 이중화와 가용성 한계**, **연속·다중 루프 공정 자동화에서 DCS 적용 이유**, **PLC·DCS 기능 중첩과 선정 기준**, **DCS(BPCS)와 SIS/SIL의 역할 구분**에 집중한다.
- 원서에서 직접 확인되지 않은 세부 항목(PLC CPU 스캔 세부 순서, 특정 통신 프로토콜 규격, SIS의 상세 SIL 계산 요구사항)은 별도 표준 근거 확보 전까지 확정 Fact로 단정하지 않는다.

## 3. Fact Anchors (DCS-PLC-01 ~ DCS-PLC-08)
1. `dpl_01_plc_dcs_definition_comparison` (DCS-PLC-01): PLC(범용 프로그램 가능 제어기)와 DCS(분산 제어 노드·네트워크 기반 공정 감시·제어 시스템)의 정의·목적·구조·운전 통합 차이 비교. 속도만으로 양분하거나 PLC PID 불가·DCS 시퀀스 불가로 단정 금지.
2. `dpl_02_plc_system_architecture` (DCS-PLC-02): Input/Output Module, CPU, Memory, Communication Interface, Programming Device 구성과 릴레이 제어 대체·재프로그래밍·이산/시퀀스/타이머·카운터/모터 기동·정지 제어.
3. `dpl_03_dcs_system_architecture` (DCS-PLC-03): Field Instrument, I/O Module, Controller, Control Network, Operator/Engineering Workstation, Historian/Alarm 기능 구성과 통합 운전·엔지니어링 인터페이스.
4. `dpl_04_dcs_distributed_control_spof` (DCS-PLC-04): 중앙 단일 컴퓨터 집중에서 벗어나 다수 제어 노드에 루프를 분산 실행해 단일 고장점(SPOF) 영향을 줄이고 장애 영향을 국소화하며 배선 거리를 줄이는 분산제어 본질.
5. `dpl_05_dcs_redundancy_availability` (DCS-PLC-05): Controller·Network·I/O·Power Supply 이중화와 상태 진단·예비 절체를 통한 운전 연속성 향상. 모든 DCS 기본 이중화 단정, 무정지 절대 보장, SIL 동일시 금지.
6. `dpl_06_dcs_process_automation_rationale` (DCS-PLC-06): 연속공정(정유·석유화학·화학·발전·제철·제지)에서 다중 PID 루프 분산 실행과 중앙 운전실 통합 감시·알람 시간 기록·이력 분석·유지보수 정보 통합을 위한 DCS 적용 이유.
7. `dpl_07_plc_dcs_convergence_selection` (DCS-PLC-07): 현대 PLC의 네트워크·분산·이중화 지원, DCS의 시퀀스 제어 및 Fieldbus 현장 기능 블록 분산에 따른 기능 중첩과 공정 특성·가용성·유지보수·LCC 기반 종합 선정.
8. `dpl_08_dcs_sis_sil_boundary` (DCS-PLC-08): BPCS(정상 공정 제어)와 SIS(위험 시 안전상태 유도)의 역할·독립성·SIL 구분. 별도 안전 인증·설계 근거 없이 DCS 자체나 이중화만으로 SIL/Fail-safe 확보 주장 금지.

## 4. 오답 및 과장 판정 규칙 (DPL-E001 ~ DPL-E008)
- DPL-E001: PLC는 PID 제어가 불가능하다.
- DPL-E002: DCS는 시퀀스 제어가 불가능하다.
- DPL-E003: 모든 DCS는 CPU·통신·I/O가 기본 이중화되어 있다.
- DPL-E004: DCS 이중화만으로 Fail-safe가 보장된다.
- DPL-E005: DCS 자체가 SIL을 보장한다 / 기본 지원한다.
- DPL-E006: PLC는 FA에만, DCS는 PA에만 사용된다.
- DPL-E007: 분산제어는 제어기를 여러 대 설치하는 것만을 의미한다.
- DPL-E008: DCS를 사용하면 공정 중단이 발생하지 않는다.
