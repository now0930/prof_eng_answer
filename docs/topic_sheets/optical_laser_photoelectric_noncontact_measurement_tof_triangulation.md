# 광전·레이저 비접촉 측정의 검출원리, ToF·삼각측량 알고리즘 및 오차·선정

## 1. Topic metadata

- `topic_id`: `optical_laser_photoelectric_noncontact_measurement_tof_triangulation`
- `classification_basis`: 내부 Topic Pack 지식·문항 분류
- `official_exam_mapping`: 미확인; 공식 출제기준 또는 기출문항으로 간주하지 않음
- `question_type`: `PRINCIPLE_INTERPRETATION`
- `difficulty`: `FIELD_APPLICATION`
- `selection_importance`: `NORMAL`
- `historical_frequency_used`: `false`
- `semantic_execution`: `LLM_ONLY`
- `deterministic_checks.enabled`: `false`
- `candidate_extraction.rules`: `[]`

## 2. Coverage purpose

이 Topic은 광학식 비접촉 측정과 광센서·레이저 기반 원리·알고리즘을 하나의 내부 학습·출제 후보 단위로 구성한다.
공식 출제기준 매핑이나 출제 이력은 확인되지 않았으며, 초음파·레이더 팩과의 구분은 내부 지식 소유권을 위한 것이다.

## 3. Scope boundary

### 3.1 In scope

- 광전식 센서의 광전변환
- 투과형, 미러반사형, 확산반사형
- Optical Direct ToF
- Optical Indirect ToF
- Laser triangulation
- PSD, CCD, CMOS 기반 spot 위치 검출
- 반사율, 표면각, 색상, 투명체, 고광택 대상
- 주변광, speckle, alignment, occlusion, saturation, multipath
- calibration, accuracy, resolution, repeatability
- 현장 선정 trade-off

### 3.2 Out of scope / handoff

- 초음파 음속과 온도보상 → `ultrasonic_sensor_time_of_flight_distance_level_temperature_compensation_reflection_error`
- Radar FMCW/Pulse와 유전율·허위에코 → `radar_level_gauge_fmcw_pulse_distance_level_dielectric_constant_false_echo_installation_error`
- 일반 센서 분류 전체 → 관련 sensor Topic
- 광통신 네트워크 → communication Topic

## 4. Required principle chain

### 4.1 Photoelectric detection

광원 → 대상/광로 → 수광소자 → 광전변환 → 증폭·필터링 → threshold/continuous processing → 존재·상태 판정

투과형은 발광기와 수광기가 분리되고, 미러반사형은 반사판을 사용하며, 확산반사형은 대상의 반사광을 직접 이용한다.
수광세기는 거리 외에도 반사율·색상·표면각·오염·배경에 좌우되므로 단순 intensity를 범용 절대거리로 해석하지 않는다.

### 4.2 Direct ToF

반사형 Direct ToF의 기본 사슬은 다음과 같다.

광 펄스 송신 → 대상 반사 → 수신 timestamp → 왕복시간 `Δt` → 거리 계산

`d = c·Δt/2`

여기서 `c`는 광의 전파속도이고, `/2`는 송신과 귀환의 왕복경로 때문이다.

### 4.3 Indirect ToF

변조광을 사용하면 송신신호와 수신신호의 위상지연으로 왕복 전파지연을 추정할 수 있다.
단일 변조주파수의 대표 관계는 다음 형태다.

`d = c·φ/(4πf_m)`

위상은 `2π` 주기로 반복되므로 phase wrapping과 비모호 거리 한계가 있다.
다중주파수, coding 또는 추가 추정으로 모호성을 완화할 수 있다.

### 4.4 Laser triangulation

레이저 투사광과 수광광학계 사이에 알려진 baseline과 기하를 구성한다.
대상 깊이가 변하면 반사 spot의 영상위치가 PSD·CCD·CMOS에서 이동한다.
검출기 좌표를 장치별 calibration model에 넣어 거리 또는 변위로 환산한다.

Laser triangulation은 **ToF가 아니다**.
실제 거리변환은 baseline, angle, focal length, detector position과 조립오차의 보정에 의존한다.

## 5. Error and field application chain

1. 반사율·색상·파장 → 수광량/SNR 변화
2. 고광택·거울면 → 정반사 방향 이탈
3. 투명·반투명 대상 → 표면/내부/후면 반사 혼합
4. 주변광 → noise floor, saturation margin 악화
5. laser speckle → centroid/intensity 변동
6. alignment/FOV/occlusion → 기하학적 설치오차
7. timing jitter/pulse width/threshold → ToF 거리불확도
8. saturation/low SNR → 거리·위치 estimator 왜곡
9. multipath/mixed pixel → 실제 표면과 다른 거리 추정
10. temperature/contamination/mechanical drift → calibration 변화

## 6. Performance terms

- Accuracy: 기준값과 측정값의 근접성
- Resolution: 구분 가능한 최소 변화
- Repeatability: 동일조건 반복측정의 산포

세 용어를 서로 동일한 값으로 사용하지 않는다.

## 7. Selection logic

광전식 존재검출, optical ToF, laser triangulation은 다음 조건으로 비교한다.

- 측정목적: presence / distance / displacement
- 측정범위
- 요구 분해능과 정확도
- 응답속도
- 대상 반사율·색상·투명도·광택
- 주변광과 오염
- 설치공간과 occlusion
- 안전 요구
- 비용과 유지관리

하나의 방식이 모든 대상과 범위에서 자동으로 최적이라고 주장하지 않는다.

## 8. Required Fact Anchors

총 `27`개 Anchor를 `fact_anchor.json`의 정본으로 사용한다.

1. `optical_noncontact_measurement_chain` — 광학식 비접촉 측정은 광원 또는 레이저의 방사, 대상과의 상호작용, 수광소자의 광전변환, 신호처리 및 거리·위치·존재 판정의 측정사슬로 구성된다.
2. `photoelectric_conversion_principle` — 광전식 센서는 입사광을 포토다이오드·포토트랜지스터 등의 수광소자가 전기신호로 변환하고, 증폭·필터링·임계값 또는 연속량 처리로 대상 상태를 판정한다.
3. `photoelectric_through_beam_mode` — 투과형 광전센서는 발광기와 수광기를 서로 마주보게 배치하고 대상이 광로를 차단할 때 수광량 변화로 존재를 검출하므로 긴 검출거리와 높은 광학 여유를 얻기 쉽다.
4. `photoelectric_retroreflective_mode` — 미러반사형 광전센서는 발광·수광부와 반사판을 같은 쪽에 두고 반사판으로 왕복하는 광을 대상이 차단하거나 변화시키는 방식이며, 편광 기능은 반사체와 대상의 오검출을 줄이는 데 사용할 수 있다.
5. `photoelectric_diffuse_reflective_mode` — 확산반사형 광전센서는 센서에서 방사한 광이 대상 표면에서 산란되어 되돌아오는 수광량을 이용하므로 대상의 반사율·색상·표면각도와 배경의 영향을 더 크게 받을 수 있다.
6. `photoelectric_intensity_boundary` — 확산반사형 광전센서의 수광량은 표면 색·매끄러움에 따라 달라질 수 있으며, distance-setting 방식의 spot 위치 판정과 구분한다.
7. `optical_direct_tof_round_trip` — 반사형 광학 Direct ToF는 광 펄스를 방사한 시점과 대상에서 반사되어 돌아온 광의 수신시점 사이의 왕복 비행시간을 계측한다.
8. `optical_direct_tof_distance_equation` — 같은 센서 위치에서 방사·수광하는 반사형 Direct ToF의 이상적 거리관계는 d=c·Δt/2이며, c는 광의 전파속도이고 2는 송신과 반사의 왕복경로를 보정한다.
9. `optical_indirect_tof_phase_principle` — Indirect ToF는 변조된 광의 송신신호와 수신신호 사이 위상지연을 측정해 왕복 전파지연을 추정하며, 단일 변조주파수의 대표식은 d=c·φ/(4πf_m) 형태로 표현할 수 있다.
10. `optical_itof_phase_ambiguity` — 단일 변조주파수 iToF에서 측정 위상은 2π 주기로 반복되어 위상 래핑과 비모호 거리 한계가 생긴다. 다중 변조주파수 측정은 phase-unwrapping으로 비모호 거리를 확장하는 데 사용할 수 있으나 실제 범위와 성능은 구현에 좌우된다.
11. `laser_triangulation_principle` — 레이저 삼각측량은 투사광과 수광광학계 사이에 알려진 기하학적 기준선과 각도를 두고, 대상에서 반사된 레이저 spot의 영상 위치 변화로 대상의 거리 또는 변위를 계산한다.
12. `laser_triangulation_detector_coordinate` — 삼각측량 센서에서는 대상 깊이가 바뀌면 렌즈를 거친 반사 spot이 PSD·CCD·CMOS 등의 검출기에서 이동하며, 검출기 좌표가 보정된 기하모델을 통해 거리·변위로 변환된다.
13. `laser_triangulation_calibration` — 거리와 detector spot 좌표의 관계는 기준선·초점거리·삼각측량각 등 장치 기하 및 해당 광학계의 보정 mapping에 종속된다.
14. `triangulation_range_resolution_tradeoff` — 이상적인 active triangulation에서 d≫f이면 d≈f·b/u이고, 검출기 spot 좌표 불확도 δu에 따른 거리 불확도는 δd≈d²·δu/(f·b)이다. 같은 거리와 δu에서 기선거리·초점거리가 커지면 불확도가 작아지고, 거리가 커지면 불확도가 거리의 제곱에 비례해 커진다. 이는 기하 모델이며 제품 성능 보증값이 아니다.
15. `surface_reflectivity_color_effect` — 수광 aperture가 고정된 Direct ToF에서 표적까지의 거리와 표적 색상·방향·표면 매끄러움은 수광 광량과 반환 펄스 진폭에 영향을 줄 수 있다. 이는 해당 구성의 신호 영향이며 모든 광학 센서의 SNR·불확도 보편식은 아니다.
16. `specular_transparent_surface_error` — Mitsubishi MH11은 diffuse/specular 반사에 다른 설치기하와 mode를 사용하며 specular 설치에서 송·수광 빔을 대상에 대해 대칭 배치한다. 투명체의 front/rear 등 다중 반사면은 surface reference 설정으로 선택하며 잘못 지정하면 올바른 값이 표시되지 않을 수 있다. ToF camera에서도 투명체의 굴절률로 인한 광전파 변화가 깊이측정을 왜곡할 수 있다. 각 현상은 해당 모달리티·구성의 조건부 사례다.
17. `ambient_light_filtering` — Hamamatsu Direct ToF 예에서는 송신파장 λ₀ 중심의 band-pass filter로 배경광을 줄인다. 특정 수광 구성의 예이며 모든 optical sensor의 필수방식은 아니다.
18. `laser_speckle_effect` — 레이저의 높은 공간적 결맞음성은 거친 표면에서 speckle 패턴을 만들 수 있고, 이는 spot centroid나 수광세기의 변동을 유발하여 삼각측량·영상기반 측정의 반복도에 영향을 줄 수 있다.
19. `alignment_occlusion_geometry` — Active triangulation에서 투사광 경로가 막히면 shadowing, 표적 반사광 경로가 수광부에 막히면 occultation이 측정을 막을 수 있다. baseline을 줄여 occultation을 줄일 수 있지만 거리 불확도는 증가하는 trade-off가 있다.
20. `tof_timing_jitter_resolution` — Direct ToF의 이상적 왕복거리 모델에서 시간 불확도 δt는 거리 불확도 δd≈c·δt/(2n)로 전파된다. Hamamatsu의 펄스 검출 사례는 detector jitter, rise-time 변화, 전기잡음과 threshold crossing을 시간변동 원인으로 든다.
21. `detector_saturation_dynamic_range` — 수광 기반 광학 거리측정은 수광 부족으로 노이즈·반복도가 나빠지거나 포화로 거리값을 얻지 못할 수 있다. MH11의 sampling·방출량 조정과 ToF 카메라의 진폭-노이즈·포화 관계는 특정 장치·구성의 사례이며, 조정은 모델 설명서와 실제 표적·설정에 따른다.
22. `multipath_mixed_pixel_error` — AMCW ToF range camera의 한 수광 pixel에 direct return과 다른 경로의 global/multiple return이 함께 도달하면 위상·거리 추정이 왜곡될 수 있다. 넓은 조명 아래 투명체의 여러 지점 반사가 한 pixel에 들어가는 documented case도 있으나, 발생 여부·크기·방향은 장면과 센서에 종속된다.
23. `calibration_reference_traceability` — 레이저 삼각측량 센서의 보정·성능확인은 모델별 절차와 실제 대상 표면·설치조건을 고려한다. 제조사 자료는 표면특성·센서 기울기·측정 중 온도변화를 편차 요인으로 든다. 재교정 주기는 적용 정확도·기기 안정성·환경·규제 요구로 정하며 광학 센서 공통의 고정 주기는 없다.
24. `accuracy_resolution_repeatability_boundary` — VIM에서 resolution은 측정량의 최소 변화 중 지시값에 감지 가능한 변화를 일으키는 크기, repeatability는 반복성 조건에서의 precision, accuracy는 측정값과 참값의 일치도다. Accuracy는 수치량으로 직접 표현되지 않으며 세 개념을 혼용하면 안 된다.
25. `wavelength_material_selection` — 광전식 센서에서 대상의 반사·흡수 응답은 파장·색상에 따라 달라지고 수광부 감도도 파장에 따라 다르다. 적색의 조준 편의, 일부 색 구분에 쓰이는 청색, 적외선의 효율·거리 이점, 1450 nm의 수분 검출 등 제조사별 응용이 다르므로 모든 대상에 우수한 단일 파장은 없다.
26. `optical_method_selection_tradeoff` — 광전식 존재검출, Direct/Indirect ToF 거리측정, 레이저 삼각측량은 요구범위·분해능·응답속도·표면재질·주변광·설치공간·안전·비용에 따라 선정하며 하나의 방식이 모든 거리와 대상에서 최적일 수 없다.
27. `optical_vs_ultrasonic_tof_comparison` — 반사형 Direct optical ToF는 `d=ct/(2n)`, 초음파 pulse-echo는 `d=c_s t/2`로 왕복시간에서 편도 거리를 구한다. 두 방식은 각각 매질 내 광속과 음속을 사용하고 반환 신호가 광반사와 음향 에코로 다르다. 탱크 ullage 기체 경로에서는 음속이 기체 조성·온도·증기압에 의존한다. 본 Anchor는 식과 물리량의 비교에 한정하고 초음파 상세 설계·보상은 초음파 Topic 소유 범위다.

## 9. Fatal Wrong Claims

총 `14`개 Fatal contract를 사용한다.

1. `optical_fatal_all_photoelectric_are_distance` — 모든 광전식 센서는 수광량만으로 절대거리를 직접 측정한다.
   - Correction: 투과형·미러반사형·확산반사형은 주로 존재검출에 사용되며, 절대거리 산출에는 별도의 ToF·삼각측량 등 거리 알고리즘이 필요하다.
2. `optical_fatal_tof_no_round_trip_half` — 반사형 Direct ToF의 거리는 d=c·Δt로 계산하며 2로 나눌 필요가 없다.
   - Correction: 같은 위치에서 송수광하는 반사형 왕복 ToF는 송신과 귀환 경로를 포함하므로 d=c·Δt/2가 기본 관계다.
3. `optical_fatal_tof_sound_speed` — 레이저 ToF는 공기 중 음속을 사용해 거리를 계산한다.
   - Correction: 광학 ToF는 광의 전파지연을 사용하며 기본 거리식에는 광속 c가 들어간다.
4. `optical_fatal_itof_unlimited_unique_phase` — Indirect ToF의 단일 위상값은 거리 제한 없이 항상 유일한 절대거리를 준다.
   - Correction: 위상은 2π 주기로 반복되므로 단일 변조주파수에는 비모호 거리 한계가 있다.
5. `optical_fatal_triangulation_is_tof` — 레이저 삼각측량은 송신 펄스가 돌아오는 비행시간을 측정하는 방식이다.
   - Correction: 삼각측량은 기준선과 투사·수광 기하 및 검출기 spot 위치를 이용하는 기하학적 거리·변위 측정이다.
6. `optical_fatal_triangulation_no_calibration` — 레이저 삼각측량은 센서 구조와 무관한 하나의 범용식만 쓰므로 기하보정이 필요 없다.
   - Correction: 실제 삼각측량 변환은 기준선, 투사각, 렌즈, 검출기 위치 및 조립오차를 포함한 장치별 보정에 의존한다.
7. `optical_fatal_intensity_equals_distance` — 확산반사형에서 수광세기는 거리만의 함수이므로 수광세기만 알면 재질과 무관하게 절대거리를 얻는다.
   - Correction: 수광세기는 거리 외에도 반사율, 색상, 각도, 오염, 광학계와 배경의 영향을 받으므로 단독으로 범용 절대거리로 해석할 수 없다.
8. `optical_fatal_surface_independent` — 레이저 센서는 거울면·투명체·검은색 대상에서도 표면특성과 무관하게 항상 같은 정확도를 낸다.
   - Correction: 정반사, 투과, 흡수, 다중반사와 낮은 SNR 때문에 표면특성에 따라 검출여유와 오차가 달라질 수 있다.
9. `optical_fatal_ambient_light_no_effect` — 능동광을 쓰는 광학센서는 주변광의 영향을 전혀 받지 않는다.
   - Correction: 주변광은 수광부 잡음과 포화 여유에 영향을 주며 필터, 동기검파, 게이팅, 차광 등의 대책이 필요하다.
10. `optical_fatal_resolution_equals_accuracy` — 센서의 분해능 수치가 곧 절대 정확도와 동일하다.
   - Correction: 분해능, 반복도, 정확도는 서로 다른 성능지표이며 각각 별도로 평가해야 한다.
11. `optical_fatal_tof_timing_error_negligible` — 빛의 속도가 매우 빠르므로 ToF의 시간분해능과 지터는 거리오차에 영향을 주지 않는다.
   - Correction: ToF는 매우 작은 시간차를 거리로 환산하므로 timing resolution, jitter, threshold와 pulse width가 거리 불확도에 직접 영향을 준다.
12. `optical_fatal_no_multipath` — 광학 ToF는 항상 단일 반사경로만 측정하므로 다중경로 오차가 발생하지 않는다.
   - Correction: 복수 반사경로가 동시에 수광되면 multipath 또는 mixed-pixel 오차로 잘못된 거리 추정이 발생할 수 있다.
13. `optical_fatal_noncontact_no_calibration` — 광학식은 비접촉이므로 설치 후 zero·scale·기하 교정이나 오염 점검이 필요 없다.
   - Correction: 비접촉 방식도 광학기하, 기준거리, 렌즈오염, 온도·기구 drift를 확인하는 교정과 점검이 필요하다.
14. `optical_fatal_laser_always_best` — 레이저 방식은 측정범위·재질·주변광·안전·비용과 관계없이 모든 비접촉 계측에서 항상 최적이다.
   - Correction: 광전식, ToF, 삼각측량은 범위·분해능·속도·표면·환경·안전·비용의 trade-off로 선정해야 한다.

## 10. Routing aliases

- `광학식 비접촉 측정`
- `광학 비접촉 센서`
- `광전식 센서`
- `photoelectric sensor`
- `laser noncontact measurement`
- `레이저 비접촉 측정`
- `optical time of flight`
- `optical ToF sensor`
- `laser ToF sensor`
- `Direct ToF`
- `Indirect ToF`
- `iToF distance measurement`
- `레이저 삼각측량`
- `laser triangulation sensor`
- `triangulation displacement sensor`
- `광학 거리 센서`
- `비접촉 거리 측정`
- `광센서 측정원리`

## 11. Routing field points

- 투과형·미러반사형·확산반사형 광전센서의 검출원리
- 광전 검출과 절대거리 측정 알고리즘의 경계
- 반사형 Direct ToF의 왕복 비행시간과 d=c·Δt/2
- Indirect ToF의 위상지연과 비모호 거리
- 레이저 삼각측량의 기준선·투사각·spot 위치
- PSD·CCD·CMOS 검출기 좌표와 거리·변위 변환
- 삼각측량 장치별 기하보정
- 대상 반사율·색상·재질·파장의 영향
- 거울면·투명체의 정반사·투과·다중반사
- 주변광 필터링·동기검파·시간게이팅
- laser speckle과 centroid 변동
- 정렬·시야각·occlusion·설치거리
- ToF timing resolution·jitter·pulse width
- 수광기 saturation·dynamic range·SNR
- multipath·mixed-pixel 거리 오차
- zero·scale·linearity·기하 calibration
- accuracy·resolution·repeatability 구분
- 범위·분해능·속도·표면·환경·안전·비용에 따른 방식 선정

## 12. Expected question patterns

1. 광학식 또는 레이저 비접촉 측정의 원리와 특징을 설명하시오.
   - intent: 광학 비접촉 측정의 전체 측정사슬과 주요 방식의 차이를 설명한다.
   - required anchors: optical_noncontact_measurement_chain, photoelectric_conversion_principle, optical_direct_tof_round_trip, laser_triangulation_principle, optical_method_selection_tradeoff
2. 광전식 센서의 투과형, 미러반사형, 확산반사형을 비교하시오.
   - intent: 세 광전 검출방식의 광로와 대상·배경 의존성을 비교한다.
   - required anchors: photoelectric_conversion_principle, photoelectric_through_beam_mode, photoelectric_retroreflective_mode, photoelectric_diffuse_reflective_mode, photoelectric_intensity_boundary
3. 레이저 ToF 거리측정 원리와 거리식을 설명하시오.
   - intent: Direct ToF의 왕복시간과 거리식을 설명한다.
   - required anchors: optical_direct_tof_round_trip, optical_direct_tof_distance_equation, tof_timing_jitter_resolution, detector_saturation_dynamic_range
4. Direct ToF와 Indirect ToF를 비교하고 iToF의 거리 모호성을 설명하시오.
   - intent: 펄스 시간계측과 위상기반 추정을 구분하고 위상래핑 한계를 설명한다.
   - required anchors: optical_direct_tof_round_trip, optical_direct_tof_distance_equation, optical_indirect_tof_phase_principle, optical_itof_phase_ambiguity
5. 레이저 삼각측량 센서의 측정원리와 보정방법을 설명하시오.
   - intent: 삼각측량 기하와 검출기 spot 위치, 장치 보정을 설명한다.
   - required anchors: laser_triangulation_principle, laser_triangulation_detector_coordinate, laser_triangulation_calibration, triangulation_range_resolution_tradeoff
6. 광학 비접촉 측정의 오차요인과 대책을 설명하시오.
   - intent: 표면·주변광·speckle·정렬·SNR·다중경로 오차와 대책을 연결한다.
   - required anchors: surface_reflectivity_color_effect, specular_transparent_surface_error, ambient_light_filtering, laser_speckle_effect, alignment_occlusion_geometry, detector_saturation_dynamic_range, multipath_mixed_pixel_error
7. 광학 ToF의 측정 정확도에 영향을 주는 요소를 설명하시오.
   - intent: timing, threshold, SNR, multipath와 calibration을 거리 불확도로 연결한다.
   - required anchors: tof_timing_jitter_resolution, detector_saturation_dynamic_range, multipath_mixed_pixel_error, calibration_reference_traceability, accuracy_resolution_repeatability_boundary
8. 투명체나 고광택 대상에서 레이저 측정 오류가 발생하는 원인과 대책을 설명하시오.
   - intent: 정반사·투과·다중반사·SNR과 설치 및 신호처리 대책을 설명한다.
   - required anchors: surface_reflectivity_color_effect, specular_transparent_surface_error, ambient_light_filtering, alignment_occlusion_geometry, detector_saturation_dynamic_range
9. 광학 비접촉 센서의 선정기준을 제시하시오.
   - intent: 측정목적, range, resolution, speed, target surface, ambient, safety, cost로 방식을 선정한다.
   - required anchors: photoelectric_intensity_boundary, triangulation_range_resolution_tradeoff, surface_reflectivity_color_effect, wavelength_material_selection, accuracy_resolution_repeatability_boundary, optical_method_selection_tradeoff
10. 비접촉 거리측정에서 초음파 방식과 달리 광학·레이저 방식에서 고려할 핵심 원리를 설명하시오.
   - intent: 광속 기반 ToF, 광학 반사특성, 삼각측량 기하와 광학 고유 오차를 설명한다.
   - required anchors: optical_direct_tof_distance_equation, laser_triangulation_principle, surface_reflectivity_color_effect, laser_speckle_effect, tof_timing_jitter_resolution, optical_vs_ultrasonic_tof_comparison

## 13. Semantic review requirements

- Photoelectric detection과 absolute distance algorithm을 구분한다.
- Direct ToF와 iToF를 구분한다.
- 반사형 Direct ToF에서 `d=c·Δt/2`를 유지한다.
- iToF phase ambiguity를 누락하지 않는다.
- Laser triangulation을 ToF로 설명하지 않는다.
- 삼각측량의 장치별 geometry calibration을 인정한다.
- surface/ambient/speckle/occlusion/SNR/multipath 오차를 원인과 대책으로 연결한다.
- Accuracy, resolution, repeatability를 구분한다.
- Historical frequency는 근거가 없어 사용하지 않는다.

## 14. Lane boundary

이 STEP 1에서는 다음 파일만 생성한다.

1. Topic Sheet
2. README.md
3. fact_anchor.json
4. logic_check.json
5. model_answer.json
6. topic_importance.json

다음은 수정하지 않는다.

- `rubrics/generated/**`
- 공용 classification/release 정책
- production Python
- 다른 Topic Pack
- docs/exam_scope 공용 문서
- focused regression test는 STEP 2에서 별도 작성한다.

<!-- BEGIN CANONICAL_FACT_ANCHORS_SYNC (auto-generated by scripts/sync_topic_sheets.py; do not edit manually) -->
## Canonical Fact Anchors Snapshot (`rubrics/topic_packs/optical_laser_photoelectric_noncontact_measurement_tof_triangulation/fact_anchor.json`)

- **topic_id**: `optical_laser_photoelectric_noncontact_measurement_tof_triangulation`
- **title_ko**: 광전·레이저 비접촉 측정의 검출원리, ToF·삼각측량 알고리즘 및 오차·선정
- **question_type**: `PRINCIPLE_INTERPRETATION` | **difficulty**: `FIELD_APPLICATION` | **anchors**: `27`

- `optical_noncontact_measurement_chain` (`must`): 광학식 비접촉 측정은 광원 또는 레이저의 방사, 대상과의 상호작용, 수광소자의 광전변환, 신호처리 및 거리·위치·존재 판정의 측정사슬로 구성된다.
- `photoelectric_conversion_principle` (`must`): 광전식 센서는 입사광을 포토다이오드·포토트랜지스터 등의 수광소자가 전기신호로 변환하고, 증폭·필터링·임계값 또는 연속량 처리로 대상 상태를 판정한다.
- `photoelectric_through_beam_mode` (`important`): 투과형 광전센서는 발광기와 수광기를 서로 마주보게 배치하고 대상이 광로를 차단할 때 수광량 변화로 존재를 검출하므로 긴 검출거리와 높은 광학 여유를 얻기 쉽다.
- `photoelectric_retroreflective_mode` (`important`): 미러반사형 광전센서는 발광·수광부와 반사판을 같은 쪽에 두고 반사판으로 왕복하는 광을 대상이 차단하거나 변화시키는 방식이며, 편광 기능은 반사체와 대상의 오검출을 줄이는 데 사용할 수 있다.
- `photoelectric_diffuse_reflective_mode` (`must`): 확산반사형 광전센서는 센서에서 방사한 광이 대상 표면에서 산란되어 되돌아오는 수광량을 이용하므로 대상의 반사율·색상·표면각도와 배경의 영향을 더 크게 받을 수 있다.
- `photoelectric_intensity_boundary` (`must`): 확산반사형 광전센서의 수광량 기반 검출에서는 대상 표면의 색과 매끄러움에 따라 반사광량, 동작 안정성과 sensing distance가 달라질 수 있으므로, 수광량만으로 장치 독립적인 절대거리를 정할 수 없다. 별도의 distance-setting 센서는 반사 spot 위치 또는 분할 수광소자 간 광량 차를 이용할 수 있어 두 방식을 구분한다.
- `optical_direct_tof_round_trip` (`must`): 반사형 광학 Direct ToF는 광 펄스를 방사한 시점과 대상에서 반사되어 돌아온 광의 수신시점 사이의 왕복 비행시간을 계측한다.
- `optical_direct_tof_distance_equation` (`must`): 같은 센서 위치에서 방사·수광하는 반사형 Direct ToF의 이상적 거리관계는 d=c·Δt/2이며, c는 광의 전파속도이고 2는 송신과 반사의 왕복경로를 보정한다.
- `optical_indirect_tof_phase_principle` (`must`): Indirect ToF는 변조된 광의 송신신호와 수신신호 사이 위상지연을 측정해 왕복 전파지연을 추정하며, 단일 변조주파수의 대표식은 d=c·φ/(4πf_m) 형태로 표현할 수 있다.
- `optical_itof_phase_ambiguity` (`must`): 단일 변조주파수 iToF에서 측정 위상은 2π 주기로 반복되어 위상 래핑과 비모호 거리 한계가 생긴다. 다중 변조주파수 측정은 phase-unwrapping을 통해 비모호 거리를 확장하는 데 사용할 수 있으나, 실제 범위와 성능은 구현에 좌우된다.
- `laser_triangulation_principle` (`must`): 레이저 삼각측량은 투사광과 수광광학계 사이에 알려진 기하학적 기준선과 각도를 두고, 대상에서 반사된 레이저 spot의 영상 위치 변화로 대상의 거리 또는 변위를 계산한다.
- `laser_triangulation_detector_coordinate` (`must`): 삼각측량 센서에서는 대상 깊이가 바뀌면 렌즈를 거친 반사 spot이 PSD·CCD·CMOS 등의 검출기에서 이동하며, 검출기 좌표가 보정된 기하모델을 통해 거리·변위로 변환된다.
- `laser_triangulation_calibration` (`must`): 레이저 삼각측량은 대상 거리와 검출기상의 spot 위치를 해당 센서의 기준선, 초점거리, 삼각측량각 및 검출기 위치 등 광학기하로 연결한다. 실제 광학계의 parameter tolerance와 aberration 때문에 거리변환은 설계값을 적용하거나 기준거리 측정값으로 보정할 수 있으며, mapping과 계수는 장치 구성에 종속된다.
- `triangulation_range_resolution_tradeoff` (`important`): 이상적인 active triangulation에서 d가 초점거리 f보다 충분히 클 때 거리 d는 d≈f·b/u로 나타낼 수 있다(b: 기선거리, u: 검출기상의 spot 좌표). spot 좌표 불확도 δu에 의한 거리 불확도는 근사적으로 δd≈d²·δu/(f·b)이므로, 같은 거리와 검출기 불확도에서는 기선거리 또는 초점거리가 커질수록 거리 불확도가 작아지고, 거리가 멀어질수록 불확도가 거리의 제곱에 비례해 커진다. 이는 해당 기하 모델의 관계이며 제품의 성능 보증값은 아니다.
- `surface_reflectivity_color_effect` (`must`): 수광 aperture가 고정된 Direct ToF 구성에서 표적까지의 거리와 표적의 색상·방향·표면 매끄러움은 되돌아와 수광되는 광량에 영향을 줄 수 있으므로, 같은 거리에서도 반환 펄스의 진폭이 달라질 수 있다. 이 근거는 해당 Direct ToF 구성의 수광 신호 영향이며 모든 광학 센서의 SNR이나 측정불확도에 대한 보편 정량식은 아니다.
- `specular_transparent_surface_error` (`must`): 미쓰비시 MH11 레이저 변위센서에서는 diffuse/specular 반사 측정에 서로 다른 설치기하와 mode를 사용하며, specular 설치는 송·수광 빔을 대상에 대해 대칭 배치한다. 투명체 측정은 전면·후면 등 여러 반사면 중 기준면을 선택하는 기능을 가지며, 잘못된 surface reference에서는 올바른 값이 표시되지 않을 수 있다. 별도로 ToF camera에서는 투명체 굴절률 때문에 매질 내 광속이 달라져 깊이측정이 왜곡될 수 있다. 이들은 해당 문서화된 구성·모달리티의 사례이며 모든 광학센서의 공통 오차를 뜻하지 않는다.
- `ambient_light_filtering` (`must`): Hamamatsu가 제시한 Direct ToF 수광 구성에서는 송신 파장 λ₀에 중심을 둔 band-pass filter를 사용해 수광부에 들어오는 배경광을 줄인다. 이는 해당 Direct ToF 구성의 필터 예이며, 모든 광학 센서가 같은 필터나 억제기법을 사용해야 한다는 뜻은 아니다.
- `laser_speckle_effect` (`important`): 레이저의 높은 공간적 결맞음성은 거친 표면에서 speckle 패턴을 만들 수 있고, 이는 spot centroid나 수광세기의 변동을 유발하여 삼각측량·영상기반 측정의 반복도에 영향을 줄 수 있다.
- `alignment_occlusion_geometry` (`must`): Active triangulation에서는 투사광이 표적에 도달하는 선과 표적에서 반사된 빛이 수광부에 도달하는 선을 모두 확보해야 한다. 물체 형상이나 설치기하가 투사광 경로를 막으면 shadowing, 반사광 경로를 막으면 occultation이 발생해 해당 지점의 거리측정이 불가능할 수 있다. baseline을 줄이면 occultation을 줄일 수 있지만 거리 불확도는 커지는 trade-off가 있다.
- `tof_timing_jitter_resolution` (`must`): Direct ToF에서 거리 불확도는 시간측정 불확도 δt에 대해 근사적으로 δd≈c·δt/(2n)이다. Hamamatsu가 설명한 펄스 검출 사례에서는 detector jitter, pulse rise-time variation, electrical noise 및 threshold crossing이 측정시간의 변동 원인이 된다. 따라서 빛의 전파속도가 빠르다는 사실만으로 높은 거리정확도가 보장되지는 않으며, 이 관계는 해당 왕복시간 측정모델에 한정된다.
- `detector_saturation_dynamic_range` (`must`): 수광 기반 광학 거리측정에서 수광량이 부족하면 측정 노이즈·반복도가 악화될 수 있고, 수광부가 포화되면 유효한 거리값을 얻지 못할 수 있다. Mitsubishi MH11은 특정 조건에서 sampling cycle에 따른 수광 부족 또는 정반사 포화를 경고하며 방출량·sampling 설정 조정을 안내하고, ToF 카메라 연구는 수광 진폭에 따른 깊이 노이즈와 센서 포화를 보고한다. 보정 방법은 센서·표적·측정 설정에 따라야 한다.
- `multipath_mixed_pixel_error` (`important`): AMCW ToF range camera에서 한 receiving pixel이 direct return과 다른 경로의 global/multiple returns를 함께 받으면 위상·거리 추정에 multipath distortion이 생길 수 있다. 특히 넓은 조명 아래 투명체의 여러 장면점에서 온 반사가 한 pixel에 들어오는 경우 잘못된 depth map을 만들 수 있다. 이는 해당 ToF camera와 장면의 조건부 오차이며 모든 광학 ToF 센서나 모든 표면에서 같은 크기·방향으로 발생한다고 일반화하지 않는다.
- `calibration_reference_traceability` (`must`): 레이저 삼각측량 센서의 보정·성능확인은 모델별 절차와 실제 대상 표면·설치조건을 고려해 수행한다. 제조사 자료는 표면특성, 센서 기울기와 측정 중 온도변화를 편차 요인으로 제시하며, 재교정 주기는 요구 정확도·기기 안정성·환경 및 규제 조건에 따라 정하고 모든 광학 센서에 공통인 고정 주기로 일반화하지 않는다.
- `accuracy_resolution_repeatability_boundary` (`must`): VIM에서 분해능은 측정량의 최소 변화 중 지시값에 감지 가능한 변화를 일으키는 크기이고, 반복도는 반복성 조건에서의 측정정밀도이며, 정확도는 측정값과 참값의 일치도이다. 정확도는 수치량으로 직접 표현되지 않으며 precision·repeatability와 같은 개념이 아니므로 세 지표를 혼용해서는 안 된다.
- `wavelength_material_selection` (`important`): 광전식 센서에서 대상의 반사·흡수 응답은 조사 파장과 대상 색상에 따라 달라지고, 수광소자의 감도도 파장에 따라 다르다. 제조사 자료는 가시 적색광의 정렬 편의, 일부 재질·색 구분에 대한 청색광, 적외선의 효율·검출거리 이점, 물 흡수대인 1450 nm를 이용한 수분 검출 등 서로 다른 용도를 제시하므로 모든 대상에 우수한 단일 파장은 없다.
- `optical_method_selection_tradeoff` (`must`): 광전식 존재검출, Direct/Indirect ToF 거리측정, 레이저 삼각측량은 요구범위·분해능·응답속도·표면재질·주변광·설치공간·안전·비용에 따라 선정하며 하나의 방식이 모든 거리와 대상에서 최적일 수 없다.
- `optical_vs_ultrasonic_tof_comparison` (`important`): 반사형 Direct optical ToF는 왕복 광 비행시간 t와 매질 굴절률 n으로 d=ct/(2n)을 계산하고, 초음파 pulse-echo는 왕복 음향시간 t와 음속 c_s로 d=c_s·t/2를 계산한다. 따라서 두 방식 모두 왕복시간에서 편도거리를 얻지만 전파속도와 반환 신호(광반사/음향 에코)가 다르다. 탱크 ullage의 기체 경로에서는 음속이 기체 종류·온도·증기압의 영향을 받는다. 이는 비교 개요이며 초음파 보상·설치·에코 진단의 상세는 초음파 Topic 소유 범위다.
<!-- END CANONICAL_FACT_ANCHORS_SYNC -->
