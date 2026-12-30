# 에너지 하베스팅 변환 방식과 전력 관리

- **topic_id**: `energy_harvesting_transduction_methods_power_management`
- **question_type**: `COMPARE_SELECTION`
- **difficulty**: `FIELD_APPLICATION`
- **anchor_count**: `10`
- **source**: repaired 2026-12-31 (removed WirelessHART copy-paste contamination)

## 요약
주변 환경 에너지(진동·열·광·RF)를 전기에너지로 변환하는 메커니즘 비교와 PMIC·저장소자·초저전력 부하 관리 및 산업 현장 신뢰성 설계를 다룬다.

## 핵심 Fact Anchors
- `energy_harvesting_transduction_methods_power_management_a01`: 에너지 하베스팅(Energy Harvesting)은 산업 현장의 미소 진동·폐열·주변광·RF 등 버려지는 환경 에너지를 수확해 전기로 변환하는 기술로, 배선 시공이나 빈번한 1차전지 교체가 곤란한 오지·회전체·원격 센서 노드의 유지보수 비용을 줄이기 위해 적용한다.
- `energy_harvesting_transduction_methods_power_management_a02`: 압전(Piezoelectric) 진동 하베스터는 PZT·PVDF 등의 기계적 응력·변형으로 전하를 생성하며, 출력 전압이 높고 소형화에 유리하나 높은 출력 임피던스를 갖고 있어 설비 진동 주파수와 구조물의 공진 주파수가 불일치하면 출력이 급감한다.
- `energy_harvesting_transduction_methods_power_management_a03`: 전자기 유도(Electromagnetic) 진동 하베스터는 코일과 영구자석의 상대 운동(패러데이 법칙)으로 저전압·고전류 출력을 내어 저주파·대진폭 진동에 적합하고, 정전(Electrostatic) 방식은 MEMS 커패시터 정전용량 변화를 이용해 집적화에 유리하나 초기 바이어스(일렉트릿 등)와 고전압 제약이 있다.
- `energy_harvesting_transduction_methods_power_management_a04`: 열전(Thermoelectric, TEG) 하베스팅은 제베크(Seebeck) 효과에 따라 고온부와 저온부 간 온도차(ΔT)로 직류 전압을 발생시키며, 높은 절대 온도 자체가 아니라 열원-히트싱크 간 충분한 온도 구배와 열저항(Thermal Resistance) 정합 설계가 핵심이다.
- `energy_harvesting_transduction_methods_power_management_a05`: 광전(Photovoltaic) 방식은 실외 태양광에서 높은 전력 밀도를 얻으나 실내 조도(수백 lx)에서는 출력이 크게 줄고 분광 특성에 맞는 셀(a-Si 등) 선정이 필요하며, RF 하베스팅은 원거리 전력 감쇠가 커 매우 낮은 전력(µW 수준)에 국한된다.
- `energy_harvesting_transduction_methods_power_management_a06`: 하베스팅 방식 선정은 가용 에너지원 특성(진동 스펙트럼, ΔT, 조도), 출력 전력 밀도(µW~mW/cm²), 연속성·간헐성, 출력 파형(AC/DC), 설치 공간, 환경 내구성(온도·진동·분진) 및 수명주기 비용을 종합 비교해 결정한다.
- `energy_harvesting_transduction_methods_power_management_a07`: 하베스터 출력은 매우 낮거나 불안정(저전압 DC 또는 고임피던스 AC)하므로 전력관리회로(PMIC)는 저손실 정류(동기 정류 등), 저전압 콜드 스타트(Cold Start) 승압 DC-DC 컨버터, 임피던스 정합 기반 MPPT(최대전력점 추종) 기능을 수행해야 한다.
- `energy_harvesting_transduction_methods_power_management_a08`: 수확 에너지의 간헐성 보상을 위한 저장소자는 슈퍼커패시터(고충방전 수명·넓은 온도범위·낮은 에너지 밀도·높은 누설전류)와 박막/충전식 이차전지(높은 에너지 밀도·제한된 사이클 수명·온도 제약)의 특성을 비교해 선정한다.
- `energy_harvesting_transduction_methods_power_management_a09`: 초저전력 부하 관리는 센싱·연산·무선 전송의 에너지 버짓(Energy Budget)을 산정하고, 듀티 사이클링(저전력 슬립 모드·짧은 활성 구간), 로컬 데이터 압축·이벤트 기반 전송, 통신 주기 적응 제어를 통해 평균 소비전력을 수확 전력 이하로 유지한다.
- `energy_harvesting_transduction_methods_power_management_a10`: 산업 현장 적용 시 방폭 구역 에너지 제한(본질안전 Ex ia 등 축전 에너지·열원 표면온도 검토), 설비 정지·장기 무발전 구간의 보조 1차전지 하이브리드 구성, 저전압 시 데이터 보존 및 Fail-safe 상태를 설계에 반영한다.

## 주요 오개념 경계
- `eh_e001_teg_no_deltat` (fatal, ceiling 12): 열전 하베스터가 주변과 온도차(ΔT=0) 없이 절대 온도만으로 연속 발전한다고 단정한다.
- `eh_e002_energy_perpetual_deficit` (fatal, ceiling 12): 평균 수확 전력이 평균 소비전력보다 작아도 저장소자만 키우면 영구 자급 운전이 가능하다고 주장한다.
- `eh_e003_direct_no_pmic` (major, ceiling 14): 열전·압전 미소 출력을 정류·승압 PMIC 없이 디지털 MCU에 직접 연결해 상시 동작시킨다고 단정한다.
