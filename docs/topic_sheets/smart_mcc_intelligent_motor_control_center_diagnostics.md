# 스마트 MCC 지능형 전동기 제어반 진단

- **topic_id**: `smart_mcc_intelligent_motor_control_center_diagnostics`
- **question_type**: `COMPARE_SELECTION`
- **difficulty**: `FIELD_APPLICATION`
- **anchor_count**: `10`
- **source**: repaired 2026-12-31 (removed WirelessHART copy-paste contamination)

## 요약
기존 재래식 MCC와 스마트 MCC의 구조 비교, 지능형 보호계전기·네트워크 연동, 전기적 보호·예방진단(MCSA 등), ESD 분리, 아크플래시 안전 및 LCC를 다룬다.

## 핵심 Fact Anchors
- `smart_mcc_intelligent_motor_control_center_diagnostics_a01`: 스마트 MCC(Intelligent Motor Control Center)는 기존의 하드와이어드 릴레이·접점·아날로그 계기 기반 재래식 MCC와 달리, 각 피더 유닛에 마이크로프로세서 기반 지능형 전자 보호계전기·제어기와 산업용 디지털 통신을 통합하여 원격 감시·제어·진단·배선 절감을 달성한다.
- `smart_mcc_intelligent_motor_control_center_diagnostics_a02`: 유닛 구성은 유지보수·교체 신속성을 위한 인출형(Draw-out) 버킷 구조에 차단기/단로기, 전자접촉기, 지능형 모터 보호계전기(EOCR/IMPR/MMPR), 소프트스타터 또는 인버터(VFD), CT/ZCT·전압 검출 및 통신 인터페이스를 모듈화한다.
- `smart_mcc_intelligent_motor_control_center_diagnostics_a03`: 상위 DCS/PLC와의 연동은 Modbus RTU/TCP, Profibus-DP, DeviceNet, EtherNet/IP, Profinet 등 표준 산업용 네트워크를 사용하며, 이중화 토폴로지(링/이중 버스)와 결정적 스캔 주기·주소 관리로 수많은 피더의 입출력 배선·시운전 공수를 크게 줄인다.
- `smart_mcc_intelligent_motor_control_center_diagnostics_a04`: 전기적 보호·계측 기능은 열모델(I²t) 기반 과부하, 결상·역상·전류 불평형, 지락(ZCT/잔류전류), 구속(Locked Rotor), 저전류(공회전/건식 운전 검출), 단락 협조 보호 및 전압·전류·역률·유효/무효전력·고조파 계측을 포함한다.
- `smart_mcc_intelligent_motor_control_center_diagnostics_a05`: 예방진단(PdM) 기능은 기동 전류·기동 시간 추이 감시, 운전 시간·기동 횟수·트립 카운터, 권선·베어링 온도(RTD/PTC), 절연저항·부분방전 온라인 감시, 전류 스펙트럼 분석(MCSA: 회전자 바 손상·편심·베어링 결함 징후)을 통해 계획 보전으로 전환한다.
- `smart_mcc_intelligent_motor_control_center_diagnostics_a06`: 고장 시 밀리초(ms) 단위 이벤트 순서 기록(SOE), 트립 직전 전류·전압 파형(Fault Record/Oscillography)과 원인 코드를 저장하고 DCS/SCADA·자산관리시스템(AMS/CMMS)에 자동 연계하여 근본원인 분석(RCA)과 작업지시 생성을 가속화한다.
- `smart_mcc_intelligent_motor_control_center_diagnostics_a07`: 통신 장애·마스터 고장 시 각 피더의 사전 설정 안전 동작(Hold Last State / De-energize Fail-safe) 및 현장 수동 전환(Local-Remote) 기능을 정의하고, 비상정지(ESD)·안전 인터록(SIS/SIL)은 통신 네트워크에 단독 의존하지 않고 독립 하드와이어드 회로로 분리한다.
- `smart_mcc_intelligent_motor_control_center_diagnostics_a08`: 전기 안전 설계는 아크플래시(Arc Flash) 위험 저감을 위한 원격 조작·폐문 상태 인출(Racking), 내부 아크 방지 등급(IEC 61439/61641), 절연 모선·셔터·격실 분리, 아크 검출 광센서 계전기, 에너지 표지 및 LOTO(Lock-Out Tag-Out) 절차를 포함한다.
- `smart_mcc_intelligent_motor_control_center_diagnostics_a09`: VFD·소프트스타터가 밀집된 MCC는 스위칭 고조파(입력 리액터·필터 검토), 반 내 발열·환기·냉각 설계, PE/EMC 접지 본딩, 동력 케이블과 통신·계측 케이블의 트레이 분리 및 직교 교차 시공을 반영해 오동작과 통신 에러를 예방한다.
- `smart_mcc_intelligent_motor_control_center_diagnostics_a10`: 도입 타당성은 높은 초기 패널·네트워크·교육 비용(CAPEX) 대비 배선·단자대·시운전 시간 절감과 예기치 않은 다운타임 축소(OPEX)를 반영한 생애주기비용(LCC)으로 평가하며, Brownfield 단계 개조 및 OT 사이버보안(계정·포트 통제·펌웨어 검증)을 병행한다.

## 주요 오개념 경계
- `mcc_e001_esd_single_non_safety_bus` (fatal, ceiling 12): 비상정지(ESD)와 SIL 안전 인터록을 비안전 스마트 MCC 일반 통신 버스에 단독 의존해도 안전하다고 단정한다.
- `mcc_e002_bypass_loto_arc_flash` (fatal, ceiling 12): 스마트 MCC는 디지털 방식이므로 LOTO·아크플래시 보호구 없이 활선 점검이 안전하다고 주장한다.
- `mcc_e003_vfd_bus_same_duct` (major, ceiling 14): VFD 동력선과 통신 버스를 동일 덕트에 밀착 포설하면 노이즈가 상쇄된다고 단정한다.
