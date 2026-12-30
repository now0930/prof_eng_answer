# 로봇 매니퓰레이터 자유도와 기구학 작업공간

- **topic_id**: `robot_manipulator_degrees_of_freedom_kinematics_workspace`
- **question_type**: `PRINCIPLE_INTERPRETATION`
- **difficulty**: `FIELD_APPLICATION`
- **anchor_count**: `10`
- **source**: repaired 2026-12-31 (removed WirelessHART copy-paste contamination)

## 요약
로봇 매니퓰레이터의 자유도, 기구 구조 분류, D-H 모델, 정·역기구학, 야코비안, 특이점, 작업공간, 궤적 계획 및 산업 안전을 다룬다.

## 핵심 Fact Anchors
- `robot_manipulator_degrees_of_freedom_kinematics_workspace_a01`: 자유도(DOF)는 로봇 매니퓰레이터의 위치와 자세를 독립적으로 결정하는 관절 변수의 최소 수이며, 3차원 공간에서 임의의 위치(3: x, y, z)와 자세(3: roll, pitch, yaw)를 모두 달성하려면 최소 6자유도가 필요하다. 7자유도 이상은 여유자유도(Redundant DOF)로 장애물·특이점 회피에 유리하다.
- `robot_manipulator_degrees_of_freedom_kinematics_workspace_a02`: 기구학적 구조는 직교(Cartesian), 원통(Cylindrical), 구면(Spherical), SCARA(수평면 고속 조립·수직 고강성), 수직다관절(Articulated, 6축 범용), 병렬/델타(저관성·고속·좁은 작업공간)로 구분되며, 강성·속도·작업공간 대비 설치면적에 따라 선정한다.
- `robot_manipulator_degrees_of_freedom_kinematics_workspace_a03`: 링크 간 좌표계 관계는 회전행렬과 위치벡터를 결합한 4×4 동차변환행렬(Homogeneous Transformation)로 표현하며, Denavit-Hartenberg(D-H) 4개 파라미터(링크 길이 a, 링크 비틀림 α, 링크 오프셋 d, 관절각 θ)를 연쇄 곱하여 베이스에서 말단장치까지의 변환을 체계화한다.
- `robot_manipulator_degrees_of_freedom_kinematics_workspace_a04`: 정기구학(Forward Kinematics)은 주어진 관절 변수 벡터(q)로부터 D-H 변환행렬의 연쇄 곱을 통해 말단장치(End-effector)의 위치와 자세를 구하는 문제로, 직렬 매니퓰레이터에서 해가 유일(Unique)하고 계산이 비교적 단순하다.
- `robot_manipulator_degrees_of_freedom_kinematics_workspace_a05`: 역기구학(Inverse Kinematics)은 목표 말단장치 위치·자세로부터 필요한 관절 변수를 구하는 비선형 문제로, 해가 존재하지 않거나 복수 해(Elbow-up/down, Wrist flip 등)가 존재할 수 있으며 해석적(Closed-form, 고속·정확) 또는 수치적(Jacobian 반복법, 범용) 해법과 최적 해 선택 기준이 필요하다.
- `robot_manipulator_degrees_of_freedom_kinematics_workspace_a06`: 야코비안(Jacobian) 행렬 J(q)는 관절 속도와 말단장치 선속도·각속도 사이의 미분 사상(v = J·q̇)을 나타내며, 가상일 원리에 따라 전치행렬 Jᵀ는 말단장치 외력/모멘트와 정적 관절 토크 관계(τ = Jᵀ·F)를 연결한다.
- `robot_manipulator_degrees_of_freedom_kinematics_workspace_a07`: 특이점(Singularity)은 야코비안이 랭크 결손(Rank Deficiency, 6축의 경우 det(J)=0)이 되는 자세로 경계 특이점(완전 신전/접힘), 내부 특이점, 손목 특이점(4·6축 정렬)이 있다. 이 근처에서는 유한한 말단 속도를 내기 위해 관절 속도가 발산하고 자유도 손실·제어 불안정이 발생하므로 경로 회피·감쇠 최소자승법(DLS)으로 대응한다.
- `robot_manipulator_degrees_of_freedom_kinematics_workspace_a08`: 작업공간(Workspace)은 말단장치가 도달 가능한 모든 위치 집합인 도달 가능 작업공간(Reachable Workspace)과 임의의 방향 자세까지 취할 수 있는 자유자세 작업공간(Dexterous Workspace)으로 구분되며, 실제 공정 설계에서는 관절 한계·특이점·지그/주변 설비 충돌 영역을 제외한 유효 작업공간을 산정한다.
- `robot_manipulator_degrees_of_freedom_kinematics_workspace_a09`: 궤적 계획(Trajectory Planning)은 관절공간 보간(특이점 영향 적고 계산 빠름, 곡선 경로)과 직교공간 보간(직선·원호 작업에 필수, 특이점·다중해 관리 필요)으로 나뉘며, 사다리꼴 또는 S-curve(저크 제한) 속도 프로파일로 충격·잔류 진동·구동기 포화를 억제한다.
- `robot_manipulator_degrees_of_freedom_kinematics_workspace_a10`: 현장 성능 평가는 반복정밀도(Repeatability: 동일 조건 재도달 산포)와 절대정밀도(Accuracy: 지령 좌표 대비 실제 오차)를 구분해 기구학 캘리브레이션으로 오차를 보정하고, 산업/협동 로봇 설치 시 ISO 10218 및 ISO/TS 15066에 따른 안전방호·속도/위치 감시·충돌 힘 제한을 적용한다.

## 주요 오개념 경계
- `rob_e001_torque_inverse_jacobian` (fatal, ceiling 12): 정적 말단 힘과 관절 토크의 관계를 τ = Jᵀ·F가 아닌 τ = J⁻¹·F라고 단정한다.
- `rob_e002_ik_always_unique` (major, ceiling 14): 6축 매니퓰레이터 역기구학이 작업공간 내 모든 점에 대해 항상 유일해를 갖는다고 주장한다.
- `rob_e003_singularity_harmless` (major, ceiling 14): 야코비안 특이점에서 자유도 손실이나 관절 속도 발산이 발생하지 않는다고 단정한다.
