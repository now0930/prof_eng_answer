import json
import subprocess
import sys
from pathlib import Path

TOPIC_ID = "magnetostrictive_level_transmitter_principle_ullage"
TITLE_KO = "자기변형식 레벨계(Magnetostrictive Level Measurement) 측정 원리·Ullage·GWR 비교"
SHEET_REL = f"docs/topic_sheets/{TOPIC_ID}.md"
SOURCE_URL = "https://now0930.pe.kr/wordpress/magnetostrictive-level-transmitter-principle-ullage-topic-pack/"


def ensure_topic_pack_initialized(repo_root: Path) -> Path:
    pack_dir = repo_root / "rubrics" / "topic_packs" / TOPIC_ID
    if not pack_dir.exists():
        subprocess.run(
            [
                sys.executable,
                "scripts/topic_pack_workflow_controller.py",
                "add-topic",
                "--topic-id",
                TOPIC_ID,
                "--title",
                TITLE_KO,
                "--sheet",
                SHEET_REL,
                "--question-type",
                "PRINCIPLE_INTERPRETATION",
                "--difficulty",
                "FIELD_APPLICATION",
                "--importance",
                "NORMAL",
            ],
            cwd=repo_root,
            check=True,
        )
    return pack_dir


def build_payloads() -> dict[str, dict]:
    fact_anchor = {
        "schema_version": "topic_pack.fact_anchor.v1",
        "topic_id": TOPIC_ID,
        "title_ko": TITLE_KO,
        "anchors": [
            {
                "anchor_id": "ms_principle_torsional_wave_tof",
                "statement": "자기변형식 레벨계는 Sensing Head, Waveguide, Magnetic Float, 하부 Dampener로 구성되며, Waveguide 전류 펄스(Interrogation Pulse) 자기장과 Float 영구자석 자기장의 비접촉 상호작용으로 Float 위치에서 Torsional Stress Pulse가 발생해 양방향으로 전파되고, 하부는 Dampener가 흡수하며 상부 Sensing Head가 검출한 Time of Flight(Δt)로 위치를 산출한다.",
                "keywords": [
                    "magnetostrictive", "자기변형", "waveguide", "interrogation pulse", "전류 펄스",
                    "magnetic float", "float", "영구자석", "torsional stress pulse", "torsional stress wave",
                    "비틀림 탄성파", "비틀림파", "time of flight", "tof", "sensing head", "dampener", "damper"
                ],
                "core_terms": ["Waveguide", "Interrogation Pulse", "Torsional Stress Pulse", "Dampener", "Time of Flight"],
                "accepted_explanations": [
                    "Interrogation Pulse 자기장과 Float 자석 상호작용으로 Float 위치에서 Torsional Stress Pulse가 생기고 하부는 Dampener가 흡수하며 상부 Sensing Head에서 Time of Flight를 측정한다.",
                    "전통적 반사 Echo가 아니라 Float 위치에서 기계적 파동을 생성하며 Float와 Waveguide는 기계적 연결이 없는 비접촉 결합이다."
                ],
                "rejected_explanations": [
                    "Float가 Waveguide에 기계적으로 연결되어 토크를 직접 전달하는 토크튜브 방식이다."
                ],
                "importance": "must",
                "source_basis": SOURCE_URL,
            },
            {
                "anchor_id": "ms_ullage_level_conversion",
                "statement": "상부 Sensing Head에서 Float까지의 직접 계측 거리는 Ullage(d = v × Δt)이며, 탱크 기준 높이 H 및 설치 영점·프로브 기준 길이·비측정 구간·제조사 보정값과 조합해 액위(L = H − d)로 환산한다.",
                "keywords": [
                    "ullage", "얼리지", "level", "액위", "환산", "기준 높이", "sensing head",
                    "전파 속도", "거리 산출", "영점", "보정"
                ],
                "core_terms": ["Ullage", "d = v × Δt", "L = H − d", "기준 높이"],
                "accepted_explanations": [
                    "상부 Sensing Head에서 Float까지의 Ullage(d = v × Δt)를 산출하고 기준 높이 H와 조합해 액위(L = H − d)로 환산한다.",
                    "Ullage 계측은 상부 Head 기준 펄스와 파동 도달 시간차를 계측하는 구조적 특성에 따른다."
                ],
                "rejected_explanations": [
                    "Ullage 측정은 전자회로를 공정유체로부터 격리하기 위한 것이다."
                ],
                "importance": "must",
                "source_basis": SOURCE_URL,
            },
            {
                "anchor_id": "ms_wave_velocity_and_medium_stability",
                "statement": "금속 Waveguide 내 비틀림파 전파 속도(참고치 약 2,850 m/s)는 전자파보다 크게 느려 동일 시간 오차 Δt에서 거리 환산 오차(Δd = v × Δt)가 작고 시간 간격 계측 및 실효 공간 분해능에 유리하며, 동일 금속 매질을 전파하므로 공정 유체 조성 변화 영향이 작고 교정 안정성이 높다.",
                "keywords": [
                    "2,850", "전파 속도", "파동 속도", "전자파", "공간 분해능", "분해능", "반복성",
                    "정밀도", "교정 안정성", "유체 조성", "타이머", "응답시간"
                ],
                "core_terms": ["2,850 m/s", "거리 오차 Δd = v × Δt", "실효 공간 분해능", "교정 안정성"],
                "accepted_explanations": [
                    "비틀림파 속도가 전자파보다 느려 동일 시간 오차에서 거리 오차가 줄고 실효 공간 분해능과 반복성에 유리하다.",
                    "동일 금속 Waveguide 내부를 전파하므로 공정 유체 조성 변화 영향이 작고 교정 안정성이 확보된다."
                ],
                "rejected_explanations": [
                    "파동 속도가 느리면 타이머 자체의 시간 분해능이 향상된다."
                ],
                "importance": "important",
                "source_basis": SOURCE_URL,
            },
            {
                "anchor_id": "ms_dual_float_interface_and_gwr_comparison",
                "statement": "Float 밀도를 액체 밀도 사이에 맞추거나 Light Float(Total Level)와 Heavy Float(Interface Level)를 함께 쓰면 액-액 계면과 총 액위를 동시에 측정할 수 있으며, 전자기파 반사 및 유전율(εr)·반사·층 조건에 의존하는 GWR이나 음속이 매질 조건에 좌우되는 초음파식과 구별된다.",
                "keywords": [
                    "interface", "계면", "dual float", "light float", "heavy float", "total level",
                    "interface level", "gwr", "guided wave radar", "초음파", "유전율", "εr",
                    "비교", "hart", "fieldbus", "profibus"
                ],
                "core_terms": ["Dual Float", "Total Level / Interface Level", "GWR 비교", "유전율(εr)"],
                "accepted_explanations": [
                    "Light Float와 Heavy Float 조합으로 Total Level과 Interface Level을 동시 측정할 수 있다.",
                    "기계적 비틀림파를 이용하므로 GWR의 전자기파 전파·반사·유전율 조건 및 초음파식의 기체 매질 음속 영향과 비교된다."
                ],
                "rejected_explanations": [
                    "모든 공정 조건에서 자기변형식이 GWR보다 무조건 우수하다고 일반화한다."
                ],
                "importance": "must",
                "source_basis": SOURCE_URL,
            },
            {
                "anchor_id": "ms_mechanical_interference_binding_limit",
                "statement": "작은 Float–Waveguide 간극에서 Suspended Solids, Sludge, Fouling이 축적되면 Float Binding 또는 Sticking이 발생해 액위 추종 불량과 측정 오차를 유발할 수 있으므로, 공정 유체 적합성과 Float 자유 이동·오염 점검 계획을 반영해야 한다.",
                "keywords": [
                    "mechanical interference", "float binding", "binding", "sticking", "고착",
                    "fouling", "sludge", "suspended solids", "부유물", "간극", "한계", "유지관리"
                ],
                "core_terms": ["Mechanical Interference", "Float Binding / Sticking", "Fouling / Sludge"],
                "accepted_explanations": [
                    "Float와 Waveguide 사이의 작은 간극에 Sludge, Fouling, Suspended Solids가 쌓이면 Binding 또는 Sticking으로 추종 불량과 측정 오차가 생긴다.",
                    "고형물·슬러지·점착성 물질 여부와 Float의 자유 이동 및 오염 점검이 필요하다."
                ],
                "rejected_explanations": [
                    "슬러지나 고형물 축적으로 인한 Float 고착은 발생하지 않는다."
                ],
                "importance": "must",
                "source_basis": SOURCE_URL,
            },
        ],
        "revision_notes": ["원서 20.5.4 및 기술사 답안·채점 보완 내용을 반영해 앵커를 갱신함."],
    }

    logic_check = {
        "topic_id": TOPIC_ID,
        "title": TITLE_KO,
        "deterministic_checks": {
            "enabled": False,
            "difficulty_profile": "FIELD_APPLICATION",
            "topic_name": TITLE_KO,
            "topic_aliases": [
                "자기변형식 레벨계",
                "자기변형 레벨 측정기",
                "Magnetostrictive Level Transmitter",
                "Magnetostrictive Level Measurement",
                "Magnetostrictive 레벨 측정기",
                "Magneto Strictive 레벨 측정기",
            ],
            "question_type": "PRINCIPLE_INTERPRETATION",
            "fatal_checks": [],
            "major_checks": [],
            "question_type_checks": [],
            "next_practice_points": [
                "Interrogation Pulse → 자기장 상호작용 → Torsional Stress Pulse → Dampener 흡수/상부 검출 및 Time of Flight",
                "Ullage(d = v × Δt) 및 기준 높이 기반 Level 환산(L = H − d)과 참고 속도(~2,850 m/s)의 거리 오차 감소·교정 안정성",
                "Dual Float(Light/Heavy) Interface 측정, GWR·초음파 비교, Mechanical Interference(Fouling/Sludge → Float Binding/Sticking)",
            ],
            "de_claim_trust": {},
        },
        "llm_profile": {
            "enabled": True,
            "focus": [
                "Sensing Head, Waveguide, Magnetic Float, Dampener 구성과 Interrogation Pulse + 자계 상호작용에 의한 Torsional Stress Pulse 및 Time of Flight",
                "Ullage(d = v × Δt)와 Level(L = H − d) 환산, 느린 파동 속도의 거리 환산 오차 감소와 동일 금속 Waveguide 전파의 교정 안정성",
                "Dual Float Interface 측정, GWR/초음파 비교, Suspended Solids/Sludge/Fouling에 의한 Float Binding/Sticking 한계",
            ],
            "fatal_conditions": [
                {
                    "id": "ms_mechanical_torque_tube_confusion",
                    "description": "명시적 오답 주장: Float가 Waveguide에 기계적으로 연결되어 토크를 전달해야 비틀림파가 발생한다.",
                    "severity": "fatal",
                    "recommended_ceiling": 13,
                },
                {
                    "id": "ms_timer_resolution_misconception",
                    "description": "명시적 오답 주장: 탄성파 속도가 느리기 때문에 타이머 자체의 시간 분해능이 향상된다.",
                    "severity": "fatal",
                    "recommended_ceiling": 13,
                },
            ],
            "safe_conditions": [
                "비접촉 자기 결합과 Torsional Stress Pulse 도달 시간 계측을 구분하고 Dampener·Ullage·Dual Float·Binding 인과를 정확히 연결한다.",
                "오개념을 인용해 교정하는 서술이나 원서에 명시되지 않은 과도한 단정을 피한 서술을 안전하게 취급한다.",
            ],
            "false_positive_cautions": [
                "오개념을 인용한 뒤 교정·부정하는 표현은 오류 주장으로 보지 않는다.",
                "문항에서 요구하지 않은 세부 항목 누락을 fatal로 처리하지 않는다.",
            ],
        },
        "revision_notes": ["원서 20.5.4 기반 구성·Dual Float·GWR 비교·Mechanical Interference 기준 반영"],
    }

    model_answer = {
        "schema_version": "topic_pack.model_answer.v1",
        "topic_id": TOPIC_ID,
        "title_ko": TITLE_KO,
        "question_type": "PRINCIPLE_INTERPRETATION",
        "expected_question_patterns": [
            {
                "pattern": "자기변형식 레벨계의 측정 원리, 특징 및 GWR 방식과 비교한 장점과 한계점을 설명하시오.",
                "required_anchor_ids": [
                    "ms_principle_torsional_wave_tof",
                    "ms_wave_velocity_and_medium_stability",
                    "ms_dual_float_interface_and_gwr_comparison",
                    "ms_mechanical_interference_binding_limit",
                ],
            },
            {
                "pattern": "자기변형식 레벨계의 비틀림 응력 펄스 원리와 Ullage–Level 환산, Interface 측정 및 한계를 설명하시오.",
                "required_anchor_ids": [
                    "ms_principle_torsional_wave_tof",
                    "ms_ullage_level_conversion",
                    "ms_dual_float_interface_and_gwr_comparison",
                    "ms_mechanical_interference_binding_limit",
                ],
            },
        ],
        "recommended_outline": [
            {
                "section": "개요 및 구성",
                "intent": "자기변형식 Float형 Time-of-Flight 원리와 Sensing Head, Waveguide, Magnetic Float, Dampener 구성을 제시한다.",
                "anchor_refs": ["ms_principle_torsional_wave_tof"],
            },
            {
                "section": "측정 원리 및 Ullage–Level 환산",
                "intent": "Interrogation Pulse와 Float 자계 상호작용으로 발생한 Torsional Stress Pulse의 양방향 전파·Dampener 흡수·상부 검출 및 d = v × Δt, L = H − d 환산을 설명한다.",
                "anchor_refs": ["ms_principle_torsional_wave_tof", "ms_ullage_level_conversion"],
            },
            {
                "section": "특징·안정성·Dual Float Interface 및 GWR 비교",
                "intent": "느린 전파 속도(~2,850 m/s 참고)의 거리 오차 감소와 동일 금속 Waveguide 교정 안정성, Light/Heavy Float Interface 측정 및 GWR·초음파 비교를 정리한다.",
                "anchor_refs": ["ms_wave_velocity_and_medium_stability", "ms_dual_float_interface_and_gwr_comparison"],
            },
            {
                "section": "한계 및 유지관리",
                "intent": "Mechanical Interference와 Suspended Solids/Sludge/Fouling으로 인한 Float Binding/Sticking 및 추종 불량·점검 계획을 설명한다.",
                "anchor_refs": ["ms_mechanical_interference_binding_limit"],
            },
        ],
        "high_score_points": [
            "Interrogation Pulse → 자계 상호작용 → Torsional Stress Pulse → 하부 Dampener/상부 Sensing Head Time of Flight → Ullage/Level 인과를 명확히 서술한다.",
            "느린 파동 속도의 거리 환산 오차 감소와 동일 금속 Waveguide 전파에 따른 교정 안정성을 연결한다.",
            "Light/Heavy Dual Float를 통한 Total/Interface Level 측정, GWR 비교, Fouling/Sludge에 따른 Float Binding/Sticking 한계를 구체적으로 제시한다.",
        ],
        "common_missing_points": [
            "하부 Dampener 흡수 및 상부 Sensing Head 검출·Ullage(d = v × Δt) → Level(L = H − d) 환산 과정을 누락한다.",
            "Light Float / Heavy Float를 통한 Total Level 및 Interface Level 동시 측정 원리를 생략한다.",
            "Mechanical Interference(작은 간극, Suspended Solids/Sludge/Fouling → Float Binding/Sticking)를 추종 불량·유지관리와 연결하지 않는다.",
        ],
        "routing_aliases": [
            "자기변형식 레벨계",
            "자기변형 레벨 측정기",
            "Magnetostrictive Level Transmitter",
            "Magnetostrictive Level Measurement",
            "Magnetostrictive 레벨 측정기",
            "Magneto Strictive 레벨 측정기",
        ],
        "routing_field_points": [
            "magnetostrictive waveguide interrogation pulse torsional stress pulse time of flight",
            "magnetostrictive ullage level light float heavy float interface",
            "magnetostrictive gwr comparison mechanical interference float binding fouling sludge",
        ],
        "revision_notes": ["원서 20.5.4 기반 권장 목차 및 고득점/누락 포인트 반영"],
    }

    topic_importance = {
        "schema_version": "topic_pack.topic_importance.v1",
        "topic_id": TOPIC_ID,
        "difficulty": "FIELD_APPLICATION",
        "selection_importance": "NORMAL",
        "question_type": "PRINCIPLE_INTERPRETATION",
        "high_band_unlock_conditions": [
            "Interrogation Pulse, 자계 상호작용, Torsional Stress Pulse, Dampener·상부 검출 및 Time of Flight 원리를 순서대로 설명한다.",
            "Ullage–Level 환산, 느린 파동 속도의 거리 오차 감소/교정 안정성, Dual Float 계면 측정 중 핵심 항목을 정확히 다룬다.",
            "GWR 비교 및 Mechanical Interference(Fouling/Sludge → Float Binding/Sticking) 한계와 유지관리를 연결한다.",
        ],
        "note": "문항 요구 범위에 맞춰 평가하며, 원서에 없는 단정적 주장은 과도한 가점 근거로 쓰지 않는다.",
        "revision_notes": ["원서 20.5.4 기준 고득점 조건 갱신"],
    }

    return {
        "fact_anchor.json": fact_anchor,
        "logic_check.json": logic_check,
        "model_answer.json": model_answer,
        "topic_importance.json": topic_importance,
    }


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    pack_dir = ensure_topic_pack_initialized(repo_root)
    payloads = build_payloads()
    for fname, payload in payloads.items():
        (pack_dir / fname).write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    print(f"Updated topic pack at: {pack_dir}")


if __name__ == "__main__":
    main()