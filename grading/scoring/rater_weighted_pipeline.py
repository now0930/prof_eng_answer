"""Extracted Phase 4 weighted rater scoring helpers from grading_agents."""

from __future__ import annotations

import math


def _phase4_rater_multiplier(rater_id, layer_id, grade):
    """
    rater별 layer 해석 차이.
    최종점수는 scoring_model.rater_weights_by_layer로 합성한다.
    """
    # 기본값
    table = {
        "professor": {
            "A": 1.00,
            "B": 1.08,
            "C": 1.10,
            "D": 0.85,
            "E": 0.95
        },
        "professional_engineer": {
            "A": 1.05,
            "B": 1.05,
            "C": 1.03,
            "D": 1.03,
            "E": 1.08
        },
        "executive": {
            "A": 0.95,
            "B": 0.85,
            "C": 0.82,
            "D": 1.10,
            "E": 1.02
        }
    }

    mult = table.get(rater_id, {}).get(layer_id, 1.0)

    # 현실성 요소가 거의 없으면 임원 D 점수는 가중을 낮춘다.
    if rater_id == "executive" and layer_id == "D":
        text_stats = grade.get("answer_text_stats") or {}
        weaknesses = " ".join(str(x) for x in grade.get("weaknesses", []))
        if text_stats.get("char_count", 0) < 500:
            mult = min(mult, 0.90)
        if "비용" not in weaknesses and "시간" not in weaknesses:
            # 약점 문구가 아니라 실제 답안에서 현실성 부족을 더 엄격히 보는 용도
            pass

    return mult


def _phase4_base_rater_layer_comment(rater_id, layer_id):
    comments = {
        "professor": {
            "A": "문제 진입과 개념 정의의 적절성을 봄.",
            "B": "문제 요구 해석·완전성의 개념적 정확성을 중점 평가함.",
            "C": "핵심 fact anchor와 용어 정확성을 중점 평가함.",
            "D": "대책의 이론적 타당성은 보되 현실 제약 평가는 제한적으로 반영함.",
            "E": "논리 연결과 설명 일관성을 평가함."
        },
        "professional_engineer": {
            "A": "현장 문제로 들어가는 흐름을 평가함.",
            "B": "문제점이 실제 설비·운전 문제로 정의되었는지 평가함.",
            "C": "fact 설명이 현장 문제를 설명하기에 충분한지 평가함.",
            "D": "대책이 설계·운전·유지보전에 적용 가능한지 평가함.",
            "E": "문제점, fact, 대책의 연결성과 면접 방어 가능성을 평가함."
        },
        "executive": {
            "A": "문제의 사업·운영상 중요성을 봄.",
            "B": "문제점이 운영 리스크로 명확히 드러나는지 평가함.",
            "C": "세부 이론보다 의사결정에 필요한 fact인지 평가함.",
            "D": "비용, 시간, 적용 가능성, 기존 설비 영향, 리스크 저감을 중점 평가함.",
            "E": "대책이 실제 문제 해결과 우선순위 판단으로 연결되는지 평가함."
        }
    }
    return comments.get(rater_id, {}).get(layer_id, "")


def _coerce_finite_nonboolean_score(
    value,
    field_name,
):
    if isinstance(value, bool):
        raise ValueError(
            f"{field_name} must not be bool"
        )

    try:
        number = float(value)
    except (
        TypeError,
        ValueError,
        OverflowError,
    ) as error:
        raise ValueError(
            f"{field_name} must be numeric"
        ) from error

    if not math.isfinite(number):
        raise ValueError(
            f"{field_name} must be finite"
        )

    return number


def _phase4_cap_layer_score(score, max_score):
    score_value = (
        _coerce_finite_nonboolean_score(
            score,
            "phase4 score",
        )
    )
    maximum_value = (
        _coerce_finite_nonboolean_score(
            max_score,
            "phase4 max_score",
        )
    )

    return round(
        max(
            0.0,
            min(
                score_value,
                maximum_value,
            ),
        ),
        2,
    )


def _phase4_make_weighted_rater_matrix(grade, scoring_model, rater_profile):
    layer_scores = grade.get("breakdown", [])
    raters = []
    if rater_profile:
        raters = [r for r in rater_profile.get("raters", []) if r.get("enabled", True)]

    rater_layer_map = {}
    rater_results = []

    max_score = _coerce_finite_nonboolean_score(
        scoring_model.get(
            "total_points",
            grade.get("max_score", 25),
        ),
        "phase4 total_points",
    )
    official = round(max_score * 0.60, 2)
    practical = round(max_score * 0.70, 2)
    high = round(max_score * 0.80, 2)

    volume = grade.get("volume_evaluation") or {}
    volume_cap = volume.get("cap")

    for r in raters:
        rid = r.get("id")
        rname = r.get("name", rid)
        r_layers = []
        r_total = 0.0

        for layer in layer_scores:
            layer_id = layer.get("layer_id")
            base_score = _coerce_finite_nonboolean_score(
                layer.get("score", 0),
                f"phase4 {layer_id} base_score",
            )
            layer_max = _coerce_finite_nonboolean_score(
                layer.get("max", 0),
                f"phase4 {layer_id} max_score",
            )
            mult = _coerce_finite_nonboolean_score(
                _phase4_rater_multiplier(
                    rid,
                    layer_id,
                    grade,
                ),
                (
                    f"phase4 {rid} {layer_id} "
                    "multiplier"
                ),
            )
            r_score = _phase4_cap_layer_score(
                base_score * mult,
                layer_max,
            )

            r_layers.append({
                "layer_id": layer_id,
                "item": layer.get("item"),
                "score": r_score,
                "max": layer_max,
                "base_score": base_score,
                "multiplier": mult,
                "comment": _phase4_rater_layer_comment(rid, layer_id)
            })
            r_total += r_score

        # 짧은 답안 volume cap은 채점자별 총점에도 적용
        if volume_cap is not None and r_total > float(volume_cap):
            scale = float(volume_cap) / r_total if r_total > 0 else 0
            for x in r_layers:
                x["score_before_volume_cap"] = x["score"]
                x["score"] = round(x["score"] * scale, 2)
            r_total = sum(x["score"] for x in r_layers)

        r_total = round(r_total, 2)
        rater_layer_map[rid] = r_layers

        if rid == "professor":
            perspective = "개념, 용어, fact anchor의 정확성을 중심으로 평가했습니다."
        elif rid == "professional_engineer":
            perspective = "문제점, fact, 대책의 현장 연결성과 설계 가능성을 중심으로 평가했습니다."
        elif rid == "executive":
            perspective = "비용, 시간, 적용 가능성, 기존 설비 영향, 운영 리스크 관점에서 평가했습니다."
        else:
            perspective = r.get("role", "")

        rater_results.append({
            "rater_id": rid,
            "rater_name": rname,
            "total_score": r_total,
            "max_score": max_score,
            "character": r.get("role", perspective),
            "perspective": perspective,
            "layer_scores": r_layers,
            "official_pass_score": official,
            "official_pass_met": r_total >= official,
            "practical_target_score": practical,
            "practical_target_met": r_total >= practical,
            "high_score_target": high,
            "high_score_met": r_total >= high
        })

    return rater_results, rater_layer_map


def _phase4_rater_layer_comment(rater_id, layer_id):
    comments = {
        "professor": {
            "A": "문제 진입과 답안 구조의 적절성을 평가함.",
            "B": "문제문 명시 요구의 식별과 응답 완전성을 평가함.",
            "C": "핵심 Fact, 공식, 전제와 기술 정확성을 평가함.",
            "D": "현장 설계·선정 조건과 검증 판단을 평가함.",
            "E": "논리 연결, 일관성과 방어 가능성을 평가함.",
        },
        "professional_engineer": {
            "A": "현장 문제로 들어가는 구조와 전개를 평가함.",
            "B": "각 명시 요구가 목차와 본문에 직접 대응하는지 평가함.",
            "C": "기술 설명과 물리 모델이 정확한지 평가함.",
            "D": "설계·운전·유지보수 적용성과 worst-case 판단을 평가함.",
            "E": "Fact와 판단, 결론의 연결성과 면접 방어력을 평가함.",
        },
        "executive": {
            "A": "문제의 운영상 중요성과 답안 구조를 평가함.",
            "B": "핵심 요구 누락 없이 필요한 답을 제공했는지 평가함.",
            "C": "의사결정에 필요한 기술 Fact가 정확한지 평가함.",
            "D": "비용, 안전, 일정, 기존 설비 영향과 리스크를 평가함.",
            "E": "판단 근거, 우선순위와 결론의 일관성을 평가함.",
        },
    }
    return comments.get(rater_id, {}).get(
        layer_id,
        _phase4_base_rater_layer_comment(rater_id, layer_id),
    )
