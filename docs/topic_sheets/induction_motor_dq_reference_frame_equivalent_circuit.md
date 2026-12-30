# 유도전동기의 d-q 좌표변환과 회전좌표계 등가회로

- **topic_id**: `induction_motor_dq_reference_frame_equivalent_circuit`
- **question_type**: `PRINCIPLE_INTERPRETATION`
- **difficulty**: `FIELD_APPLICATION`
- **anchor_count**: `5`
- **source**: repaired 2026-12-31 (removed WirelessHART copy-paste contamination)

## 요약
유도전동기 3상→d-q 좌표변환, 회전행렬 미분 항등식, 속도기전력 결합항, 자속/토크 축 분리 및 전자기 토크식·벡터제어 원리를 다룬다.

## 핵심 Fact Anchors
- `induction_motor_dq_reference_frame_equivalent_circuit_a01`: d-q 좌표변환(Clarke αβ 변환 + Park 회전 변환)은 시간과 위치에 따라 상호 인덕턴스가 계속 변하는 유도전동기 3상 교류 방정식을 직교 2축(d, q) 좌표계로 변환하여 시불변(Time-invariant) 직류량처럼 해석하고 고속 벡터제어를 구현하기 위해 사용한다.
- `induction_motor_dq_reference_frame_equivalent_circuit_a02`: 회전변환 행렬 T와 역행렬 T⁻¹의 항등식 T·T⁻¹ = I를 시간 미분하면 (dT/dt)·T⁻¹ + T·(dT⁻¹/dt) = 0이므로 T·(dT⁻¹/dt) = −(dT/dt)·T⁻¹ 관계가 성립하며, 이 관계로부터 자속 미분항 변환 시 발생하는 회전 교차항(속도기전력 항)의 정확한 부호가 결정된다.
- `induction_motor_dq_reference_frame_equivalent_circuit_a03`: 임의 각속도 ω로 회전하는 d-q 좌표계의 유도전동기 전압방정식은 저항 전압강하와 자속 시간미분항 외에 고정자 −ω·λ_q, +ω·λ_d 및 회전자 −(ω−ω_r)·λ_qr, +(ω−ω_r)·λ_dr와 같은 속도기전력(Speed EMF) 교차 결합항을 포함한다.
- `induction_motor_dq_reference_frame_equivalent_circuit_a04`: 회전자 자속 기준 좌표계(FOC: Rotor Field-Oriented Control)에서 회전자 자속 벡터를 d축에 정렬하면 λ_qr = 0, λ_dr = λ_r이 되어 d축 전류(i_ds)는 자속 생성 성분, q축 전류(i_qs)는 토크 생성 성분으로 분리(Decoupling)되어 직류 전동기와 유사한 독립 제어가 가능하다.
- `induction_motor_dq_reference_frame_equivalent_circuit_a05`: 전력 불변/진폭 불변 변환 규약에 따라 전자기 토크는 진폭 불변 기준 T_e = (3/2)·p·(λ_ds·i_qs − λ_qs·i_ds)로 표현되며(p는 극쌍수 P/2, 전력 불변은 계수 3/2 없음), λ_qr = 0 조건에서 T_e = (3/2)·p·(L_m/L_r)·λ_r·i_qs로 일정한 회전자 자속(λ_r) 하에 q축 전류(i_qs)에 선형 비례해 고정밀 토크·속도 제어가 이루어진다.

## 주요 오개념 경계
- `imdq_e001_no_speed_emf` (fatal, ceiling 12): 회전좌표계 전압방정식에서 속도기전력(ω·λ) 교차 결합항이 항상 0이라고 단정한다.
- `imdq_e002_loss_vanishes` (major, ceiling 14): d-q 좌표변환을 하면 유도전동기의 실제 물리적 동손·철손이 0으로 사라진다고 주장한다.
