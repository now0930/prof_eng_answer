# Topic Sheet — 양자컴퓨팅 등 신기술의 계측제어 적용·성숙도·한계 평가

## 1. Topic identity

- Topic ID: `emerging_technology_quantum_computing_instrumentation_control_applications_readiness_limits`
- Internal planning reference: `IC-2027-W-5-1` (저장소 내 연결용 표식이며 공식 문제 단위/기출 근거가 아님)
- Topic scope: 계측제어 관점의 신기술 적용성에 관한 학습용 예상 질문
- Question Type: `IMPLEMENTATION_EVALUATION`
- Difficulty: `DESIGN_EVALUATION`
- Selection importance: `HIGH`
- Historical frequency: 근거가 없어 사용하지 않음

## 2. Coverage gap

기존 저장소의 coverage tracker에는 `IC-2027-W-5-1` reference가 연결되어 있다. 이는 저장소의
기획 상태만 나타내며 실제 시험분류나 공식 출제 세부단위라고 해석하지 않는다.

기존 학습 Topic이 AI/ML, Physical AI·robot, Digital Twin, IIoT·Smart Factory, Edge/Cloud,
interoperability, Digital Thread를 다루므로 quantum computing 및 기타 신기술 적용성 질문을
별도 학습 단위로 구성한다. 실제 기출문제나 공식 시험분류라고 주장하지 않는다.

본 Topic은 이 residual scope를 닫기 위해 작성한다.

## 3. Quantum computing의 정의

Quantum computing은 qubit의 양자상태와 quantum operation을 이용하여 특정 계산문제를 처리하는 계산 패러다임이다.

모든 문제를 classical computer보다 빠르게 처리하는 범용 가속기로 정의하면 안 된다.

핵심은 problem structure와 algorithm, hardware, data encoding, output sampling을 포함한 **end-to-end advantage**다.

## 4. Qubit, superposition, measurement

Classical bit는 측정 가능한 0 또는 1을 사용한다.

Qubit는 probability amplitude로 표현되는 quantum state를 가진다.

Superposition은 basis state amplitude가 결합된 상태다.

하지만 measurement는 classical outcome을 반환한다.

따라서 superposition을 “모든 답을 동시에 계산하고 한 번에 읽는 기능”으로 설명하면 안 된다.

## 5. Entanglement와 interference

Entanglement는 복수 qubit 사이의 비고전적 correlation을 제공할 수 있다.

이는 faster-than-light information transfer를 의미하지 않는다.

Interference는 계산경로 amplitude를 강화·상쇄하여 원하는 outcome의 측정확률을 변화시키는 핵심 메커니즘이다.

## 6. Gate-based와 quantum annealing

Gate-based 방식은 initialization → quantum gate sequence → measurement의 circuit model이다.

Quantum annealing은 주로 optimization problem을 energy landscape에 매핑하여 낮은 energy state를 탐색하는 문제특화 접근이다.

두 방식은 동일하지 않다.

계측제어 답안에서는 기술명보다 어떤 workload에 맞는지 설명해야 한다.

## 7. Hybrid quantum-classical architecture

현장 적용은 다음 구조로 보는 것이 적절하다.

`Plant/OT data → classical preprocessing → problem encoding → quantum subproblem → measurement/sampling → classical post-processing/optimization → existing OT decision boundary`

Quantum processor가 sensor-to-actuator control chain 전체를 대체하는 구조가 아니다.

## 8. 계측제어 candidate use case

Candidate use case는 다음처럼 제시할 수 있다.

- 생산·정비·에너지 scheduling
- constrained combinatorial optimization
- parameter/state estimation
- inverse problem
- uncertainty evaluation
- supervisory optimization

다만 candidate라는 사실만으로 quantum advantage를 의미하지 않는다.

동일문제의 classical baseline이 필요하다.

## 9. Input/output overhead

Classical plant data를 quantum state로 encoding하는 state preparation 비용이 존재할 수 있다.

Output도 measurement와 repeated sampling을 거쳐 classical result로 해석한다.

따라서 quantum kernel time만으로 성능을 평가하면 안 된다.

`T_total = T_preprocess + T_encode + T_queue/network + T_quantum + T_shots + T_postprocess`

이 식은 특정 hardware의 고정 수식이 아니라 end-to-end latency decomposition을 위한 개념식이다.

## 10. Noise와 error

실제 quantum hardware는 gate error, readout error, decoherence 등 noise의 영향을 받는다.

Error mitigation은 noisy result의 bias를 줄이는 접근이다.

Quantum error correction은 logical information을 보호하기 위해 추가 physical resource와 correction을 사용하는 별도 개념이다.

두 개념을 동일시하면 안 된다.

Physical qubit count만으로 useful capability를 판단하지 않는다.

## 11. Real-time control boundary

PLC·DCS·SIS는 deterministic I/O, local availability, fail-safe와 lifecycle verification을 담당한다.

Quantum computation은 계산 subproblem의 후보이다.

따라서 hard real-time protection/control loop를 직접 대체한다고 전제하지 않는다.

우선 검토대상은 offline, planning, supervisory optimization처럼 시간여유가 있는 계산이다.

End-to-end latency, jitter, determinism을 실제 control requirement와 비교한다.

## 12. Quantum sensing boundary

Quantum sensing은 quantum state의 민감도를 이용하는 측정기술이다.

Quantum computing은 계산처리 기술이다.

둘은 quantum technology라는 상위 범주에서 관련될 수 있지만 같은 기술이 아니다.

본 Topic은 quantum computing 중심의 emerging-technology application evaluation을 소유한다.

## 13. Readiness와 maturity

다음 세 수준을 구분한다.

1. **Research potential**: 원리·논문·laboratory result가 존재한다.
2. **Pilot readiness**: representative problem에서 repeatability와 integration을 검증할 수 있다.
3. **Production readiness**: scale, supportability, availability, verification, lifecycle operation이 충족된다.

Research result를 production readiness로 직접 승격하면 안 된다.

## 14. Benchmark와 pilot

도입 판단은 다음 순서로 수행한다.

1. Problem bottleneck 정의
2. Classical baseline 확보
3. Quantum/hybrid candidate mapping
4. Representative data/problem으로 PoC
5. Solution quality·runtime·repeatability 비교
6. End-to-end latency·failure handling 검증
7. Pilot acceptance
8. Production integration 여부 결정

Vendor benchmark 하나만으로 ROI를 확정하지 않는다.

## 15. TCO, skills, legacy integration

Company adoption에서는 다음 비용을 포함한다.

- compute/service access
- network/interface
- classical orchestration
- data engineering
- specialist skill
- verification and validation
- support and incident response
- migration
- legacy coexistence
- lifecycle change management

기존 설비를 전면 교체하기보다 가치가 확인된 calculation subproblem부터 단계적으로 연계하는 방법이 현실적일 수 있다.

## 16. Security와 governance

External 또는 hybrid compute를 OT/IT에 연결하면 다음을 평가한다.

- data exposure
- access control
- dependency
- algorithm/result provenance
- change control
- auditability
- fallback path

신기술이라고 기존 보안·변경관리 원칙이 사라지지 않는다.

## 17. 기타 emerging technology 평가프레임

학습 주제의 일반화 범위를 위해 개별 기술명을 무한히 추가하지 않는다.

기타 신기술은 다음 공통 프레임으로 평가한다.

`원리 → 해결문제 → 계측제어 use case → maturity → integration → limitation → verification → TCO`

최신 뉴스, 법령, 표준 edition의 rolling update는 `IC-2027-W-5-2 / DYNAMIC_REVIEW_LANE`으로 분리한다.

## 18. Ownership boundary

본 Topic의 OUT:

- `industrial_ai_machine_learning_anomaly_predictive_maintenance_model_lifecycle`
- `physical_ai_robot_sensor_fusion_digital_twin_autonomous_manufacturing_safety_control`
- `industrial_iot_smart_factory_edge_cloud_interoperability_digital_thread`
- `plc_dcs_scada_remote_io_architecture_redundancy_availability_reliability`
- `sis_sil_safety_software_independence_systematic_failure_verification_validation`
- `IC-2027-W-5-2 / DYNAMIC_REVIEW_LANE`

위 영역은 필요할 때 경계 설명만 하고 세부 지식을 중복 소유하지 않는다.

## 19. 기술사 답안 권장 흐름

1. 신기술과 quantum computing의 위치를 정의한다.
2. Qubit·superposition·measurement·interference 원리를 간결히 설명한다.
3. Gate/annealing과 hybrid architecture를 설명한다.
4. 계측제어 use case를 problem-fit과 classical baseline으로 선정한다.
5. Encoding·sampling·noise·latency·determinism 한계를 설명한다.
6. Readiness와 pilot acceptance를 제시한다.
7. TCO·skills·legacy·governance를 회사 적용조건으로 제시한다.
8. 기타 emerging technology에도 같은 평가프레임을 확장한다.

### 문항 패턴별 평가 경계

위 8단계 흐름은 종합 학습 outline이며, 매 답안이 8개 단계를 모두 서술해야 한다는
요건이 아니다. 필수 내용은 `model_answer.json`의 각 질문에 직접 연결된
`required_anchor_ids`로 한정한다. 특히 다음 범위를 지킨다.

| 패턴 | 요구되는 중심 지식 | 이 패턴에서 요구하지 않는 예시 |
|---|---|---|
| 1 원리·적용 한계 | qubit, superposition/interference, measurement, 적용 경계 | gate/annealing 비교, security·TCO 상세 |
| 2 산업 적용 고려 | problem-fit, hybrid, latency, pilot, TCO | quantum sensing 및 noise/error 이론 상세 |
| 3 Gate/annealing 비교 | 두 계산모델, workload fit, optimization 후보 | PLC/DCS architecture, 보안·운영비 상세 |
| 4 최적화 성능검증 | encoding/sampling, baseline, 검증·수용기준 | sensing 비교, hard real-time controller 상세 |
| 5 PLC/DCS 실시간 대체 | offline/supervisory 역할, latency/determinism, controller 경계 | gate/annealing 비교, pilot TCO |
| 6 noise/error 적용성 | noise/decoherence, mitigation/correction, scale/readiness | sensing, 보안·TCO 상세 |
| 7 sensing 비교 | 계산과 측정의 목적·기능 구분 | optimization, gate model, pilot economics |
| 8 신기술 도입평가 | problem fit, readiness, baseline, pilot, TCO, framework | quantum physics 심화, sensing 세부 |
| 9 데이터·통신·보안·운영 | encoding/sampling, latency, security/governance, integration | gate/annealing, sensing, noise 이론 상세 |
| 10 연구/production readiness | maturity, baseline, pilot, TCO/legacy, 단계적 도입 | sensing·gate 비교 |

`high_score_points`, `common_missing_points`, importance unlock 문구의 패턴 번호가
적용범위를 정한다. 해당 패턴 외의 누락은 답안에서 별도 요구하지 않는 한 감점 근거가
아니다. Anchor 27개 전체를 학습 목차에서 연결해 둔 사실도 모든 항목을 모든 문항의
필수요건으로 만들지 않는다. Fatal boundary 역시 실제로 제시한 오개념 주장에 적용하며,
미언급만으로 fatal 판정을 하지 않는다.

IC-2027-W-5-2 최신 동향/법령 분리는 static 채점 점수 항목이 아니라 source ownership 및
갱신 경계다.

## 20. Coverage gate

이 Topic source를 생성했다고 `IC-2027-W-5-1`을 즉시 `COVERED`로 승격하지 않는다.

Focused validation, release/classification registration, generated rebuild, full validation 및 ChatGPT semantic re-audit를 모두 통과한 뒤 coverage를 다시 판정한다.

<!-- BEGIN CANONICAL_FACT_ANCHORS_SYNC (auto-generated by scripts/sync_topic_sheets.py; do not edit manually) -->
## Canonical Fact Anchors Snapshot (`rubrics/topic_packs/emerging_technology_quantum_computing_instrumentation_control_applications_readiness_limits/fact_anchor.json`)

- **topic_id**: `emerging_technology_quantum_computing_instrumentation_control_applications_readiness_limits`
- **title_ko**: 양자컴퓨팅 등 신기술의 계측제어 적용·성숙도·한계 평가
- **question_type**: `IMPLEMENTATION_EVALUATION` | **difficulty**: `DESIGN_EVALUATION` | **anchors**: `27`

- `etc_quantum_computing_definition` (`must`): 양자컴퓨팅은 qubit의 양자상태와 quantum operation을 이용해 특정 계산문제를 처리하는 계산 패러다임이며 모든 문제를 보편적으로 더 빠르게 푸는 범용 가속기가 아니다.
- `etc_qubit_vs_classical_bit` (`must`): Classical bit는 측정 가능한 0 또는 1 상태를 사용하지만 qubit는 복소확률진폭으로 표현되는 양자상태를 가지며 측정 결과는 고전적 outcome으로 얻어진다.
- `etc_superposition_role` (`must`): Superposition은 여러 basis state의 amplitude가 결합된 양자상태 표현이며 계산상 유용성은 이후 gate와 interference가 원하는 outcome의 확률을 증폭하도록 구성될 때 나타난다.
- `etc_measurement_readout` (`must`): Quantum measurement는 상태를 고전적 결과로 투영하므로 일반적으로 반복 실행과 sampling을 통해 결과 분포를 추정하며 내부 amplitude 전체를 한 번에 직접 읽을 수 없다.
- `etc_entanglement_role` (`important`): Entanglement는 복수 qubit 사이에 고전적 독립변수로 분해하기 어려운 상관구조를 만들 수 있지만 정보의 초광속 전달을 허용하는 수단은 아니다.
- `etc_interference_role` (`important`): Quantum interference는 계산경로의 amplitude가 강화 또는 상쇄되도록 설계해 원하는 결과의 측정확률을 변화시키는 핵심 메커니즘이다.
- `etc_gate_model` (`important`): Gate-based quantum computing은 초기화된 qubit에 quantum gate sequence를 적용하고 측정하는 회로모델로서 범용 알고리즘 표현을 지향한다.
- `etc_annealing_boundary` (`important`): Quantum annealing은 주로 최적화 문제를 energy landscape의 낮은 상태 탐색으로 매핑하는 접근이며 gate-based quantum computing과 동일한 하드웨어·알고리즘 모델이 아니다.
- `etc_hybrid_quantum_classical` (`must`): 산업 적용에서는 문제 전처리·데이터관리·최적화 outer loop·검증을 classical system이 담당하고 quantum processor가 일부 subproblem을 처리하는 hybrid quantum-classical 구조가 현실적인 평가 단위가 될 수 있다.
- `etc_problem_fit_first` (`must`): 양자컴퓨팅 도입은 기술 자체가 아니라 계산문제의 구조와 bottleneck을 먼저 정의하고 classical baseline 대비 개선 가능성이 있는 subproblem인지 판별하는 problem-fit 절차에서 시작해야 한다.
- `etc_optimization_candidate` (`important`): 공정·생산·에너지·정비 계획의 조합최적화나 제한조건 최적화는 quantum 또는 quantum-inspired 접근을 검토할 수 있는 후보지만 실제 우위는 problem encoding, scale, hardware, algorithm, classical solver baseline으로 검증해야 한다.
- `etc_estimation_candidate` (`important`): Parameter estimation·state estimation·inverse problem·uncertainty evaluation과 같은 계산집약적 분석도 연구·실증 후보가 될 수 있으나 plant data 구조와 알고리즘 적합성, 정확도, 계산시간을 classical method와 비교해야 한다.
- `etc_offline_supervisory_boundary` (`must`): 현재 산업 계측제어 관점에서 quantum computation의 후보역할은 hard real-time protection loop보다 offline·planning·supervisory optimization과 같은 시간여유가 있는 계산에 우선 배치해 검토하는 것이 합리적이다.
- `etc_data_encoding_bottleneck` (`must`): Classical plant data를 quantum state로 encoding하는 비용과 구조는 전체 이득을 제한할 수 있으므로 input preparation을 계산복잡도와 interface 설계에 포함해야 한다.
- `etc_output_sampling_bottleneck` (`must`): Quantum processor의 결과는 measurement와 sampling을 거쳐 고전적 값으로 해석되므로 필요한 confidence와 shot 수, 후처리 비용을 end-to-end latency와 정확도 평가에 포함해야 한다.
- `etc_noise_decoherence` (`must`): 실제 quantum hardware는 gate·readout error, decoherence 등 noise 영향을 받으므로 circuit depth와 fidelity, 반복성, error mitigation 또는 correction 요구가 적용성에 직접 영향을 준다.
- `etc_error_mitigation_correction_boundary` (`important`): Error mitigation은 noisy result의 bias를 줄이는 기법군이고 quantum error correction은 logical information을 보호하기 위해 redundancy와 correction을 사용하는 별도 개념이므로 서로 동일시하면 안 된다.
- `etc_scale_quality_tradeoff` (`important`): 물리 qubit 수만으로 산업 적용성을 판단할 수 없으며 connectivity, gate/readout quality, usable circuit depth, logical resource overhead와 workload 적합성을 함께 봐야 한다.
- `etc_latency_determinism` (`must`): 제어 적용성 평가에서는 quantum execution time뿐 아니라 queue, network, state preparation, repeated shots, classical optimization loop를 포함한 end-to-end latency와 jitter·determinism 요구를 비교해야 한다.
- `etc_plc_dcs_boundary` (`must`): PLC·DCS·SIS는 deterministic I/O, local availability, fail-safe와 lifecycle 검증을 담당하므로 quantum computing Topic은 이 실시간 제어플랫폼의 일반 기능을 재소유하지 않고 계산가속 후보와 integration boundary를 다룬다.
- `etc_quantum_sensing_boundary` (`must`): Quantum sensing은 quantum state의 민감도를 이용하는 측정기술 영역이고 quantum computing은 계산처리 영역이므로 관련 신기술이라는 공통점이 있어도 동일 기술로 취급하지 않는다.
- `etc_readiness_maturity` (`must`): 신기술 성숙도 평가는 demonstrated capability, repeatability, scale, integration, supportability를 기준으로 현재 사용가능성·pilot 가능성·연구단계 가능성을 구분해야 하며 미래 잠재력을 현재 production readiness로 간주하면 안 된다.
- `etc_classical_baseline_benchmark` (`must`): Quantum approach의 가치판단은 동일 문제·동일 품질기준에서 검증된 classical solver 또는 existing control-analysis workflow와 accuracy, runtime, resource, robustness를 비교해야 한다.
- `etc_pilot_verification` (`must`): 현장 도입 전에는 representative dataset과 problem instance로 PoC/pilot을 수행하고 solution quality, repeatability, latency, failure handling, interface recovery를 acceptance criterion으로 검증해야 한다.
- `etc_tco_skills_integration` (`must`): 도입성 평가에는 compute access 비용뿐 아니라 network/interface, classical orchestration, data engineering, specialist skill, verification, support, migration과 legacy coexistence를 포함한 lifecycle TCO를 반영해야 한다.
- `etc_security_governance` (`important`): 신기술을 OT/IT 환경에 연결할 때는 data exposure, external compute dependency, access control, model/algorithm provenance, change control과 auditability를 architecture risk로 평가해야 한다.
- `etc_emerging_technology_framework` (`must`): 양자컴퓨팅 외 기타 emerging technology도 기술명 나열이 아니라 원리·해결문제·계측제어 use case·성숙도·integration·한계·검증·TCO 프레임으로 평가해야 하며 최신 뉴스·법령의 rolling update는 IC-2027-W-5-2로 분리한다.
<!-- END CANONICAL_FACT_ANCHORS_SYNC -->
