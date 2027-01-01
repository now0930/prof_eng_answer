"""Telegram grading result formatter and display-consistency helpers."""

from __future__ import annotations

import math

from grading.scoring.grade_output_summarizer import summarize_grade_for_telegram
from grading.scoring.structured_grade_report import (
    _DEMAND_LABELS,
    summarize_four_category_deductions,
)


def _logic_check_display_items(parsed):
    logic_eval = parsed.get("logic_check_evaluation") or {}
    if not isinstance(logic_eval, dict) or not logic_eval.get("applicable"):
        return [], False

    findings = logic_eval.get("findings") or []

    def canonical_key(item):
        severity = str(item.get("severity") or "warn").strip()
        message = " ".join(str(item.get("message") or "").split()).strip()
        evidence = " ".join(str(item.get("evidence") or "").split()).strip()
        combined = f"{message} {evidence}"

        if (
            "Under damp =>" in combined
            and "Critical damp =>" in combined
            and "Over damp =>" in combined
        ):
            return (severity, "second_order_zeta_region_mapping_conflict")

        if "sinθ" in combined and "음의 실수축" in combined:
            return (severity, "second_order_angle_reference_conflict")

        return (severity, message)

    def dedupe(items):
        out = []
        seen = set()

        for item in items:
            if not isinstance(item, dict):
                continue

            message = " ".join(str(item.get("message") or "").split()).strip()
            if not message:
                continue

            key = canonical_key(item)
            if key in seen:
                continue

            seen.add(key)
            out.append(item)

        return out

    fatal_items = [
        f for f in findings
        if isinstance(f, dict) and f.get("severity") == "fatal"
    ]

    if fatal_items:
        return dedupe(fatal_items)[:3], True

    warn_items = [
        f for f in findings
        if isinstance(f, dict) and f.get("severity") in ("major", "minor")
    ]

    return dedupe(warn_items)[:3], False


def _filter_weaknesses_for_logic_check(weaknesses, has_logic_check_items):
    if not weaknesses:
        return []

    if isinstance(weaknesses, str):
        weaknesses = [weaknesses]

    if not has_logic_check_items:
        return [str(x).strip() for x in weaknesses if str(x).strip()]

    duplicate_markers = [
        "[Logic Check/",
        "감쇠비 관계식 오류:",
        "부족감쇠 해석 오류:",
        "감쇠비 구간 구분 부족:",
        "극점 공식 또는 감쇠진동수",
        "비교·선정형 문제임에도 정량 비교축",
    ]

    filtered = []
    for item in weaknesses:
        text = str(item).strip()
        if not text:
            continue
        if any(marker in text for marker in duplicate_markers):
            continue
        if text not in filtered:
            filtered.append(text)

    return filtered


def _filter_advice_for_logic_check(advice, has_logic_check_items):
    if not advice:
        return []

    if isinstance(advice, str):
        advice = [advice]

    if not has_logic_check_items:
        return [str(x).strip() for x in advice if str(x).strip()]

    duplicate_markers = [
        "[Logic Check]",
        "2차 표준형 s²",
        "2차 표준형 s^2",
        "감쇠비별 응답을 ζ=0",
        "감쇠비별 응답을 무감쇠",
        "부족감쇠는 오버슈트",
        "피해야 할 저득점 패턴:",
    ]

    filtered = []
    for item in advice:
        text = str(item).strip()
        if not text:
            continue
        if any(marker in text for marker in duplicate_markers):
            continue
        if text not in filtered:
            filtered.append(text)

    return filtered



def _logic_check_has_fatal(parsed):
    logic_eval = parsed.get("logic_check_evaluation") or {}
    if not isinstance(logic_eval, dict):
        return False
    if logic_eval.get("fatal_error_detected"):
        return True
    return any(
        isinstance(x, dict) and x.get("severity") == "fatal"
        for x in (logic_eval.get("findings") or [])
    )


def _filter_strengths_for_logic_check(strengths, has_logic_fatal):
    if not strengths:
        return []

    if isinstance(strengths, str):
        strengths = [strengths]

    filtered = []

    for item in strengths:
        text = str(item).strip()
        if not text:
            continue

        if text in {"없음", "없습니다", "해당 없음", "None", "null"}:
            continue

        if has_logic_fatal:
            if "독창성/기술사적 판단성" in text:
                continue
            if "이론적 배경은 충실" in text:
                continue
            if "우수" in text and "부족" in text:
                continue

        if text not in filtered:
            filtered.append(text)

    return filtered


def normalize_grade_for_display(parsed):
    """
    phase2_layered_scoring_v1 결과가 기존 format_result에서 빈칸으로 표시되지 않도록
    summary/confidence/rater comment alias를 보강한다.
    """
    if not isinstance(parsed, dict):
        return parsed

    summary = (
        parsed.get("summary")
        or parsed.get("overall_comment")
        or parsed.get("overall_summary")
        or parsed.get("rater_summary")
        or parsed.get("comment")
        or ""
    )

    confidence = (
        parsed.get("confidence")
        or parsed.get("grade_confidence")
        or parsed.get("confidence_level")
        or "medium"
    )

    if not summary and parsed.get("version") == "phase2_layered_scoring_v1":
        total = parsed.get("total_score")
        max_score = parsed.get("max_score")
        volume = parsed.get("volume_evaluation") or {}
        level = volume.get("level", "unknown")
        summary = f"A/B/C/D/E 구조와 답안지 분량 정책을 적용해 {total}/{max_score}점으로 재산정했습니다. 분량 판단: {level}."

    parsed["summary"] = summary
    parsed["overall_comment"] = summary
    parsed["overall_summary"] = summary
    parsed["rater_summary"] = parsed.get("rater_summary") or summary
    parsed["comment"] = summary

    parsed["confidence"] = confidence
    parsed["grade_confidence"] = confidence
    parsed["confidence_level"] = confidence

    for r in parsed.get("rater_results", []):
        perspective = (
            r.get("perspective")
            or r.get("comment")
            or r.get("reason")
            or r.get("character")
            or ""
        )

        if not perspective:
            rid = r.get("rater_id")
            if rid == "professor":
                perspective = "개념, 용어, fact 설명의 정확성을 중심으로 본 평가입니다."
            elif rid == "professional_engineer":
                perspective = "문제점, fact, 대책의 현장 연결성을 중심으로 본 평가입니다."
            elif rid == "executive":
                perspective = "비용, 시간, 적용 가능성, 기존 설비 영향 등 현실성을 중심으로 본 평가입니다."

        r["perspective"] = perspective
        r["comment"] = perspective
        r["reason"] = perspective
        r["character"] = r.get("character") or perspective

    return parsed

def _display_score(value):
    """Keep stored precision while making Telegram scores readable."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return str(value)
    return f"{number:.2f}".rstrip("0").rstrip(".")


def _format_result_core(parsed, sid=None, *, call_ollama_fn=None, summarize_fn=None):
    """
    Telegram 표시용 채점 결과 포맷터.
    legacy grade와 phase2_layered_scoring_v1 grade를 모두 처리한다.
    """
    if not isinstance(parsed, dict):
        return "채점 결과 형식이 올바르지 않습니다."

    deterministic_grade = (
        parsed.get("marker") == "DETERMINISTIC_GRADING_PRIMARY_V1"
    )
    if not deterministic_grade:
        from grading.scoring.verdict_consistency import (
            enforce_final_decision_consistency,
        )

        parsed = enforce_final_decision_consistency(
            parsed
        )

    summary_callable = (
        None
        if parsed.get("marker") == "DETERMINISTIC_GRADING_PRIMARY_V1"
        else call_ollama_fn
    )
    summarizer = summarize_fn or summarize_grade_for_telegram
    compact_output = summarizer(
        parsed,
        call_ollama_fn=summary_callable,
    )
    if compact_output:
        return compact_output

    def yn(v):
        return "달성" if bool(v) else "미달"

    def pick(*values, default=""):
        for v in values:
            if v is not None and v != "":
                return v
        return default

    total = pick(parsed.get("total_score"), parsed.get("score"), default=0)
    max_score = pick(parsed.get("max_score"), parsed.get("total_points"), default=25)
    score_range = pick(parsed.get("score_range"), parsed.get("estimated_score_range"), default=f"{total}~{total}")
    resolution_pending = bool((parsed.get("resolution_review") or {}).get("required"))

    confidence = pick(
        parsed.get("confidence"),
        parsed.get("grade_confidence"),
        parsed.get("confidence_level"),
        default="medium"
    )

    summary = pick(
        parsed.get("summary"),
        parsed.get("overall_comment"),
        parsed.get("overall_summary"),
        parsed.get("total_comment"),
        parsed.get("comment"),
        parsed.get("rater_summary"),
        default=""
    )

    if not summary and parsed.get("version") == "phase2_layered_scoring_v1":
        volume = parsed.get("volume_evaluation") or {}
        level = volume.get("level", "unknown")
        summary = f"A/B/C/D/E 구조와 답안지 분량 정책을 적용해 {total}/{max_score}점으로 재산정했습니다. 분량 판단: {level}."

    official = pick(parsed.get("official_pass_score"), default=round(float(max_score) * 0.60, 2))
    practical = pick(parsed.get("practical_target_score"), default=round(float(max_score) * 0.70, 2))
    high = pick(parsed.get("high_score_target"), default=round(float(max_score) * 0.80, 2))

    # Pass/fail display must be based on the final displayed total score.
    # Upstream flags may still reflect pre-ceiling scores.
    from grading.scoring.final_grading_decision import (
        logic_check_has_fatal_or_core_error,
    )

    pass_allowed = (
        parsed.get("passing_score_allowed") is not False
        and not logic_check_has_fatal_or_core_error(parsed)
        and parsed.get("question_flow_blocked") is not True
    )
    strong_allowed = (
        parsed.get("strong_verdict_allowed") is not False
    )
    official_met = (
        pass_allowed
        and float(total) >= float(official)
    )
    practical_met = (
        pass_allowed
        and float(total) >= float(practical)
    )
    high_met = (
        pass_allowed
        and strong_allowed
        and float(total) >= float(high)
    )

    lines = []
    score_label = "잠정 점수" if deterministic_grade and resolution_pending else "채점 완료"
    lines.append(f"{score_label}: {_display_score(total)}/{max_score:g}")
    if deterministic_grade:
        deterministic_score = parsed.get("deterministic_score") or {}
        floor_display = (
            ("technically_adequate_floor_applied", "기술적 적정성 floor 15점 적용"),
            ("evidenced_attempt_floor_applied", "근거가 확인된 답안의 최소 점수 floor 적용"),
            ("attempt_floor_applied", "비어 있지 않은 답안 응시 하한 4.5점 적용"),
        )
        effective_floor = next(
            (
                label
                for flag, label in floor_display
                if deterministic_score.get(flag) is True
            ),
            None,
        )
        if effective_floor is not None:
            pre_floor = deterministic_score.get("score_before_floors")
            lines.append(
                "※ "
                + effective_floor
                + (
                    f" (하한 적용 전 계산값: {_display_score(pre_floor)}점)"
                    if pre_floor is not None
                    else ""
                )
            )
            raw_score = deterministic_score.get("raw_score")
            if (
                isinstance(pre_floor, (int, float))
                and not isinstance(pre_floor, bool)
                and math.isfinite(float(pre_floor))
                and isinstance(raw_score, (int, float))
                and not isinstance(raw_score, bool)
                and math.isfinite(float(raw_score))
                and not math.isclose(
                    float(pre_floor), float(raw_score), abs_tol=0.01
                )
            ):
                lines.append(
                    f"※ floor 반영 후 원점수: {_display_score(raw_score)}점"
                )

        layer_names = (
            "A_structure",
            "B_requirement_completeness",
            "C_fact_correctness",
            "D_engineering_judgment",
            "E_linkage",
        )
        breakdown = parsed.get("breakdown") or []
        layer_scores = {
            row.get("item"): row.get("score")
            for row in breakdown
            if isinstance(row, dict)
        } if isinstance(breakdown, list) else {}
        component_scores = [layer_scores.get(name) for name in layer_names]
        if all(
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(float(value))
            for value in component_scores
        ) and isinstance(total, (int, float)) and not isinstance(total, bool):
            breakdown_total = sum(float(value) for value in component_scores)
            final_total = float(total)
            pre_floor_score = deterministic_score.get("score_before_floors")
            raw_score = deterministic_score.get("raw_score")
            if math.isfinite(final_total) and not math.isclose(
                breakdown_total, final_total, abs_tol=0.01
            ):
                reasons = []
                applied_ceiling = None
                binding_reasons = []
                if effective_floor is not None:
                    reasons.append(effective_floor)

                if (
                    isinstance(raw_score, (int, float))
                    and not isinstance(raw_score, bool)
                    and math.isfinite(float(raw_score))
                    and float(raw_score) > final_total
                ):
                    applied_ceiling = deterministic_score.get(
                        "applied_ceiling"
                    )
                    if (
                        isinstance(applied_ceiling, (int, float))
                        and not isinstance(applied_ceiling, bool)
                        and math.isfinite(float(applied_ceiling))
                        and math.isclose(
                            final_total,
                            float(applied_ceiling),
                            abs_tol=0.01,
                        )
                        and float(raw_score) > float(applied_ceiling)
                    ):
                        ceiling_candidates = []

                        def add_ceiling_candidate(value, label):
                            if (
                                isinstance(value, (int, float))
                                and not isinstance(value, bool)
                                and math.isfinite(float(value))
                            ):
                                ceiling_candidates.append(
                                    (float(value), label)
                                )

                        logic_evaluation = parsed.get(
                            "logic_check_evaluation"
                        ) or {}
                        findings = (
                            logic_evaluation.get("findings", [])
                            if isinstance(logic_evaluation, dict)
                            else []
                        )
                        if isinstance(findings, list):
                            for finding in findings:
                                if not isinstance(finding, dict):
                                    continue
                                classification = str(
                                    finding.get("classification") or ""
                                ).strip().lower()
                                severity = str(
                                    finding.get("severity") or ""
                                ).strip().lower()
                                if classification in {
                                    "fatal", "core_error", "core-error"
                                } or severity in {
                                    "fatal", "core_error", "core-error"
                                }:
                                    add_ceiling_candidate(
                                        finding.get("recommended_ceiling"),
                                        "검증된 Fatal/core-error finding",
                                    )

                        add_ceiling_candidate(
                            deterministic_score.get(
                                "maximum_automatic_score"
                            ),
                            "일반 자동 점수 상한",
                        )
                        from grading.scoring.deterministic_score_engine import (
                            HIGH_SCORE_EVIDENCE_CEILING_RATIO,
                            NO_SATISFIED_NONFATAL_CEILING_RATIO,
                            PASS_EVIDENCE_CEILING_RATIO,
                        )

                        cap_max_score = deterministic_score.get(
                            "max_score", max_score
                        )
                        if (
                            isinstance(cap_max_score, (int, float))
                            and not isinstance(cap_max_score, bool)
                            and math.isfinite(float(cap_max_score))
                        ):
                            if (
                                deterministic_score.get(
                                    "pass_evidence_eligible"
                                ) is False
                            ):
                                add_ceiling_candidate(
                                    float(cap_max_score)
                                    * PASS_EVIDENCE_CEILING_RATIO,
                                    "합격 증거 기준 미충족",
                                )
                            if (
                                deterministic_score.get(
                                    "high_score_evidence_eligible"
                                ) is False
                            ):
                                add_ceiling_candidate(
                                    float(cap_max_score)
                                    * HIGH_SCORE_EVIDENCE_CEILING_RATIO,
                                    "고득점 요구조건 미충족",
                                )
                            if (
                                deterministic_score.get(
                                    "no_satisfied_nonfatal_ceiling_applied"
                                ) is True
                            ):
                                add_ceiling_candidate(
                                    float(cap_max_score)
                                    * NO_SATISFIED_NONFATAL_CEILING_RATIO,
                                    "충족 요건 없는 비치명 답안 상한",
                                )

                        score_evidence = deterministic_score.get(
                            "score_evidence"
                        ) or {}
                        high_score_eligibility = (
                            score_evidence.get(
                                "high_score_eligibility"
                            ) or {}
                            if isinstance(score_evidence, dict)
                            else {}
                        )
                        if (
                            isinstance(high_score_eligibility, dict)
                            and high_score_eligibility.get("eligible")
                            is False
                        ):
                            eff_vol_cap = high_score_eligibility.get("effective_ceiling")
                            vol_ceiling = (
                                eff_vol_cap
                                if isinstance(eff_vol_cap, (int, float))
                                and not isinstance(eff_vol_cap, bool)
                                else high_score_eligibility.get("ceiling_when_ineligible")
                            )
                            volume_meta = (
                                score_evidence.get("volume") or {}
                                if isinstance(score_evidence, dict)
                                else {}
                            )
                            ascii_count = high_score_eligibility.get(
                                "ascii_equivalent_count",
                                volume_meta.get("ascii_equivalent_count")
                                if isinstance(volume_meta, dict)
                                else None,
                            )
                            min_ascii = high_score_eligibility.get(
                                "minimum_ascii_equivalent_count"
                            )
                            depth_ev = (
                                high_score_eligibility.get("depth_evidence")
                                or (
                                    score_evidence.get("depth_evidence")
                                    if isinstance(score_evidence, dict)
                                    else None
                                )
                                or {}
                            )
                            missing_items = (
                                list(depth_ev.get("missing_items") or [])
                                if isinstance(depth_ev, dict)
                                else []
                            )
                            present_items = (
                                list(depth_ev.get("present_items") or [])
                                if isinstance(depth_ev, dict)
                                else []
                            )
                            detail_parts = []
                            if (
                                isinstance(ascii_count, (int, float))
                                and not isinstance(ascii_count, bool)
                                and isinstance(min_ascii, (int, float))
                                and not isinstance(min_ascii, bool)
                            ):
                                detail_parts.append(
                                    f"ASCII 환산 {int(ascii_count)}자/{int(min_ascii)}자"
                                )
                            if missing_items:
                                detail_parts.append(f"미포함: {'·'.join(missing_items)}")
                            if present_items:
                                detail_parts.append(f"확인: {'·'.join(present_items)}")
                            vol_label = "분량 고득점 증거 미충족"
                            if detail_parts:
                                vol_label += ": " + ", ".join(detail_parts)
                            add_ceiling_candidate(
                                vol_ceiling,
                                vol_label,
                            )
                        elif (
                            not isinstance(high_score_eligibility, dict)
                            or high_score_eligibility.get("eligible") is not True
                        ):
                            add_ceiling_candidate(
                                deterministic_score.get(
                                    "high_score_ineligible_ceiling"
                                ),
                                "고득점 증거 기준 미충족",
                            )

                        binding_reasons = list(dict.fromkeys(
                            label
                            for ceiling, label in ceiling_candidates
                            if math.isclose(
                                ceiling,
                                float(applied_ceiling),
                                abs_tol=0.01,
                            )
                        ))
                        if binding_reasons:
                            reasons.append(
                                f"ceiling {_display_score(applied_ceiling)}점 적용"
                                f" ({', '.join(binding_reasons)})"
                            )
                        else:
                            reasons.append(
                                f"ceiling {_display_score(applied_ceiling)}점 적용"
                                " (상한 원인 metadata가 없거나 일치하지 않음)"
                            )

                difficulty_ceiling = parsed.get(
                    "difficulty_ceiling_evaluation"
                ) or {}
                if isinstance(difficulty_ceiling, dict) and (
                    difficulty_ceiling.get("cap_applied") is True
                ):
                    difficulty_cap = difficulty_ceiling.get("capped_score")
                    difficulty_original = difficulty_ceiling.get(
                        "original_score"
                    )
                    if (
                        isinstance(difficulty_cap, (int, float))
                        and not isinstance(difficulty_cap, bool)
                        and math.isfinite(float(difficulty_cap))
                        and isinstance(difficulty_original, (int, float))
                        and not isinstance(difficulty_original, bool)
                        and math.isfinite(float(difficulty_original))
                        and float(difficulty_original) > float(difficulty_cap)
                        and math.isclose(
                            final_total,
                            float(difficulty_cap),
                            abs_tol=0.01,
                        )
                    ):
                        cap_reason = str(
                            difficulty_ceiling.get("reason") or ""
                        ).strip()
                        reasons.append(
                            "난이도 ceiling "
                            f"{_display_score(difficulty_cap)}점 적용"
                            + (f": {cap_reason}" if cap_reason else "")
                        )

                if not reasons:
                    reasons.append(
                        "적용 floor/ceiling 사유 metadata가 없거나 "
                        "일치하지 않음"
                    )
                lines.append(
                    f"※ A~E 항목 합계 {_display_score(breakdown_total)}점 -> "
                    f"최종 점수 {_display_score(final_total)}점; "
                    f"조정 사유: {'; '.join(reasons)}"
                )
                if (
                    binding_reasons
                    and isinstance(applied_ceiling, (int, float))
                    and not isinstance(applied_ceiling, bool)
                    and math.isfinite(float(applied_ceiling))
                    and math.isclose(final_total, float(applied_ceiling), abs_tol=0.01)
                    and isinstance(raw_score, (int, float))
                    and not isinstance(raw_score, bool)
                    and float(raw_score) > float(applied_ceiling)
                ):
                    lines.append(
                        f"※ 원점수(항목 합계): {_display_score(breakdown_total)}점"
                        f" | 적용 상한: {_display_score(applied_ceiling)}점"
                        f" | 최종 점수: {_display_score(final_total)}점"
                    )
    lines.append(f"예상 점수대: {score_range}")
    lines.append(f"신뢰도: {confidence}")
    if deterministic_grade:
        reference_state = "보류" if resolution_pending else yn(official_met)
        lines.append(f"문항 참고선(전체 60/100 환산): {official:g}점 ({reference_state})")
        lines.append("실제 합격 여부는 전체 문항 점수로 판단합니다.")
    else:
        lines.append(f"공식 합격선: {official:g}점 ({yn(official_met)})")
    lines.append(f"실전 목표선: {practical:g}점 ({'보류' if resolution_pending else yn(practical_met)})")
    lines.append(f"고득점 기준: {high:g}점 ({'보류' if resolution_pending else yn(high_met)})")
    if deterministic_grade:
        verdict_labels = {
            "NEEDS_CORRECTION": "핵심 기술 오류 보완 필요",
            "HIGH_SCORE": "고득점권",
            "PRACTICAL_TARGET": "실전 목표 달성",
            "PASS": "문항 참고선 이상",
            "FAIL": "문항 참고선 미달",
            "REVIEW_REQUIRED": "의미 해석 검토 필요(잠정 점수)",
        }
        lines.append(
            f"판정: {verdict_labels.get(str(parsed.get('verdict')), parsed.get('verdict'))}"
        )
    lines.append("")

    rater_summary = parsed.get("rater_summary")
    cap_eval = parsed.get("difficulty_ceiling_evaluation") or {}

    if rater_summary and cap_eval.get("cap_applied"):
        display_rater_summary = str(rater_summary)

        # rater_summary is assembled before difficulty ceiling is applied.
        # Therefore its weighted score is a pre-ceiling score, not the final score.
        display_rater_summary = display_rater_summary.replace(
            "최종 가중 점수는",
            "ceiling 적용 전 가중 점수는",
        )

        display_rater_summary += (
            f" 난이도 ceiling 적용 후 최종 점수는 {total}/{max_score:g}점입니다."
        )
    else:
        display_rater_summary = rater_summary

    if display_rater_summary and display_rater_summary != summary:
        lines.append(f"3인 채점 요약: {display_rater_summary}")
        lines.append("")

    lines.append(f"총평: {summary}")
    lines.append("")

    if deterministic_grade:
        requirement_summary = parsed.get("requirement_summary") or {}
        lines.append("[결정론적 요구 판정]")
        lines.append(
            "- "
            + " · ".join(
                f"{key} {requirement_summary.get(key, 0)}"
                for key in ("SATISFIED", "PARTIAL", "WRONG", "MISSING", "UNRESOLVED")
            )
        )
        findings = (
            parsed.get("logic_check_evaluation", {}).get("findings") or []
        )
        for finding in findings:
            message = str(finding.get("message") or "").strip()
            if message:
                lines.append(f"- [{finding.get('severity', 'error')}] {message}")
        requirement_rows = parsed.get("requirements") or []
        pass_gaps = [
            str(row.get("requirement_id") or "").strip()
            for row in requirement_rows
            if isinstance(row, dict)
            and row.get("pass_required")
            and row.get("status") != "SATISFIED"
            and str(row.get("requirement_id") or "").strip()
        ]
        missing_ids = [
            str(row.get("requirement_id") or "").strip()
            for row in requirement_rows
            if isinstance(row, dict)
            and row.get("status") == "MISSING"
            and str(row.get("requirement_id") or "").strip()
        ]
        if pass_gaps:
            lines.append("- 합격 필수 보완: " + ", ".join(pass_gaps[:5]))
        if missing_ids:
            suffix = f" 외 {len(missing_ids) - 5}개" if len(missing_ids) > 5 else ""
            lines.append("- 누락 요구: " + ", ".join(missing_ids[:5]) + suffix)
        resolution_review = parsed.get("resolution_review") or {}
        if resolution_review.get("required"):
            if resolution_review.get("reason") == "question_scope_incomplete":
                diagnostics = (
                    parsed.get("question_scope_evaluation", {}).get("diagnostics") or []
                )
                uncovered = list(dict.fromkeys(
                    facet
                    for diagnostic in diagnostics
                    if diagnostic.get("status") == "INCOMPLETE_COMPOSITE_SCOPE"
                    for facet in diagnostic.get("unrepresented_facets", [])
                ))
                facet_labels = {
                    "principle": "원리", "comparison": "비교", "impact": "영향",
                    "accuracy_factors": "정확도 요인",
                    "improvement_methods": "개선·저감 대책",
                    "field_application": "현장 적용", "calculation": "계산·관계식",
                }
                uncovered_text = ", ".join(
                    facet_labels.get(facet, facet) for facet in uncovered
                )
                lines.append(
                    "- 문항 요구 범위 보류: 승인된 Fact Anchor로 확인하지 못한 요구"
                    + (f" ({uncovered_text})" if uncovered_text else "가 있음")
                )
            else:
                lines.append(
                    "- 의미 해석 보류: "
                    + ", ".join(resolution_review.get("requirement_ids") or [])
                )
        recall_diagnostic = parsed.get("evidence_recall_diagnostic") or {}
        if recall_diagnostic.get("warning"):
            lines.append(
                "- [점검 필요] LOW_EVIDENCE_RECALL: 표현 해석 미해결과 "
                "다수 누락이 동시에 검출되어 evidence recall 점검이 필요합니다."
            )
        has_rbd_diagnostics = any(
            bool(parsed.get(key))
            for key in (
                "excluded_unrequested_anchors",
                "question_alignment_evaluation",
                "analysis_to_action_linkage_evaluation",
                "technical_precision_findings",
            )
        )
        if has_rbd_diagnostics:
            excluded_anchors = [
                str(a).strip() for a in (parsed.get("excluded_unrequested_anchors") or []) if str(a).strip()
            ]
            if excluded_anchors:
                lines.append("- 문항 비관련 제외(감점 제외): " + ", ".join(excluded_anchors))
            qa_eval = parsed.get("question_alignment_evaluation") or {}
            qa_metrics = qa_eval.get("alignment_metrics") or {}
            if qa_metrics:
                covered = [
                    _DEMAND_LABELS.get(str(d), str(d))
                    for d in (qa_metrics.get("covered_demands") or [])
                    if str(d).strip()
                ]
                missing = [
                    _DEMAND_LABELS.get(str(d), str(d))
                    for d in (qa_metrics.get("missing_demands") or [])
                    if str(d).strip()
                ]
                covered_text = ", ".join(covered) if covered else "없음"
                missing_text = ", ".join(missing) if missing else "없음"
                core_ratio = float(qa_metrics.get("core_volume_ratio") or 0.0)
                periph_ratio = float(qa_metrics.get("peripheral_volume_ratio") or 0.0)
                lines.append(
                    f"- [문제 vs 답안 키워드 대응] 반영: {covered_text} / 누락: {missing_text} "
                    f"(핵심 {core_ratio:.0%} · 주변지식 {periph_ratio:.0%})"
                )
            lnk_eval = parsed.get("analysis_to_action_linkage_evaluation") or {}
            lnk_stages = lnk_eval.get("linkage_stages") or {}
            if lnk_stages:
                mark = lambda v: "O" if v else "X"
                lines.append(
                    f"- [분석→판단→행동 구조] {lnk_eval.get('status')}({lnk_eval.get('evidence_level')}) — "
                    f"분석:{mark(lnk_stages.get('analysis_stage'))} · "
                    f"판단:{mark(lnk_stages.get('decision_stage'))} · "
                    f"행동:{mark(lnk_stages.get('action_stage'))} · "
                    f"연결:{mark(lnk_stages.get('explicit_chain_link'))}"
                )
            for finding in parsed.get("technical_precision_findings") or []:
                if isinstance(finding, dict):
                    lbl = str(finding.get("label") or finding.get("code") or "기술 정확성").strip()
                    msg = str(finding.get("message") or "").strip()
                    if msg:
                        lines.append(f"- [기술 정확성 점검] {lbl}: {msg}")
            four_cat = summarize_four_category_deductions(parsed)
            four_cat_entries = [
                (idx, title, four_cat.get(key) or [])
                for idx, (key, title) in enumerate(
                    (
                        ("factual_errors", "사실관계 오류"),
                        ("missing_requirements", "문제 요구사항 누락"),
                        ("logic_flow_gaps", "논리 전개 부족"),
                        ("pe_perspective_gaps", "기술사 관점·문제 중심성 부족"),
                    ),
                    start=1,
                )
                if four_cat.get(key)
            ]
            if four_cat_entries:
                lines.append("- [감점 사유 4분류]")
                for idx, title, items in four_cat_entries:
                    lines.append(f"  ({idx}) {title}: " + " / ".join(items))
        lines.append("")

    rater_results = parsed.get("rater_results") or parsed.get("raters") or []
    if rater_results:
        if cap_eval.get("cap_applied"):
            lines.append(
                "※ 아래 3인 채점위원 평가는 난이도 ceiling 적용 전 "
                "의미 평가입니다. 최종 점수에는 실제 적용된 ceiling이 "
                "반영되었습니다."
            )
        lines.append("[3인 채점위원 점수]")
        for r in rater_results:
            name = pick(r.get("rater_name"), r.get("name"), r.get("id"), default="채점자")
            r_total = pick(r.get("total_score"), r.get("score"), default=total)
            r_max = pick(r.get("max_score"), default=max_score)

            r_official = pick(r.get("official_pass_score"), default=official)
            r_practical = pick(r.get("practical_target_score"), default=practical)
            r_high = pick(r.get("high_score_target"), default=high)

            r_official_met = r.get("official_pass_met", float(r_total) >= float(r_official))
            r_practical_met = r.get("practical_target_met", float(r_total) >= float(r_practical))
            r_high_met = r.get("high_score_met", float(r_total) >= float(r_high))

            if not pass_allowed:
                r_official_met = False
                r_practical_met = False
                r_high_met = False
            elif not strong_allowed:
                r_high_met = False

            perspective = pick(
                r.get("perspective"),
                r.get("comment"),
                r.get("reason"),
                r.get("character"),
                default=""
            )

            lines.append(f"- {name}: {r_total}/{float(r_max):g}")
            lines.append(f"  공식 {float(r_official):g}점: {yn(r_official_met)}")
            lines.append(f"  실전 {float(r_practical):g}점: {yn(r_practical_met)}")
            lines.append(f"  고득점 {float(r_high):g}점: {yn(r_high_met)}")
            if perspective:
                lines.append(f"  관점: {perspective}")
        lines.append("")

    breakdown = parsed.get("breakdown") or parsed.get("items") or []
    if breakdown:
        lines.append("[항목별 평균 점수]")
        for b in breakdown:
            item = pick(b.get("item"), b.get("name"), b.get("criterion"), default="항목")
            score = pick(b.get("score"), default=0)
            bmax = pick(b.get("max"), b.get("max_score"), b.get("points"), default="")
            reason = pick(b.get("reason"), b.get("comment"), default="")

            if bmax != "":
                try:
                    lines.append(f"- {item}: {_display_score(score)}/{float(bmax):g}")
                except Exception:
                    lines.append(f"- {item}: {score}/{bmax}")
            else:
                lines.append(f"- {item}: {_display_score(score)}")

            if reason:
                lines.append(f"  사유: {reason}")
        lines.append("")

    has_logic_fatal = _logic_check_has_fatal(parsed)

    strengths = _filter_strengths_for_logic_check(
        parsed.get("strengths") or [],
        has_logic_fatal
    )
    if strengths:
        lines.append("[장점]")
        for x in strengths:
            lines.append(f"- {x}")
        lines.append("")

    logic_items, logic_has_fatal = _logic_check_display_items(parsed)
    if logic_items:
        lines.append("[Logic Check 검증]")
        if logic_has_fatal:
            lines.append("- mode: fatal")
            lines.append("- 판정: THEORY_CORE 핵심 이론 오류로 최종 cap 후보")
        else:
            lines.append("- mode: warn")
            lines.append("- 판정: 치명 오류는 아니지만 보완 필요")

        for item in logic_items:
            severity = item.get("severity", "warn")
            message = item.get("message", "")
            if message:
                lines.append(f"- [{severity}] {message}")
        lines.append("")

    weaknesses = _filter_weaknesses_for_logic_check(
        parsed.get("weaknesses") or [],
        bool(logic_items)
    )
    if weaknesses:
        lines.append("[약점]")
        for x in weaknesses:
            lines.append(f"- {x}")
        lines.append("")

    missing = parsed.get("missing_keywords") or parsed.get("missing_points") or []
    if missing:
        lines.append("[누락/보완 키워드]")
        for x in missing:
            lines.append(f"- {x}")
        lines.append("")

    advice = _filter_advice_for_logic_check(
        parsed.get("rewrite_advice") or parsed.get("improvement_advice") or [],
        bool(logic_items)
    )
    if advice:
        lines.append("[보완 방향]")
        for x in advice:
            lines.append(f"- {x}")
        lines.append("")

    focus = parsed.get("next_practice_focus") or []
    if focus:
        lines.append("[다음 연습 포인트]")
        for x in focus:
            lines.append(f"- {x}")

    return "\n".join(lines).strip()


# === qtype coverage display helper ===
def _qtype_find_grade_for_display(args, kwargs):
    candidates = []

    candidates.extend(kwargs.values())
    candidates.extend(args)

    for obj in candidates:
        if isinstance(obj, dict) and (
            "total_score" in obj
            or "question_type_coverage_summary" in obj
            or "question_type_coverage_score_adjustment" in obj
            or "question_type_v2" in obj
        ):
            return obj

    return None

def _qtype_short_join(values, limit=3):
    if not isinstance(values, list):
        return ""

    cleaned = [str(x).strip() for x in values if str(x).strip()]
    if not cleaned:
        return ""

    shown = cleaned[:limit]
    suffix = ""
    if len(cleaned) > limit:
        suffix = f" 외 {len(cleaned) - limit}개"

    return ", ".join(shown) + suffix

def _format_question_type_coverage_display(grade):
    if not isinstance(grade, dict):
        return ""

    from grading.scoring.verdict_consistency import (
        enforce_final_decision_consistency,
    )

    grade = enforce_final_decision_consistency(
        grade
    )

    qtype_v2 = grade.get("question_type_v2")
    coverage_summary = grade.get("question_type_coverage_summary")
    evaluation_ledger = grade.get(
        "canonical_evaluation_ledger"
    )
    adjustment = grade.get("question_type_coverage_score_adjustment")
    explicit_cap = grade.get("explicit_requirement_cap_evaluation")

    if not isinstance(qtype_v2, dict):
        qtype_v2 = {}

    if not isinstance(coverage_summary, dict):
        coverage_summary = {}

    if not isinstance(evaluation_ledger, dict):
        evaluation_ledger = {}

    if not isinstance(adjustment, dict):
        adjustment = {}

    if not isinstance(explicit_cap, dict):
        explicit_cap = {}

    question_type = (
        coverage_summary.get("question_type")
        or qtype_v2.get("question_type")
        or grade.get("question_type")
    )
    name_ko = coverage_summary.get("name_ko") or qtype_v2.get("name_ko")
    overall = coverage_summary.get("overall_coverage")

    c_missing = coverage_summary.get("c_fact_focus_missing_text")
    d_missing = coverage_summary.get("d_field_judgement_focus_missing_text")
    missing_sub = coverage_summary.get("missing_sub_criteria_text")

    total_count = coverage_summary.get("sub_criteria_total", 0)
    present_count = coverage_summary.get("sub_criteria_present", 0)
    partial_count = coverage_summary.get("sub_criteria_partial", 0)
    incorrect_count = coverage_summary.get(
        "sub_criteria_wrong",
        coverage_summary.get(
            "sub_criteria_incorrect",
            0,
        ),
    )
    missing_count = coverage_summary.get("sub_criteria_missing", 0)
    unknown_count = 0

    weighted_score = coverage_summary.get("weighted_coverage_score")
    weighted_percent = coverage_summary.get("weighted_coverage_percent")
    correctness_percent = coverage_summary.get(
        "correctness_coverage_percent",
        weighted_percent,
    )
    mention_percent = coverage_summary.get(
        "mention_coverage_percent"
    )

    partial_criteria = coverage_summary.get("partial_criteria") or []
    incorrect_criteria = (
        coverage_summary.get("wrong_criteria")
        or coverage_summary.get("incorrect_criteria")
        or []
    )
    missing_criteria = coverage_summary.get("missing_criteria") or []

    if evaluation_ledger.get("marker") == (
        "CANONICAL_EVALUATION_LEDGER_V1"
    ):
        ledger_summary = evaluation_ledger.get("summary")
        ledger_rows = evaluation_ledger.get("rows")
        if isinstance(ledger_summary, dict) and isinstance(ledger_rows, list):
            ledger_counts = ledger_summary.get("status_counts")
            if isinstance(ledger_counts, dict):
                total_count = ledger_summary.get("total", 0)
                present_count = ledger_counts.get("correct", 0)
                partial_count = ledger_counts.get("partial", 0)
                incorrect_count = ledger_counts.get("incorrect", 0)
                missing_count = ledger_counts.get("missing", 0)
                unknown_count = ledger_counts.get("unknown", 0)
                if not ledger_summary.get("complete_assessment"):
                    overall = "unknown"
                elif (incorrect_count + missing_count) >= 2:
                    overall = "weak"
                elif (
                    incorrect_count
                    or missing_count
                    or partial_count
                ) and str(overall or "").lower() == "strong":
                    overall = "adequate"
                correctness_percent = ledger_summary.get(
                    "exact_requirement_fulfillment_percent"
                )
                weighted_percent = correctness_percent
                weighted_score = present_count
                partial_criteria = [
                    row.get("requirement_text")
                    for row in ledger_rows
                    if isinstance(row, dict)
                    and row.get("status") == "partial"
                ]
                incorrect_criteria = [
                    row.get("requirement_text")
                    for row in ledger_rows
                    if isinstance(row, dict)
                    and row.get("status") == "incorrect"
                ]
                missing_criteria = [
                    row.get("requirement_text")
                    for row in ledger_rows
                    if isinstance(row, dict)
                    and row.get("status") == "missing"
                ]

    lines = []

    if question_type or name_ko:
        label = name_ko or question_type
        if question_type and name_ko:
            label = f"{name_ko}({question_type})"
        lines.append(f"문제 유형 lens: {label}")

    if overall:
        lines.append(f"전체 판정: {overall}")

    if total_count:
        try:
            if weighted_percent is None:
                raise ValueError("unassessed coverage")
            percent_text = f"{float(weighted_percent):.1f}%"
            score_text = f"{float(weighted_score):g}/{int(total_count)}"
        except (TypeError, ValueError):
            percent_text = "-"
            score_text = "-"

        if mention_percent is not None:
            try:
                lines.append(
                    "요구사항 언급률: "
                    f"{float(mention_percent):.1f}%"
                )
            except (TypeError, ValueError):
                lines.append("요구사항 언급률: -")

        try:
            if correctness_percent is None:
                raise ValueError("unassessed correctness")
            correctness_text = (
                f"{float(correctness_percent):.1f}%"
            )
        except (TypeError, ValueError):
            correctness_text = percent_text

        lines.append(
            "요구사항 정확 충족률: "
            f"{correctness_text} (가중 {score_text})"
        )
        lines.append(
            "상태: "
            f"충족 {present_count} · "
            f"부분 {partial_count} · "
            f"오답 {incorrect_count} · "
            f"누락 {missing_count} · "
            f"미평가 {unknown_count}"
        )

    partial_text = _qtype_short_join(partial_criteria, limit=4)
    incorrect_text = _qtype_short_join(incorrect_criteria, limit=4)
    missing_text = _qtype_short_join(missing_criteria, limit=4)

    if partial_text:
        lines.append(f"부분 충족: {partial_text}")

    if incorrect_text:
        lines.append(f"오답 응답: {incorrect_text}")

    if missing_text:
        lines.append(f"누락: {missing_text}")
    elif missing_sub:
        lines.append(f"부족한 세부 범주: {missing_sub}")

    if c_missing:
        lines.append(f"C항목 보완 필요: {c_missing}")

    if d_missing:
        lines.append(f"D항목 보완 필요: {d_missing}")

    incorrect_requirements = explicit_cap.get(
        "incorrect_requirements"
    ) or []

    incorrect_requirement_text = _qtype_short_join(
        incorrect_requirements,
        limit=4,
    )

    if incorrect_requirement_text:
        lines.append(
            "명시적 핵심 요구 오답 응답: "
            f"{incorrect_requirement_text}"
        )

    if explicit_cap.get("triggered"):
        missing_requirements = explicit_cap.get(
            "missing_requirements"
        ) or []

        missing_text = _qtype_short_join(
            missing_requirements,
            limit=4,
        )

        if missing_text:
            lines.append(
                f"명시적 핵심 요구 누락: {missing_text}"
            )

        b_cap = explicit_cap.get("b_cap")
        total_cap = explicit_cap.get("total_cap")

        if b_cap is not None and total_cap is not None:
            lines.append(
                f"요구 누락 상한: B≤{b_cap:g}/6, "
                f"총점≤{total_cap:g}/25"
            )

    if adjustment:
        mode = adjustment.get("mode")
        penalty = adjustment.get("recommended_penalty")
        applied = adjustment.get("applied")

        if "recommended_penalty" in adjustment:
            penalty_value = None
            if not isinstance(penalty, bool):
                try:
                    _penalty_candidate = float(penalty)
                except (
                    TypeError,
                    ValueError,
                    OverflowError,
                ):
                    _penalty_candidate = None

                if (
                    _penalty_candidate is not None
                    and math.isfinite(_penalty_candidate)
                ):
                    penalty_value = _penalty_candidate

            if penalty_value is None:
                lines.append(
                    "권고 감점: 확인 불가"
                )
            elif penalty_value > 0:
                if mode == "strict" and applied:
                    lines.append(f"coverage 보정 적용: -{penalty_value:g}점")
                else:
                    lines.append(f"coverage 보정 후보: -{penalty_value:g}점, mode={mode}")

    if not lines:
        return ""

    return "\n\n[요구사항 충족도]\n" + "\n".join(f"- {line}" for line in lines)

def format_result(*args, **kwargs):
    text = _format_result_core(*args, **kwargs)

    grade = _qtype_find_grade_for_display(args, kwargs)
    extra = _format_question_type_coverage_display(grade)

    if not extra:
        return text

    if not isinstance(text, str):
        return text

    if "[요구사항 충족도]" in text:
        return text

    return text.rstrip() + extra

