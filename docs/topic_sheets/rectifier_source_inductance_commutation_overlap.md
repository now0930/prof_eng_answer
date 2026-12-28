# Topic Sheet: rectifier_source_inductance_commutation_overlap

## 1. 메타정보
- Topic ID: `rectifier_source_inductance_commutation_overlap`
- Title: 정류기 전원 인덕턴스와 커뮤테이션 중첩
- Question Type: `PRINCIPLE_INTERPRETATION`
- Difficulty: `DESIGN_EVALUATION`
- Importance: `HIGH`
- Primary Sources:
  - 『원리로 이해하는 전력전자공학 2판』 제3장(3.1~3.7: 단상 반파·전파, SCR 위상제어, AC-AC 컨버터, 전원측 인덕턴스)
  - Mohan, Undeland & Robbins, *Power Electronics: Converters, Applications, and Design* (line-frequency rectifiers, commutation overlap)
  - Rashid, *Power Electronics: Circuits, Devices, and Applications* (phase-controlled rectifiers, AC voltage controllers, cycloconverters)

## 2. 기존 Topic 경계 및 중복 방지
- `power_electronics_converters_motor_drive_control`: 4대 변환단 개요 및 전동기 구동 문항을 소유한다. 본 Topic은 단독 `정류기`, `AC-DC 변환기`, `인버터`, `PWM` alias를 두지 않는다.
- `power_semiconductor_switching_device_characteristics`: 개별 전력반도체 소자 특성(SOA, $Q_{rr}$, 바디 다이오드, SiC/GaN)을 소유한다.
- `industrial_wireless_hart_isa100`: 기존 copy-paste 오염 흔적을 완전히 제거하고 본 Topic에 어떠한 무선통신 내용도 남기지 않는다.
- 주의: `fact_anchor.json`의 `keywords`/`core_terms`에는 `grading_ontology/engineering_concepts.json`의 exact alias를 단독으로 두지 않는다.

## 3. Fact Anchors (7건: `a01`–`a05` 복구·강화 + `a06`–`a07` 신규)
1. `rectifier_source_inductance_commutation_overlap_a01` (`must`): 전원 또는 변압기 누설 인덕턴스($L_s$) 때문에 전류는 $v=L\,di/dt$ 관계에 따라 순간적으로 변할 수 없으며, 도통 경로 전환 시 전류 연속성을 유지하려는 성질이 커뮤테이션 중첩의 근본 원인이다.
2. `rectifier_source_inductance_commutation_overlap_a02` (`must`): 커뮤테이션 중첩은 기존 도통 경로의 전류가 감소하는 동안 새 도통 경로의 전류가 증가하여 두 경로가 일정 각도(중복각 $\mu$) 동안 동시 도통하는 현상이다. 점호각 $\alpha$(제어 지연), R-L 부하 소호각 $\beta$(전류 영점 소호), 중복각 $\mu$(전류 전환 겹침)는 서로 다른 물리량이다.
3. `rectifier_source_inductance_commutation_overlap_a03` (`must`): 중첩 구간에서는 두 경로의 동시 도통으로 출력전압에 노치(저하 구간)가 발생하고 평균 직류 출력전압이 이상 정류기보다 감소한다. 일정 부하전류 $I_o$의 단상 브리지($X_s=\omega L_s$) 조건에서만 $\mu=\cos^{-1}(1-2I_oX_s/V_m)$, $V_o=(V_m/\pi)(1+\cos\mu)=(2V_m/\pi)(1-I_oX_s/V_m)$가 성립하며 3상 브리지 식과 혼용하지 않는다.
4. `rectifier_source_inductance_commutation_overlap_a04` (`must`): 중복각 $\mu$가 커지면 입력전류 파형 왜곡과 고조파, 역률 저하, 소자 전류 스트레스, 스위칭 손실 및 발열 부담이 증가한다.
5. `rectifier_source_inductance_commutation_overlap_a05` (`must`): 대책으로 전원·배선 인덕턴스 최소화, 스너버·보호회로 및 소자 정격(열적 여유 포함) 검토가 필요하며, 파형 해석은 회로·부하 확인 → 입력전압($v_s$) → 점호신호 → 도통구간 → 출력전압·전류($v_o, i_o$) 및 입력전류($i_s$)의 동시 측정·읽기 순서를 따른다.
6. `rectifier_source_inductance_commutation_overlap_a06` (`must`, NEW): 단상 반파·전파 다이오드 정류기 파형은 부하에 따라 달라진다. R-L 부하 반파에서는 인덕터 때문에 전류가 입력 영점 $\pi$를 지나 소호각 $\beta$까지 도통하며, 커패시터 필터에서는 출력전압이 평활되는 대신 다이오드·입력 전류가 봉우리 근처의 좁고 큰 충전 펄스가 된다. 큰 인덕턴스 브리지에서는 연속 $I_o$와 구형파 교번 입력전류 $i_s$가 나타난다.
7. `rectifier_source_inductance_commutation_overlap_a07` (`important`, NEW): SCR 위상제어 브리지에서 점호각 $\alpha$로 도통 시점을 조절하며, 큰 L의 연속전류 R-L 부하에서는 다음 쌍 점호 전 출력전압의 음수 구간이 나타날 수 있다. AC-AC 변환 중 AC 전압제어기는 입력 주파수를 유지한 채 실효값을 조절하고, 사이클로컨버터는 입력 교류에서 저주파 교류를 직접 생성한다.

## 4. 오답 및 과장 판정 규칙 (RSC-E001 ~ RSC-E004)
- `rsc_e001_overlap_equals_alpha_or_beta` (`fatal`, ceiling 13): 중복각 $\mu$가 점호각 $\alpha$ 또는 소호각 $\beta$와 동일한 값이라고 혼동한다.
- `rsc_e002_overlap_increases_dc_voltage` (`fatal`, ceiling 13): 커뮤테이션 중첩이 발생하면 평균 직류 출력전압이 이상 정류기보다 증가한다고 반대로 서술한다.
- `rsc_e003_cap_filter_sinusoidal_current` (`major`, ceiling 14): 커패시터 필터를 붙이면 정류기 입력/다이오드 전류가 펄스 없이 매끈한 정현파가 된다고 단정한다.
- `rsc_e004_ac_vc_frequency_or_1ph_3ph_mix` (`major`, ceiling 14): AC 전압제어기가 출력 주파수를 자유롭게 변환한다거나, 단상 브리지 중복각 공식을 3상 브리지에 그대로 혼용할 수 있다고 단정한다.
