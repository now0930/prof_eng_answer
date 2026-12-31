"""Extracted pure Phase 3 fact-anchor and connection evaluation helpers from grading_agents."""

from __future__ import annotations

import json
from pathlib import Path

from grading.scoring.question_type_feedback_pipeline import (
    _phase9_question_type_id,
)


def _phase3_extract_question_text(raw_text):
    import re

    text = raw_text or ""

    if "답안:" in text:
        before = text.split("답안:", 1)[0]
    else:
        before = text

    if "문제:" in before:
        return before.split("문제:", 1)[1].strip()

    # Current Telegram sessions store the question before the first Markdown
    # section heading and the answer from that heading onward.
    heading = re.search(
        r"(?m)^##\s+",
        before,
    )

    if heading and heading.start() > 0:
        return before[: heading.start()].strip()

    return before.strip()


def _phase3_extract_answer_text(raw_text):
    import re

    text = raw_text or ""

    if "답안:" in text:
        return text.split("답안:", 1)[1].strip()

    heading = re.search(
        r"(?m)^##\s+",
        text,
    )

    if heading and heading.start() > 0:
        return text[heading.start() :].strip()

    return text.strip()


def _phase3_contains_any(text, terms):
    text = text or ""
    return any(t in text for t in terms if t)


def _phase3_find_terms(text, terms):
    text = text or ""
    found = []
    for t in terms:
        if t and t in text and t not in found:
            found.append(t)
    return found


def _phase3_load_fact_anchor_bank(
    subject_rubric=None,
    force_generated=False,
):
    """Load a merged Fact Bank according to RUBRIC_BANK_MODE.

    Generated Topic Packs override legacy topics with the same topic_id while
    untouched legacy topics remain available.
    """
    import json
    import os
    from pathlib import Path

    root = Path(__file__).resolve().parents[2]

    def read_bank(path):
        try:
            if path.exists():
                value = json.loads(
                    path.read_text(encoding="utf-8")
                )

                if isinstance(value, dict):
                    return value
        except Exception:
            return None

        return None

    configured_paths = []

    if isinstance(subject_rubric, dict):
        configured = subject_rubric.get(
            "fact_anchor_bank"
        )

        if configured:
            configured_path = Path(configured)

            if not configured_path.is_absolute():
                configured_path = (
                    root / configured_path
                )

            configured_paths.append(
                configured_path
            )

    configured_paths.extend(
        [
            root
            / "rubrics"
            / "fact_anchors"
            / "industrial_instrumentation_control.json",
            Path(
                "rubrics/fact_anchors/"
                "industrial_instrumentation_control.json"
            ),
        ]
    )

    legacy_bank = None

    for path in configured_paths:
        legacy_bank = read_bank(path)

        if legacy_bank is not None:
            break

    if legacy_bank is None:
        legacy_bank = {
            "version": "legacy_fact_bank_missing",
            "topics": [],
        }

    mode = (
        os.getenv(
            "RUBRIC_BANK_MODE",
            "legacy",
        )
        .strip()
        .lower()
    )

    if mode != "generated" and not force_generated:
        return legacy_bank

    generated_bank = read_bank(
        root
        / "rubrics"
        / "generated"
        / "fact_anchors.generated.json"
    )

    if generated_bank is None:
        return legacy_bank

    merged_topics = {}

    for topic in legacy_bank.get("topics") or []:
        if not isinstance(topic, dict):
            continue

        topic_id = str(
            topic.get("topic_id")
            or ""
        ).strip()

        if topic_id:
            merged_topics[topic_id] = topic

    for topic in generated_bank.get("topics") or []:
        if not isinstance(topic, dict):
            continue

        topic_id = str(
            topic.get("topic_id")
            or ""
        ).strip()

        if topic_id:
            merged_topics[topic_id] = topic

    result = dict(generated_bank)
    result["topics"] = list(
        merged_topics.values()
    )
    result["legacy_topic_count"] = len(
        legacy_bank.get("topics") or []
    )
    result["generated_topic_count"] = len(
        generated_bank.get("topics") or []
    )
    result["runtime_status"] = (
        "generated_topics_override_legacy"
    )

    return result


def _phase3_norm_text_for_anchor(text):
    return (text or "").lower().replace(" ", "").replace("_", "").replace("-", "")


def _phase3_anchor_term_matches(text, terms):
    raw = text or ""
    norm = _phase3_norm_text_for_anchor(raw)

    hits = []
    for term in terms or []:
        if not term:
            continue
        t_raw = str(term)
        t_norm = _phase3_norm_text_for_anchor(t_raw)

        if t_raw in raw or t_raw.lower() in raw.lower() or t_norm in norm:
            hits.append(t_raw)

    return hits


def _phase3_priority_value(value):
    """
    Fact Anchor topic priority를 정렬용 숫자로 변환한다.

    subject_rubric의 priority는 과거에는 숫자였지만,
    현재 profile에서는 "high" / "medium" / "low" 문자열일 수 있다.
    이 값은 anchor 후보 정렬의 tie-breaker로만 사용되므로
    실패시키지 않고 보수적으로 숫자화한다.
    """
    if value is None:
        return 0.0

    if isinstance(value, bool):
        return 1.0 if value else 0.0

    if isinstance(value, (int, float)):
        return float(value)

    text = str(value).strip().lower()

    label_map = {
        "critical": 4.0,
        "very_high": 4.0,
        "very-high": 4.0,
        "highest": 4.0,
        "high": 3.0,
        "medium": 2.0,
        "mid": 2.0,
        "normal": 2.0,
        "low": 1.0,
        "none": 0.0,
    }

    if text in label_map:
        return label_map[text]

    try:
        return float(text)
    except (TypeError, ValueError):
        return 0.0


def _phase3_load_question_only_routing_contract(session_dir):
    # Consume only the already-computed question-only Topic Router v2 result.
    # This helper never routes, scores, or inspects the student answer.
    try:
        contract_path = Path(session_dir) / "semantic_router_shadow.json"
        if not contract_path.exists():
            return None

        payload = json.loads(contract_path.read_text(encoding="utf-8"))
        if not isinstance(payload, dict):
            return None

        mode = str(payload.get("routing_mode") or "").strip().upper()
        if mode not in {"SINGLE_TOPIC", "MULTI_TOPIC"}:
            return None

        raw_ids = payload.get("primary_topic_ids")
        if not isinstance(raw_ids, list):
            return None

        topic_ids = []
        for value in raw_ids:
            if not isinstance(value, str):
                continue
            topic_id = value.strip()
            if topic_id and topic_id not in topic_ids:
                topic_ids.append(topic_id)

        if mode == "SINGLE_TOPIC" and len(topic_ids) != 1:
            return None
        if mode == "MULTI_TOPIC" and len(topic_ids) < 2:
            return None

        return {
            "routing_mode": mode,
            "primary_topic_ids": topic_ids,
            "source": "semantic_router_shadow.json",
            "routing_effect": "consume_existing_question_only_result",
        }
    except Exception:
        return None


def _phase3_select_fact_anchors_from_bank(
    question_text,
    answer_text,
    subject_rubric=None,
    routing_contract=None,
):
    force_generated_bank = (
        isinstance(routing_contract, dict)
        and str(
            routing_contract.get("routing_mode") or ""
        ).strip().upper() in {"SINGLE_TOPIC", "MULTI_TOPIC"}
        and isinstance(
            routing_contract.get("primary_topic_ids"),
            list,
        )
        and bool(routing_contract.get("primary_topic_ids"))
    )
    bank = _phase3_load_fact_anchor_bank(
        subject_rubric,
        force_generated=force_generated_bank,
    )
    topics = bank.get("topics", [])
    force_routed_topic = False
    routed_mode = None
    routed_topic_ids = []

    if isinstance(routing_contract, dict):
        routed_mode = str(
            routing_contract.get("routing_mode") or ""
        ).strip().upper()

        raw_routed_ids = routing_contract.get("primary_topic_ids")
        if isinstance(raw_routed_ids, list):
            for value in raw_routed_ids:
                if not isinstance(value, str):
                    continue
                topic_id = value.strip()
                if topic_id and topic_id not in routed_topic_ids:
                    routed_topic_ids.append(topic_id)

    if (
        routed_mode in {"SINGLE_TOPIC", "MULTI_TOPIC"}
        and routed_topic_ids
    ):
        topic_by_id = {
            str(topic.get("topic_id") or "").strip(): topic
            for topic in topics
            if isinstance(topic, dict)
            and str(topic.get("topic_id") or "").strip()
        }

        missing_topic_ids = [
            topic_id
            for topic_id in routed_topic_ids
            if topic_id not in topic_by_id
        ]
        if missing_topic_ids:
            return {
                "topic_id": routed_topic_ids[0],
                "topic_ids": list(routed_topic_ids),
                "topic_name": "",
                "routing_mode": routed_mode,
                "routing_source": "question_only_routed_topic_set",
                "status": "routed_topic_missing",
                "missing_topic_ids": missing_topic_ids,
                "anchors": [],
            }

        if routed_mode == "MULTI_TOPIC":
            merged_anchors = []
            topic_names = []

            for topic_id in routed_topic_ids:
                one = _phase3_select_fact_anchors_from_bank(
                    question_text,
                    answer_text,
                    subject_rubric,
                    routing_contract={
                        "routing_mode": "SINGLE_TOPIC",
                        "primary_topic_ids": [topic_id],
                        "source": "semantic_router_shadow.json",
                    },
                )
                if not isinstance(one, dict):
                    return {
                        "topic_id": routed_topic_ids[0],
                        "topic_ids": list(routed_topic_ids),
                        "topic_name": "",
                        "routing_mode": routed_mode,
                        "routing_source": "question_only_routed_topic_set",
                        "status": "routed_topic_unresolved",
                        "missing_topic_ids": [topic_id],
                        "anchors": [],
                    }

                one_anchors = one.get("anchors")
                if not isinstance(one_anchors, list):
                    one_anchors = []
                merged_anchors.extend(one_anchors)

                topic_name = str(one.get("topic_name") or "").strip()
                if topic_name and topic_name not in topic_names:
                    topic_names.append(topic_name)

            return {
                "topic_id": routed_topic_ids[0],
                "topic_ids": list(routed_topic_ids),
                "topic_name": " + ".join(topic_names),
                "routing_mode": routed_mode,
                "routing_source": "question_only_routed_topic_set",
                "status": "ok",
                "anchors": merged_anchors,
            }

        topics = [topic_by_id[routed_topic_ids[0]]]
        force_routed_topic = True

    question = question_text or ""
    answer = answer_text or ""

    scored = []

    def term_weight(term, base, maximum):
        length = len(str(term or "").strip())
        return base + min(length, maximum)

    for topic in topics:
        if not isinstance(topic, dict):
            continue

        triggers = topic.get("triggers", [])
        aliases = topic.get("aliases", [])

        question_trigger_hits = (
            _phase3_anchor_term_matches(
                question,
                triggers,
            )
        )
        question_alias_hits = (
            _phase3_anchor_term_matches(
                question,
                aliases,
            )
        )
        answer_trigger_hits = (
            _phase3_anchor_term_matches(
                answer,
                triggers,
            )
        )
        answer_alias_hits = (
            _phase3_anchor_term_matches(
                answer,
                aliases,
            )
        )

        if (not force_routed_topic) and (not question_trigger_hits and (not question_alias_hits) and (not answer_trigger_hits)):
            continue

        score = 0.0

        score += sum(
            term_weight(hit, 30, 20)
            for hit in question_trigger_hits
        )
        score += sum(
            term_weight(hit, 12, 15)
            for hit in question_alias_hits
        )
        score += sum(
            term_weight(hit, 3, 8)
            for hit in answer_trigger_hits
        )
        score += sum(
            term_weight(hit, 1, 5)
            for hit in answer_alias_hits
        )
        score += (
            _phase3_priority_value(
                topic.get("priority", 0)
            )
            / 100.0
        )

        scored.append(
            {
                "score": score,
                "topic": topic,
                "question_trigger_hits": (
                    question_trigger_hits
                ),
                "question_alias_hits": (
                    question_alias_hits
                ),
                "answer_trigger_hits": (
                    answer_trigger_hits
                ),
                "answer_alias_hits": (
                    answer_alias_hits
                ),
            }
        )

    if not scored:
        return None

    scored.sort(
        key=lambda item: item["score"],
        reverse=True,
    )

    selected = scored[0]
    topic = selected["topic"]

    anchors = []

    from grading.evidence.fact_anchor_scoring_exclusions import excluded_from_scoring

    for source_anchor in (
        topic.get("anchors")
        or []
    ):
        if not isinstance(source_anchor, dict):
            continue
        if excluded_from_scoring(
            topic_id=str(topic.get("topic_id") or "").strip(),
            anchor_id=str(source_anchor.get("anchor_id") or source_anchor.get("id") or "").strip(),
        ):
            continue

        anchor = dict(source_anchor)
        anchor["topic_id"] = topic.get(
            "topic_id"
        )
        anchor["topic_name"] = (
            topic.get("name")
            or topic.get("title_ko")
            or topic.get("topic_label")
        )
        anchors.append(anchor)

    return {
        "topic_id": topic.get("topic_id"),
        "topic_name": (
            topic.get("name")
            or topic.get("title_ko")
            or topic.get("topic_label")
        ),
        "source": "fact_anchor_bank",
        "score": selected["score"],
        "trigger_hits": (
            selected["question_trigger_hits"]
            + selected["answer_trigger_hits"]
        ),
        "alias_hits": (
            selected["question_alias_hits"]
            + selected["answer_alias_hits"]
        ),
        "question_trigger_hits": (
            selected["question_trigger_hits"]
        ),
        "answer_trigger_hits": (
            selected["answer_trigger_hits"]
        ),
        "anchors": anchors,
    }


def _phase3_select_fact_anchors(question_text, answer_text, subject_rubric=None):
    q = question_text or ""
    a = answer_text or ""
    combined = q + "\n" + a

    bank_selected = _phase3_select_fact_anchors_from_bank(q, a, subject_rubric)
    if bank_selected:
        return bank_selected["anchors"]


    # Cv_VALVE_FLOW_COEFFICIENT_ANCHORS
    # Cv(Valve Flow Coefficient, 밸브 유량계수) 문제 전용 Fact Anchor
    combined_lower = combined.lower()
    if (
        "cv" in combined_lower
        or "c_v" in combined_lower
        or "유량계수" in combined
        or "flow coefficient" in combined_lower
        or "valve coefficient" in combined_lower
        or "밸브 coefficient" in combined_lower
    ):
        return [
            {
                "id": "F1",
                "name": "Cv의 정의",
                "expected": "Cv는 밸브의 유량 용량을 나타내는 유량계수이며, 밸브 사이징과 선정의 핵심 지표임을 설명한다.",
                "core_terms": ["Cv", "유량계수", "flow coefficient", "밸브 계수", "유량 용량", "용량계수"],
                "support_terms": ["제어밸브", "밸브", "사이징", "선정", "용량"]
            },
            {
                "id": "F2",
                "name": "표준 정의 조건",
                "expected": "Cv는 60°F 물이 밸브 전후 1 psi 차압에서 1분 동안 흐르는 US gpm 유량으로 정의된다는 표준 조건을 설명한다.",
                "core_terms": ["60°F", "60F", "물", "1 psi", "1psi", "gpm", "US gallon", "갤런"],
                "support_terms": ["차압", "분", "표준", "정의", "조건"]
            },
            {
                "id": "F3",
                "name": "유량·차압·비중 관계",
                "expected": "액체 기준 Q = Cv × sqrt(ΔP/SG) 또는 Cv = Q × sqrt(SG/ΔP) 관계를 설명하고, 유량은 Cv와 차압에 비례하고 비중에 영향을 받음을 설명한다.",
                "core_terms": ["Q", "ΔP", "차압", "SG", "비중", "sqrt", "제곱근", "루트"],
                "support_terms": ["유량", "압력강하", "압력 손실", "계산", "공식"]
            },
            {
                "id": "F4",
                "name": "밸브 선정과 제어성 영향",
                "expected": "Cv가 밸브 사이징, 개도, 제어성, 압력손실, 과대·과소 선정 문제와 연결됨을 설명한다.",
                "core_terms": ["사이징", "개도", "제어성", "압력손실", "과대", "과소", "선정"],
                "support_terms": ["헌팅", "분해능", "rangeability", "제어 불안정", "여유율"]
            },
            {
                "id": "F5",
                "name": "실무 적용 시 주의사항",
                "expected": "실제 적용에서는 유체 종류, 점도, 온도, 캐비테이션, 초크 유동, 배관 조건, 제조사 데이터, Kv와 단위 차이를 함께 검토해야 함을 설명한다.",
                "core_terms": ["점도", "온도", "캐비테이션", "초크", "choked", "배관", "제조사", "Kv", "단위"],
                "support_terms": ["실무", "검토", "보정", "조건", "데이터"]
            }
        ]

    # 1차 구현: 제어밸브 캐비테이션 문제를 명시 anchor로 처리.
    if _phase3_contains_any(combined, ["캐비테이션", "cavitation", "공동현상"]) and _phase3_contains_any(combined, ["제어밸브", "조절밸브", "Control Valve", "밸브"]):
        return [
            {
                "id": "F1",
                "name": "국부 압력 저하",
                "expected": "제어밸브 고차압 또는 유로 축소부에서 유속 증가로 국부 압력이 낮아지는 현상을 설명한다.",
                "core_terms": ["국부 압력", "압력 저하", "압력이 낮", "차압", "고차압", "유속", "축소부", "vena contracta"],
                "support_terms": ["제어밸브", "밸브", "유로", "압력"]
            },
            {
                "id": "F2",
                "name": "포화증기압 이하 기포 발생",
                "expected": "국부 압력이 액체의 포화증기압 이하가 되면 기포 또는 공동이 발생한다고 설명한다.",
                "core_terms": ["포화증기압", "증기압", "기포", "공동", "cavity", "발생"],
                "support_terms": ["액체", "압력", "낮"]
            },
            {
                "id": "F3",
                "name": "하류 압력 회복부 기포 붕괴",
                "expected": "하류 압력 회복 구간에서 기포가 급격히 붕괴하는 메커니즘을 설명한다.",
                "core_terms": ["하류", "압력 회복", "회복부", "기포 붕괴", "붕괴", "소멸"],
                "support_terms": ["압력", "기포"]
            },
            {
                "id": "F4",
                "name": "손상과 제어 문제",
                "expected": "기포 붕괴가 소음, 진동, 트림 침식, 밸브 손상, 제어 불안정을 유발한다고 설명한다.",
                "core_terms": ["소음", "진동", "침식", "손상", "트림", "제어 불안정", "불안정", "erosion"],
                "support_terms": ["밸브", "기포", "붕괴"]
            },
            {
                "id": "F5",
                "name": "방지대책의 설계 방향",
                "expected": "차압 분산, 다단 감압, anti-cavitation trim, 적정 사이징, 운전 조건 검토 등을 대책으로 연결한다.",
                "core_terms": ["차압", "다단", "감압", "방지 트림", "anti-cavitation", "사이징", "운전 조건", "트림"],
                "support_terms": ["대책", "방지", "적용", "검토"]
            }
        ]

    # 기본 anchor: 다른 문제에도 최소한 구조적으로 동작하게 한다.
    return [
        {
            "id": "F1",
            "name": "핵심 개념 정의",
            "expected": "문제의 핵심 기술 개념을 정확히 정의한다.",
            "core_terms": ["정의", "개념", "원리", "목적"],
            "support_terms": ["설명", "기술"]
        },
        {
            "id": "F2",
            "name": "발생 원인 또는 작동 원리",
            "expected": "문제에서 요구한 원인 또는 작동 원리를 인과관계로 설명한다.",
            "core_terms": ["원인", "발생", "원리", "메커니즘", "조건"],
            "support_terms": ["때문", "의해", "따라"]
        },
        {
            "id": "F3",
            "name": "문제점 또는 영향",
            "expected": "기술적 문제점, 품질·안전·운전 영향을 설명한다.",
            "core_terms": ["문제점", "영향", "위험", "고장", "품질", "안전", "운전"],
            "support_terms": ["리스크", "손실", "불안정"]
        },
        {
            "id": "F4",
            "name": "개선 또는 대책",
            "expected": "기술적으로 타당한 개선책 또는 대책을 제시한다.",
            "core_terms": ["대책", "개선", "방안", "방지", "설계", "관리"],
            "support_terms": ["적용", "검토", "선정"]
        },
        {
            "id": "F5",
            "name": "현실 적용 조건",
            "expected": "비용, 시간, 적용 가능성, 기존 설비 영향, 유지보수 조건을 고려한다.",
            "core_terms": ["비용", "시간", "적용 가능", "기존 설비", "유지보수", "정기보수"],
            "support_terms": ["현실", "우선순위", "리스크"]
        }
    ]


def _phase3_score_one_anchor(answer_text, anchor):
    """
    Fact Anchor 엄격 평가.

    0.0: 언급 없음
    0.3: 주변 키워드만 있음
    0.5: 핵심 키워드 일부만 있음
    0.6: 핵심 개념은 있으나 필수 조건/인과관계 부족
    0.8: 필수 조건과 인과관계가 대체로 맞음
    1.0: 핵심 개념, 조건, 인과관계, 문제 연결이 정확하고 간결함
    """
    text = answer_text or ""
    name = anchor.get("name", "")
    aid = anchor.get("id", "")

    core_found = _phase3_find_terms(text, anchor.get("core_terms", []))
    support_found = _phase3_find_terms(text, anchor.get("support_terms", []))

    def has_any(terms):
        return _phase3_contains_any(text, terms)

    level = 0.0
    judgement = "미언급"

    # F1. 국부 압력 저하
    if aid == "F1" or "국부 압력" in name:
        pressure_drop = has_any(["국부 압력", "압력 저하", "압력이 낮", "차압", "고차압"])
        mechanism = has_any(["유속", "축소부", "유로", "vena contracta"])

        if pressure_drop and mechanism:
            level = 0.9
            judgement = "압력 저하와 발생 조건을 대체로 설명"
        elif pressure_drop:
            level = 0.7
            judgement = "압력 저하 핵심은 언급했으나 메커니즘 설명은 부족"
        elif core_found:
            level = 0.5
            judgement = "관련 키워드 일부 언급"
        else:
            level = 0.0
            judgement = "미언급"

    # F2. 포화증기압 이하 기포 발생
    elif aid == "F2" or "포화증기압" in name:
        vapor_pressure = has_any(["포화증기압", "증기압"])
        bubble = has_any(["기포", "공동", "cavity"])
        below_condition = has_any(["이하", "낮", "저하"])

        if vapor_pressure and bubble and below_condition:
            level = 0.9
            judgement = "포화증기압 이하 조건과 기포 발생을 설명"
        elif vapor_pressure and bubble:
            level = 0.8
            judgement = "포화증기압과 기포 발생을 연결"
        elif bubble:
            level = 0.5
            judgement = "기포 발생은 언급했으나 포화증기압 조건 설명 부족"
        elif core_found:
            level = 0.4
            judgement = "관련 키워드 일부 언급"
        else:
            level = 0.0
            judgement = "미언급"

    # F3. 하류 압력 회복부 기포 붕괴
    elif aid == "F3" or "압력 회복" in name or "기포 붕괴" in name:
        collapse = has_any(["붕괴", "소멸", "collapse"])
        recovery = has_any(["하류", "압력 회복", "회복부"])
        rapid = has_any(["급격", "순간", "충격"])

        if collapse and recovery and rapid:
            level = 0.9
            judgement = "하류 압력 회복부의 급격한 기포 붕괴를 설명"
        elif collapse and recovery:
            level = 0.8
            judgement = "기포 붕괴 위치와 압력 회복 조건을 설명"
        elif collapse:
            level = 0.5
            judgement = "기포 붕괴는 언급했으나 하류 압력 회복 조건 설명 부족"
        elif core_found:
            level = 0.4
            judgement = "관련 키워드 일부 언급"
        else:
            level = 0.0
            judgement = "미언급"

    # F4. 손상과 제어 문제
    elif aid == "F4" or "손상" in name or "제어 문제" in name:
        symptom = _phase3_find_terms(text, ["소음", "진동"])
        damage = _phase3_find_terms(text, ["침식", "손상", "트림", "erosion"])
        control = _phase3_find_terms(text, ["제어 불안정", "불안정", "헌팅", "품질"])

        if symptom and damage and control:
            level = 0.9
            judgement = "소음·진동, 물리적 손상, 제어 문제를 모두 연결"
        elif symptom and damage:
            level = 0.75
            judgement = "소음·진동과 손상 영향을 설명"
        elif symptom:
            level = 0.6
            judgement = "소음·진동 영향은 설명했으나 손상·제어 문제 전개 부족"
        elif damage or control:
            level = 0.5
            judgement = "영향 일부 언급"
        else:
            level = 0.0
            judgement = "미언급"

    # F5. 방지대책의 설계 방향
    elif aid == "F5" or "방지대책" in name or "설계 방향" in name:
        pressure_solution = _phase3_find_terms(text, ["차압", "다단", "감압"])
        valve_solution = _phase3_find_terms(text, ["방지 트림", "anti-cavitation", "트림"])
        design_solution = _phase3_find_terms(text, ["사이징", "운전 조건", "밸브 선정", "Cv"])
        practical_solution = _phase3_find_terms(text, ["비용", "시간", "정기보수", "적용 가능", "기존 설비"])

        solution_groups = 0
        if pressure_solution:
            solution_groups += 1
        if valve_solution:
            solution_groups += 1
        if design_solution:
            solution_groups += 1
        if practical_solution:
            solution_groups += 1

        if solution_groups >= 4:
            level = 1.0
            judgement = "설계·운전·현실 적용 조건까지 대책을 제시"
        elif solution_groups == 3:
            level = 0.85
            judgement = "복수 대책과 설계 조건을 제시"
        elif solution_groups == 2:
            level = 0.65
            judgement = "대책 일부는 타당하나 설계 조건과 현실성 전개 부족"
        elif solution_groups == 1:
            level = 0.45
            judgement = "단일 대책 수준으로 제시"
        else:
            level = 0.0
            judgement = "미언급"

    # 일반 문제용 fallback
    else:
        core_count = len(core_found)
        support_count = len(support_found)

        if core_count == 0 and support_count == 0:
            level = 0.0
            judgement = "미언급"
        elif core_count == 0 and support_count > 0:
            level = 0.3
            judgement = "주변 키워드만 언급"
        elif core_count == 1:
            level = 0.5
            judgement = "핵심 일부 언급"
        elif core_count >= 2 and support_count >= 1:
            level = 0.7
            judgement = "핵심 개념 대체로 설명"
        elif core_count >= 2:
            level = 0.6
            judgement = "핵심 키워드는 있으나 설명 부족"

    # 매우 짧은 답안은 완전한 fact 설명으로 보지 않음
    if len(text.strip()) < 500:
        level = min(level, 0.8)

    return {
        "id": anchor.get("id"),
        "name": anchor.get("name"),
        "expected": anchor.get("expected"),
        "level": round(level, 2),
        "judgement": judgement,
        "core_terms_found": core_found,
        "support_terms_found": support_found
    }


def _phase3_evaluate_fact_anchors(
    raw_text,
    subject_rubric=None,
    routing_contract=None,
):
    question_text = (
        _phase3_extract_question_text(
            raw_text
        )
    )
    answer_text = (
        _phase3_extract_answer_text(
            raw_text
        )
    )

    bank_selection = (
        _phase3_select_fact_anchors_from_bank(question_text, answer_text, subject_rubric, routing_contract=routing_contract)
    )

    if (
        isinstance(bank_selection, dict)
        and isinstance(
            bank_selection.get("anchors"),
            list,
        )
    ):
        anchors = bank_selection["anchors"]
    else:
        bank_selection = None
        anchors = _phase3_select_fact_anchors(
            question_text,
            answer_text,
            subject_rubric,
        )

    results = [
        _phase3_score_one_anchor(
            answer_text,
            anchor,
        )
        for anchor in anchors
    ]

    avg = (
        round(
            sum(
                item["level"]
                for item in results
            )
            / len(results),
            3,
        )
        if results
        else 0.0
    )

    concept_score = round(
        3.0 * avg,
        2,
    )

    accuracy_factor = avg

    if _phase3_contains_any(
        answer_text,
        [
            "포화증기압",
            "압력 회복",
            "하류",
            "침식",
            "사이징",
            "운전 조건",
        ],
    ):
        accuracy_factor = min(
            1.0,
            accuracy_factor + 0.1,
        )

    accuracy_score = round(
        3.0 * accuracy_factor,
        2,
    )

    problem_link_factor = 0.0

    if _phase3_contains_any(
        answer_text,
        [
            "소음",
            "진동",
            "손상",
            "침식",
            "제어 불안정",
            "문제",
            "위험",
        ],
    ):
        problem_link_factor += 0.7

    if _phase3_contains_any(
        answer_text,
        [
            "따라서",
            "때문",
            "이로 인해",
            "유발",
            "발생",
        ],
    ):
        problem_link_factor += 0.3

    problem_link_score = round(
        1.5
        * min(
            problem_link_factor,
            1.0,
        ),
        2,
    )

    compactness_score = 0.5

    if len(answer_text.strip()) > 2500:
        compactness_score = 0.4

    if len(answer_text.strip()) < 80:
        compactness_score = 0.2

    total = round(
        concept_score
        + accuracy_score
        + problem_link_score
        + compactness_score,
        2,
    )
    total = min(total, 8.0)

    evaluation = {
        "version": "phase3_fact_anchor_v1",
        "question_text": question_text,
        "answer_char_count": len(
            answer_text.strip()
        ),
        "anchor_count": len(results),
        "average_anchor_level": avg,
        "c_score": total,
        "c_score_detail": {
            "core_concept": concept_score,
            "accuracy": accuracy_score,
            "problem_link": (
                problem_link_score
            ),
            "compactness": (
                compactness_score
            ),
        },
        "anchors": results,
    }

    if isinstance(bank_selection, dict):
        topic_id = str(
            bank_selection.get("topic_id")
            or ""
        ).strip()

        if topic_id:
            evaluation["topic_id"] = topic_id
            evaluation["topic_name"] = (
                bank_selection.get(
                    "topic_name"
                )
            )
            evaluation["topic_routing"] = {
                "source": (
                    bank_selection.get("source")
                    or "fact_anchor_bank"
                ),
                "score": bank_selection.get(
                    "score"
                ),
                "trigger_hits": list(
                    bank_selection.get(
                        "trigger_hits"
                    )
                    or []
                ),
                "alias_hits": list(
                    bank_selection.get(
                        "alias_hits"
                    )
                    or []
                ),
                "question_trigger_hits": list(
                    bank_selection.get(
                        "question_trigger_hits"
                    )
                    or []
                ),
                "answer_trigger_hits": list(
                    bank_selection.get(
                        "answer_trigger_hits"
                    )
                    or []
                ),
            }

    if isinstance(routing_contract, dict):
        routed_mode = str(
            routing_contract.get("routing_mode") or ""
        ).strip().upper()
        routed_ids = [
            str(value).strip()
            for value in (
                routing_contract.get("primary_topic_ids") or []
            )
            if isinstance(value, str)
            and str(value).strip()
        ]
        routed_ids = list(dict.fromkeys(routed_ids))

        if (
            routed_mode in {"SINGLE_TOPIC", "MULTI_TOPIC"}
            and routed_ids
        ):
            evaluation["routing_mode"] = routed_mode
            evaluation["topic_ids"] = routed_ids
            evaluation.setdefault("topic_routing", {})
            if isinstance(evaluation["topic_routing"], dict):
                evaluation["topic_routing"].update(
                    {
                        "question_only_routing_mode": routed_mode,
                        "question_only_primary_topic_ids": routed_ids,
                        "routing_contract_source": (
                            routing_contract.get("source")
                            or "semantic_router_shadow.json"
                        ),
                        "routing_identity_policy": (
                            "consume_existing_question_only_result"
                        ),
                        "fact_bank_authority": (
                            "generated_on_question_only_routed_path"
                        ),
                    }
                )
    return evaluation


def _phase3_evaluate_connections_legacy_v1(raw_text):
    answer_text = _phase3_extract_answer_text(raw_text)

    background_terms = ["배경", "최근", "공정", "운전", "필요", "중요"]
    problem_terms = ["문제", "문제점", "원인", "소음", "진동", "손상", "불안정", "위험"]
    fact_terms = ["압력", "차압", "포화증기압", "기포", "붕괴", "원리", "메커니즘"]
    solution_terms = ["대책", "방지", "개선", "설계", "적용", "검토", "사이징", "운전 조건"]
    connector_terms = ["따라서", "그러므로", "이로 인해", "때문", "결과", "이를 위해", "우선"]

    has_background = _phase3_contains_any(answer_text, background_terms)
    has_problem = _phase3_contains_any(answer_text, problem_terms)
    has_fact = _phase3_contains_any(answer_text, fact_terms)
    has_solution = _phase3_contains_any(answer_text, solution_terms)
    has_connector = _phase3_contains_any(answer_text, connector_terms)

    def score_pair(a, b, name):
        if a and b and has_connector:
            return 1.0, f"{name} 연결이 명시적으로 드러남."
        if a and b:
            return 0.7, f"{name} 요소는 있으나 연결어가 약함."
        if a or b:
            return 0.3, f"{name} 한쪽 요소만 확인됨."
        return 0.0, f"{name} 연결 근거 부족."

    b_to_p, b_to_p_reason = score_pair(has_background, has_problem, "배경→문제 요구")
    p_to_f, p_to_f_reason = score_pair(has_problem, has_fact, "문제 요구→Fact")
    f_to_s, f_to_s_reason = score_pair(has_fact, has_solution, "Fact→현장 적용·제언")
    s_to_p, s_to_p_reason = score_pair(has_solution, has_problem, "제언→문제 요구 충족")

    avg = round((b_to_p + p_to_f + f_to_s + s_to_p) / 4, 3)

    return {
        "version": "phase3_connection_v1",
        "average_connection_level": avg,
        "e_score": round(2.0 * avg, 2),
        "checks": [
            {"id": "background_to_problem", "level": b_to_p, "reason": b_to_p_reason},
            {"id": "problem_to_fact", "level": p_to_f, "reason": p_to_f_reason},
            {"id": "fact_to_solution", "level": f_to_s, "reason": f_to_s_reason},
            {"id": "solution_to_problem", "level": s_to_p, "reason": s_to_p_reason}
        ]
    }


def _phase3_evaluate_connections(
    raw_text,
    question_type_eval=None,
):
    # Project legacy connection evidence through the active Question Type.
    result = _phase3_evaluate_connections_legacy_v1(
        raw_text
    )

    qid = _phase9_question_type_id(
        question_type_eval
    )

    if qid != "PRINCIPLE_INTERPRETATION":
        return result

    if not isinstance(result, dict):
        return result

    checks = result.get("checks")

    if not isinstance(checks, list):
        return result

    active_ids = {
        "background_to_problem",
        "problem_to_fact",
    }
    projected_checks = []
    active_levels = []
    diagnostic_checks = []

    for raw_check in checks:
        if not isinstance(raw_check, dict):
            continue

        check = dict(raw_check)
        check_id = str(check.get("id") or "")
        level = check.get("level")

        if check_id in active_ids:
            check["score_effect"] = "included"
            try:
                active_levels.append(float(level))
            except (TypeError, ValueError):
                pass
        else:
            check["score_effect"] = "diagnostic_only"
            check["legacy_reason"] = str(
                check.get("reason") or ""
            )
            check["reason"] = (
                "원리·해석형 E 점수의 필수 연결 "
                "대상에서 제외됨."
            )
            diagnostic_checks.append(dict(check))

        projected_checks.append(check)

    if not active_levels:
        return result

    average = round(
        sum(active_levels) / len(active_levels),
        3,
    )

    projected = dict(result)
    projected["version"] = (
        "phase3_connection_v2_question_type_aware"
    )
    projected[
        "legacy_average_connection_level"
    ] = result.get("average_connection_level")
    projected["legacy_e_score"] = result.get("e_score")
    projected["average_connection_level"] = average
    projected["e_score"] = round(2.0 * average, 2)
    projected["checks"] = projected_checks
    projected["diagnostic_checks"] = diagnostic_checks
    projected["question_type_policy"] = {
        "question_type": qid,
        "score_scope": [
            "background_to_problem",
            "problem_to_fact",
        ],
        "diagnostic_only_scope": [
            "fact_to_solution",
            "solution_to_problem",
        ],
        "rule": (
            "PRINCIPLE_INTERPRETATION E does not "
            "require an unasked field-solution chain."
        ),
    }

    return projected


def _phase3_apply_fact_anchor_to_layer_scores_legacy_absolute(layer_scores, fact_eval):
    for item in layer_scores:
        if item.get("layer_id") == "C":
            item["score_before_fact_anchor"] = item.get("score")
            item["score"] = round(float(fact_eval.get("c_score", 0)), 2)
            item["reason"] = (
                f"Fact Anchor {fact_eval.get('anchor_count')}개 평가 평균 "
                f"{fact_eval.get('average_anchor_level')} 기준. "
                f"세부: {fact_eval.get('c_score_detail')}"
            )
            item["fact_anchor_summary"] = [
                {
                    "id": a.get("id"),
                    "name": a.get("name"),
                    "level": a.get("level"),
                    "judgement": a.get("judgement")
                }
                for a in fact_eval.get("anchors", [])
            ]
    return layer_scores


def _phase3_apply_connection_to_layer_scores_legacy_absolute(layer_scores, connection_eval):
    for item in layer_scores:
        if item.get("layer_id") == "E":
            item["score_before_connection_eval"] = item.get("score")
            item["score"] = round(float(connection_eval.get("e_score", 0)), 2)
            item["reason"] = (
                f"연결성 평균 {connection_eval.get('average_connection_level')} 기준. "
                + " / ".join(x.get("reason", "") for x in connection_eval.get("checks", []))
            )
    return layer_scores


def _phase3_apply_connection_to_layer_scores(layer_scores, connection_eval):
    # Connection remains diagnostic evidence; it no longer owns absolute E.
    return [
        dict(row) if isinstance(row, dict) else row
        for row in layer_scores
    ]


def _phase3_make_interview_followup(fact_eval, connection_eval):
    questions = []

    for a in fact_eval.get("anchors", []):
        if float(a.get("level", 0)) < 0.8:
            questions.append(
                f"{a.get('name')}에 대해 면접에서 재질문 가능: {a.get('expected')}"
            )

    if float(connection_eval.get("average_connection_level", 0)) < 0.7:
        questions.append(
            "제시한 대책이 어떤 문제점을 해결하는지, 비용·시간·적용 가능성 관점에서 설명하시오."
        )

    return {
        "version": "phase3_interview_followup_v1",
        "questions": questions[:5]
    }
