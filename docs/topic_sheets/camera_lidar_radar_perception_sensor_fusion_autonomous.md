# 카메라 라이다 레이다 인지 센서 퓨전

- **topic_id**: `camera_lidar_radar_perception_sensor_fusion_autonomous`
- **question_type**: `COMPARE_SELECTION`
- **difficulty**: `FIELD_APPLICATION`
- **anchor_count**: `10`
- **source**: repaired 2026-12-31 (removed WirelessHART copy-paste contamination)

## 요약
자율주행 및 무인 이동체에서 카메라·LiDAR·밀리미터파 레이더의 특성 비교, 시공간 정합, 융합 아키텍처, 상태 추정, 안전성 검증을 다룬다.

## 핵심 Fact Anchors
- `camera_lidar_radar_perception_sensor_fusion_autonomous_a01`: 카메라는 고해상도 RGB 색상·텍스처·의미(Semantic) 정보를 제공하여 차선·신호등·표지판 인식에 강점이 있으나, 조도 변화·역광·야간·악천후에 취약하고 단안 카메라는 절대 깊이(Depth) 추정의 스케일 모호성이 존재한다.
- `camera_lidar_radar_perception_sensor_fusion_autonomous_a02`: LiDAR는 펄스 ToF(Time of Flight) 또는 FMCW 방식으로 정밀한 3차원 포인트클라우드 거리·형상 정보를 생성하나, 안개·폭우·분진의 미(Mie) 산란과 고반사/저반사(검은 차체) 표면에 민감하고 기계식/고체형 비용·내구·전력 제약이 있다.
- `camera_lidar_radar_perception_sensor_fusion_autonomous_a03`: 밀리미터파 레이더(통상 77 GHz 대역)는 전파 투과성이 높아 비·안개·눈·야간에 강인하고 도플러 효과로 반경방향 상대속도를 직접 측정하나, 각분해능이 낮아 정지 객체의 형상 분류가 어렵고 다중경로·클러터(Clutter) 오검출이 발생한다.
- `camera_lidar_radar_perception_sensor_fusion_autonomous_a04`: 카메라·LiDAR·레이더는 해상도, 거리 정확도, 속도 직접 측정, 의미 정보, 악천후 내성, 비용 측면에서 상호 보완적이므로 단일 센서 의존을 피하고 운행설계영역(ODD)과 요구 안전수준에 따라 센서 조합을 선정한다.
- `camera_lidar_radar_perception_sensor_fusion_autonomous_a05`: 다중 센서 융합의 선행 조건인 시공간 동기화는 외부 캘리브레이션(Extrinsic: 회전 R·병진 t)과 내부 캘리브레이션(Intrinsic)을 통한 공간 정합, PTP/PPS·하드웨어 트리거 기반 시간 스탬프 정렬, 주행 중 에고-모션 보정(Deskewing)으로 구성된다.
- `camera_lidar_radar_perception_sensor_fusion_autonomous_a06`: 융합 아키텍처는 원시 데이터를 결합하는 조기/저수준 융합(Early/Low-level), 특징 벡터를 결합하는 중기/특징 수준 융합(Mid/Feature-level), 각 센서 검출 결과를 결합하는 후기/객체 수준 융합(Late/Object-level)으로 구분되며 정보 손실, 연산량, 통신 대역폭, 고장 격리성 간 트레이드오프가 있다.
- `camera_lidar_radar_perception_sensor_fusion_autonomous_a07`: 추적 및 상태 추정 계층에서는 비선형 운동·측정 모델을 다루는 EKF/UKF/Particle Filter와 측정치-트랙을 연결하는 데이터 연관(Gating, Hungarian, JPDA 등)을 사용해 다중 객체의 위치·속도·공분산(불확실성)을 일관되게 갱신한다.
- `camera_lidar_radar_perception_sensor_fusion_autonomous_a08`: 센서 오염·가림·고장이나 측정치 상충 시 신뢰도(Confidence)·이상치 검출(Mahalanobis 거리·χ² 검증)로 불량 센서를 격리하고, 잔여 센서 기반의 성능 저하 운전(Degraded Mode / Fail-operational)과 최소 위험 상태(MRM) 전환 전략을 갖춰야 한다.
- `camera_lidar_radar_perception_sensor_fusion_autonomous_a09`: 인지 융합 시스템은 고속 주행 제어를 위한 단대단 지연(End-to-End Latency) 예산, 센서 대역폭(Automotive Ethernet/TSN), ECU 연산량(TOPS)·전력·방열 설계, 메모리 및 실시간 결정성 확보가 필수적이다.
- `camera_lidar_radar_perception_sensor_fusion_autonomous_a10`: 인지 융합 검증은 기능안전(ISO 26262)의 하드웨어·소프트웨어 고장 대응뿐 아니라 센서 성능 한계로 인한 위험을 다루는 의도된 기능 안전(SOTIF, ISO 21448)을 포함해 시뮬레이션(SIL/HIL), 폐쇄 시험장, 실도로 코너 케이스 시나리오로 정량 평가한다.

## 주요 오개념 경계
- `clr_e001_lidar_weather_immune` (major, ceiling 14): LiDAR가 안개·폭우에서도 광산란 감쇠 없이 레이더와 동일하게 투과한다고 단정한다.
- `clr_e002_no_sync_fusion` (major, ceiling 14): 센서 위치·획득 시점이 달라도 캘리브레이션과 시간 동기화 없이 융합 정합이 자동 보장된다고 주장한다.
- `clr_e003_ignore_sotif` (major, ceiling 14): ISO 26262 하드웨어 고장률만 충족하면 센서 인지 한계(역광·차폐) 위험까지 자동 제거된다고 단정한다.
