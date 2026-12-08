# orifice_dp_flowmeter_principle_system_accuracy_field_application

## 개요
- 제목: 오리피스 차압식 유량계의 기본원리·계측시스템 구성·측정 정확도 영향요인 및 현장 적용
- 문항 유형: `PRINCIPLE_INTERPRETATION` / 난이도: `FIELD_APPLICATION` / 중요도: `HIGH`
- 주 출처:
  - ISO 5167-1:2022 / ISO 5167-2:2022 (*Measurement of fluid flow by means of pressure differential devices — Orifice plates*)
  - ASME MFC-3M (*Measurement of Fluid Flow in Pipes Using Orifice, Nozzle, and Venturi*)
  - Tony R. Kuphaldt, *Lessons in Industrial Instrumentation*, "Differential Pressure Flow Measurement"
  - IEC 61511-1 (SIF verification & proof-test boundary)

## 소유 범위 및 기존 Topic 경계
- 본 Topic Pack은 오리피스 차압식 유량계 단독 문항의 **① 연속방정식·베르누이 원리·vena contracta·$\Delta P \propto Q^2$ 및 제곱근 연산**, **② 오리피스판·상/하류 압력 탭·도압관·차압전송기·신호처리기/DCS 계측시스템 구성**, **③ 유체 밀도·점도·온도·압력 변화 및 보정**, **④ 상류 교란·$\beta$비 및 표준(ISO 5167 등) 기반 직관부 길이·동심도/방향/모서리/압력 탭 확인**, **⑤ 저유량 차압 급감(유량 1/2 → 차압 1/4)·SNR·영점 오차·turndown 검토**, **⑥ 도압관 막힘·누설·기포·응축액·동결 방지 및 영점 확인**, **⑦ 무작위·계통 오차 구분 및 교정 주기 단축만으로 SIL/SIF 입증 불가 경계**를 평가한다.
- 다수 유량계 방식(차압식·층류식·터빈·와류·전자기·초음파·코리올리스·열식) 비교·선정 및 도압관 막힘 진단 보류(`scope_unresolved`)는 `flow_measurement_meter_principles_velocity_selection` 소유 범위를 유지한다.
- 차압식 액위 측정(wet/dry leg, 밀도 보상)은 `differential_pressure_level_measurement_density_compensation_wet_leg_dry_leg_remote_seal_error`, 계장 튜빙/도압관 시공·압력시험 코드는 `instrumentation_installation_wiring_impulse_tubing_inspection_codes`, SIF PFDavg/PFH·Proof Test 설계 자체는 `final_control_element_sil_sis_esd_valve_partial_stroke_test` 및 `sil_target_determination_risk_reduction_and_lifecycle` 소유 범위를 유지한다.
