# Topic Sheet: power_semiconductor_switching_device_characteristics

## 1. 메타정보
- Topic ID: `power_semiconductor_switching_device_characteristics`
- Title: 전력반도체 스위칭 소자의 특성과 선정 기준
- Question Type: `COMPARE_SELECTION`
- Difficulty: `FIELD_APPLICATION`
- Importance: `HIGH`
- Primary Sources:
  - 『원리로 이해하는 전력전자공학 2판』 제2장(전력용 반도체 스위치)
  - Mohan, Undeland & Robbins, *Power Electronics: Converters, Applications, and Design* (device characteristics, SOA, reverse recovery, thermal design)
  - Rashid, *Power Electronics: Circuits, Devices, and Applications* (uncontrolled / semi-controlled / fully-controlled switches, snubber & protection)
  - IEC 60747 series (*Semiconductor devices* — ratings, thermal impedance, switching loss definitions)

## 2. 기존 Topic 경계 및 중복 방지
- `power_electronics_converters_motor_drive_control`: 4대 변환단 개요 및 전동기 구동 제어(V/f·벡터제어) 대표 문항을 소유한다. 본 Topic은 단독 `전력변환기`, `인버터`, `정류기`, `PWM` alias를 두지 않고, **전력반도체 스위치 자체의 손실·역회복·제어 분류·SOA·바디 다이오드·WBG(SiC/GaN)·구동/냉각/보호 설계** 문항군을 소유한다.
- `rectifier_source_inductance_commutation_overlap`: 정류기 회로 파형 및 전원 인덕턴스 중복각($\mu$) 해석을 소유한다.
- `industrial_wireless_hart_isa100`: 기존 copy-paste 오염 흔적을 완전히 제거하고 본 Topic에 어떠한 무선통신 내용도 남기지 않는다.
- 주의: `fact_anchor.json`의 `keywords`/`core_terms`에는 `grading_ontology/engineering_concepts.json`의 exact alias(예: `정류기`, `인버터`, `rectifier`, `inverter`, `교류`, `직류`, `AC`, `DC` 등)를 단독으로 두지 않는다.

## 3. Fact Anchors (7건: `a01`–`a05` 복구·강화 + `a06`–`a07` 신규)
1. `power_semiconductor_switching_device_characteristics_a01` (`must`): 이상적 스위치는 도통(ON) 시 전압강하가 0, 차단(OFF) 시 전류가 0이어서 이상 손실($P=VI=0$)이지만, 실제 전력반도체는 도통손실($P_c$, MOSFET은 $I_{rms}^2 R_{DS(on)}$, 전압강하형 소자는 $V_{on}I_{avg}$)과 스위칭손실($P_{sw}\approx (E_{on}+E_{off})f_s$)이 발생하며 스위칭 주파수와 수동소자(필터) 크기·손실 사이 트레이드오프가 존재한다.
2. `power_semiconductor_switching_device_characteristics_a02` (`must`): PN 다이오드는 순방향 도통 시 저장된 소수 캐리어 때문에 역전압 인가 직후 역회복 전류가 흐르며, 역회복 시간($t_{rr}=t_a+t_b$), 최대 역회복 전류($I_{RRM}$), 파형 적분 전하량($Q_{rr}=\int |i_R(t)|\,dt$, $E_{rr}\approx Q_{rr}V_R$)을 함께 평가해야 한다. 쇼트키 다이오드는 다수 캐리어 전도 방식으로 저장전하에 의한 역회복이 매우 작다.
3. `power_semiconductor_switching_device_characteristics_a03` (`must`): 전력반도체는 외부 제어 가능성에 따라 비제어(다이오드), 반제어(SCR·TRIAC: 게이트로 턴온 가능하나 턴오프는 주전류를 유지전류 이하로 낮추고 소호·회복시간 확보 필요), 완전제어(GTO·BJT/달링턴·MOSFET·IGBT)로 구분하며, 전류제어형(BJT·GTO 역게이트 전류)과 전압제어형(MOSFET·IGBT 절연 게이트) 구동 특성을 구별한다.
4. `power_semiconductor_switching_device_characteristics_a04` (`must`): 소자 선정은 스위칭 속도·정격·손실·구동 용이성을 종합 비교해 결정한다. MOSFET은 다수 캐리어 고속 소자로 고주파 SMPS·저/중전압에 유리하며, IGBT는 MOS 게이트 구동과 바이폴라 전도를 결합해 고전압·대전류 구동에 유리하나 턴오프 꼬리전류 때문에 고주파 손실이 증가한다.
5. `power_semiconductor_switching_device_characteristics_a05` (`must`): SOA(Safe Operating Area)는 최대 차단전압, 최대 전류, 정전력 제한선($P=VI$), 펄스 폭, 접합온도 및 2차 항복 경계를 반영한 안전 동작 영역이다. 개별 최대 정격(예: 600 V와 50 A)을 동시에 인가할 수 없으며, 열폭주(열적 파괴)와 국부 전류 집중(2차 항복)을 방지하도록 실제 동작점을 SOA 내부에 두어야 한다.
6. `power_semiconductor_switching_device_characteristics_a06` (`must`, NEW): N채널 전력 MOSFET은 P-바디와 N-드리프트 사이 PN 접합으로 내부 바디 다이오드가 형성되어 고주파 하프브리지·동기정류에서 역회복 손실·오버슈트·링잉을 유발할 수 있다. 와이드 밴드갭 소자 중 SiC는 고전압·고온·고효율 변환에, GaN은 고속·고주파·고전력밀도에 유리하며 빠른 스위칭 에지에 따른 레이아웃·구동·EMI 관리가 필요하다.
7. `power_semiconductor_switching_device_characteristics_a07` (`important`, NEW): 전력반도체 신뢰성 확보에는 게이트 구동회로(게이트 전하, 피크 전류, 게이트 저항, 절연, 데드타임, 밀러 효과), 열설계($T_j$, $R_{\theta JC}$, $R_{\theta JA}$, 과도 열 임피던스 $Z_\theta(t)$) 및 보호회로(클램프/TVS, 크로우바, RC/RCD 스너버, desaturation/과전류 차단)를 함께 설계해야 한다.

## 4. 오답 및 과장 판정 규칙 (PSW-E001 ~ PSW-E004)
- `psw_e001_simultaneous_max_rating_without_soa` (`fatal`, ceiling 13): 최대 정격전압과 최대 정격전류를 SOA 검토 없이 동시에 인가해 운전할 수 있다고 단정한다.
- `psw_e002_scr_triac_gate_only_turnoff` (`fatal`, ceiling 12): 일반 SCR 또는 TRIAC을 게이트 신호 제거나 반대 게이트 신호만으로 임의 턴오프할 수 있다고 단정한다.
- `psw_e003_qrr_misconception` (`major`, ceiling 14): $Q_{rr}$가 작으려면 $I_{RRM}$과 $t_{rr}$이 둘 다 개별적으로 반드시 작아야 한다고 단정하거나, 역회복은 $t_{rr}$만 보면 충분하고 $Q_{rr}$·$I_{RRM}$은 무관하다고 서술한다.
- `psw_e004_body_diode_or_sic_zero_transient` (`major`, ceiling 14): MOSFET 바디 다이오드는 역회복이 전혀 없거나 SiC 쇼트키 다이오드는 접합 정전용량 충·방전(변위전류)까지 포함해 모든 스위칭 과도전류가 0이라고 단정한다.
