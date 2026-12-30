# 포토다이오드 광센서 동작 모드

- **topic_id**: `photodiode_light_sensor_operation_modes`
- **question_type**: `PRINCIPLE_INTERPRETATION`
- **difficulty**: `FIELD_APPLICATION`
- **anchor_count**: `5`
- **source**: repaired 2026-12-31 (removed WirelessHART copy-paste contamination)

## 요약
포토다이오드의 광전 변환 원리, p-n 접합 극성, 등가회로, 광전지 모드(무바이어스) vs 광전도 모드(역바이어스) 및 설계 고려사항을 다룬다.

## 핵심 Fact Anchors
- `photodiode_light_sensor_operation_modes_a01`: 포토다이오드는 p-n 또는 p-i-n 접합 공핍층에 밴드갭 이상의 에너지를 갖는 광자가 입사할 때 전자-정공 쌍(EHP)이 생성되고, 내부/외부 전계에 의해 분리되어 입사 광량에 비례하는 광전류를 출력하는 반도체 광검출 소자이다.
- `photodiode_light_sensor_operation_modes_a02`: 포토다이오드는 p형 영역이 애노드(양극), n형 영역이 캐소드(음극)로 일반 다이오드와 극성 구조가 같으며, 공핍층에서 생성된 캐리어가 전계로 분리되므로 광전류는 역방향(캐소드→애노드)으로 흐르고 실제 설계 시 패키지 마킹과 데이터시트로 극성을 반드시 확인해야 한다.
- `photodiode_light_sensor_operation_modes_a03`: 포토다이오드의 등가회로는 이상적 광전류원(I_p)에 병렬로 이상 다이오드, 병렬 분로 저항(R_sh: 무바이어스 열잡음·누설전류 영향, 역바이어스 암전류는 접합 생성-재결합 전류도 동시 기여), 접합 커패시턴스(C_j: 대역폭·응답속도 제한)가 연결되고, 직렬로 직렬 저항(R_s)이 결합된 모델로 정적·동적 특성을 해석한다.
- `photodiode_light_sensor_operation_modes_a04`: 동작 모드는 무바이어스(0V)로 동작하는 광전지 모드(Photovoltaic: 암전류 최소·낮은 1/f 잡음·고정밀 저조도 측정에 유리, C_j 커서 저속)와 역바이어스를 인가하는 광전도 모드(Photoconductive: 공핍층 확장으로 C_j 감소·고속 응답에 유리, 암전류와 샷 잡음 증가)로 구분한다.
- `photodiode_light_sensor_operation_modes_a05`: 회로 설계 시 암전류의 지수적 온도 상승, 접합 커패시턴스(C_j)와 귀환 커패시턴스(C_f)에 의한 TIA 발진 방지(위상 보상), 분로 저항 열잡음, 응답속도-감도 트레이드오프, 광학 파장 감도(Responsivity) 및 외란광 차폐를 함께 고려한다.

## 주요 오개념 경계
- `pd_e001_reverse_bias_lowers_dark_current` (major, ceiling 14): 역바이어스를 높이면 암전류가 광전지 모드보다 작아진다고 단정한다.
- `pd_e002_sub_bandgap_equal` (major, ceiling 14): 밴드갭보다 낮은 에너지의 광자도 동일한 효율로 전자-정공 쌍을 생성한다고 주장한다.
