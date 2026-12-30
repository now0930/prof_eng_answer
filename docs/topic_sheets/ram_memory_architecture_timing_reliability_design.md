# RAM 메모리 구조 타이밍과 신뢰성 설계

- **topic_id**: `ram_memory_architecture_timing_reliability_design`
- **question_type**: `PRINCIPLE_INTERPRETATION`
- **difficulty**: `FIELD_APPLICATION`
- **anchor_count**: `10`
- **source**: repaired 2026-12-31 (removed WirelessHART copy-paste contamination)

## 요약
휘발성 RAM(SRAM/DRAM) 셀 구조, 리프레시, 타이밍 파라미터, DDR 인터페이스, 실시간 제어기 요구사항 및 ECC/March C- 신뢰성 설계를 다룬다.

## 핵심 Fact Anchors
- `ram_memory_architecture_timing_reliability_design_a01`: 휘발성 RAM은 전원 차단 시 데이터가 소실되며, 6T 플립플롭 기반 SRAM(리프레시 불필요·고속·저밀도·고비용)과 1T1C 커패시터 기반 DRAM(고밀도·저비용·리프레시 필수·상대적 저속)으로 구분된다.
- `ram_memory_architecture_timing_reliability_design_a02`: DRAM 셀 커패시터의 전하는 누설전류로 점차 감소하므로 일정 주기마다 재충전하는 리프레시(tREFI/tRFC, Auto/Self Refresh)가 필요하며, 읽기 동작 시 전하 공유로 원 데이터가 변하므로 Sense Amplifier로 증폭해 다시 써주는 파괴적 읽기(Destructive Read) 후 재기록(Restore)이 필수적이다.
- `ram_memory_architecture_timing_reliability_design_a03`: RAM 내부 계층은 Channel–Rank–Bank–Array로 병렬화되고 각 어레이는 Wordline(Row), Bitline(Column), Row Buffer, Sense Amplifier로 구성된다. 같은 Row 재접근(Row Hit)은 빠르지만 다른 Row 접근(Row Miss/Conflict)은 Precharge와 Activate가 추가되어 지연이 크게 증가한다.
- `ram_memory_architecture_timing_reliability_design_a04`: 주요 DRAM 타이밍 파라미터는 Row 활성화 후 Column 읽기까지의 tRCD, Column 명령 후 첫 데이터 출력까지의 tCAS(CL), Row 닫기(Precharge) 시간 tRP, 최소 Row 활성 유지 시간 tRAS이며, 클록 주파수만 높여도 타이밍(ns)과 Row Miss 패턴이 맞지 않으면 실효 지연이 크게 줄지 않는다.
- `ram_memory_architecture_timing_reliability_design_a05`: 동기식 DRAM(SDRAM/DDR)은 클록 상승·하강 에지 양쪽 전송(Double Data Rate), 버스트(Burst) 전송, 프리페치(Prefetch)로 피크 대역폭을 높이며, 고속 신호무결성 확보를 위해 차동 클록·DQS 스트로브·ODT(On-Die Termination)·트레이스 등길이 배선을 적용한다.
- `ram_memory_architecture_timing_reliability_design_a06`: 산업용·실시간 제어기는 평균 대역폭보다 최악 접근시간(WCET) 결정성이 중요하므로, 인터럽트/고속 제어 루프 코드는 결정적인 SRAM/TCM에 배치하고 DRAM 사용 시 캐시 일관성(DMA 시 Clean/Invalidate)·MPU 보호·리프레시 지터 영향을 설계에 반영한다.
- `ram_memory_architecture_timing_reliability_design_a07`: 메모리 고장은 일시적 비트 반전인 소프트 에러(SEU: 우주선·중성자·알파입자, 전원 글리치, 크로스토크)와 물리적 손상인 하드 에러(Stuck-at, Transition, Coupling, Data Retention Fault)로 나뉘며, 미세공정·저전압·고온일수록 발생률이 높아진다.
- `ram_memory_architecture_timing_reliability_design_a08`: 신뢰성 보호 기법은 검출 전용 패리티(Parity, 1비트 오류 검출·교정 불가), SECDED ECC(단일 비트 교정·2비트 검출, 해밍 코드 확장), 잠복 오류 누적을 막는 주기적 메모리 스크러빙(Scrubbing), 이중화/Chipkill 등으로 요구 SIL/가용성에 맞춰 설계한다.
- `ram_memory_architecture_timing_reliability_design_a09`: 고신뢰 제어기와 안전계장(IEC 61508 등)은 부팅 시 POST와 운전 중 비파괴 분할 자가진단으로 March C- 알고리즘 등을 수행해 Stuck-at·Transition·Coupling 결함을 검출하고, 목표 진단 커버리지(DC)와 워치독 안전 상태 전환을 확보한다.
- `ram_memory_architecture_timing_reliability_design_a10`: 신뢰성 있는 보드·시스템 설계는 저임피던스 전원분배망(PDN)과 디커플링 커패시터, 고온 디레이팅(85℃ 이상 리프레시 2배 등), EMC 차폐, 전원 차단 시 핵심 상태 보존을 위한 비휘발성 메모리(FRAM, MRAM, 배터리 백업 SRAM) 병용 및 수명주기 교체를 포함한다.

## 주요 오개념 경계
- `ram_e001_dram_no_refresh` (fatal, ceiling 12): DRAM이 전원 인가 중 리프레시와 파괴적 읽기 복원 없이 데이터를 영구 유지한다고 단정한다.
- `ram_e002_parity_corrects_bit` (fatal, ceiling 12): 단순 1비트 패리티 코드만으로 오류 위치를 특정해 자동 교정할 수 있다고 주장한다.
- `ram_e003_volatile_survives_poweroff` (major, ceiling 14): 별도 백업 전원이나 비휘발성 메모리 없이 일반 DRAM/SRAM이 정전 시 데이터를 보존한다고 단정한다.
