"""Structured 5-section learner-facing grading report formatter.

Produces the 5-section diagnostic report:
1. 답안지 원문
2. 채점기 판단 (요구사항별 SATISFIED / PARTIAL / WRONG / MISSING / UNRESOLVED 판정과 근거)
3. 틀린 부분 및 감점 사유 (답안 원문 문장과 오류/누락 연결)
4. 보완 부분 (부족한 개념, 정확한 기술 내용, 보완 문장/수식, 현장 적용 내용)
5. 최종 점수 (A/B/C/D/E, 총점, 변경 전후 비교 및 근거)
"""

from __future__ import annotations

from typing import Any, Mapping

from grading.evidence.rbd_importance_redundancy_anchor_policy import RIR_REQUIREMENT_META
from grading.evidence.thermocouple_cjc_anchor_policy import TC_CJC_REQUIREMENT_META

_REQUIREMENT_META: dict[str, dict[str, str]] = {
    **TC_CJC_REQUIREMENT_META,
    **RIR_REQUIREMENT_META,
}

_DEMAND_LABELS: dict[str, str] = {
    "importance_analysis": "부품 중요도 분석",
    "necessity_purpose": "중요도 분석 필요성·목적",
    "result_utilization_priority": "분석 결과 활용·우선순위",
    "improvement_redundancy": "신뢰도 개선·중복설계",
    "rbd_procedure": "RBD 작성 절차",
}


def summarize_four_category_deductions(grade: Mapping[str, Any]) -> dict[str, list[str]]:
    """Group diagnostic deduction reasons into 4 non-scoring learner feedback categories."""
    factual_errors: list[str] = []
    missing_requirements: list[str] = []
    logic_flow_gaps: list[str] = []
    pe_perspective_gaps: list[str] = []

    requirements = list(grade.get("requirements") or [])
    mention_only_codes: list[str] = []

    for row in requirements:
        if not isinstance(row, Mapping):
            continue
        req_id = str(row.get("requirement_id") or "").strip()
        status = str(row.get("status") or "").strip()
        meta = _REQUIREMENT_META.get(req_id, {})
        code = meta.get("code") or req_id
        label = meta.get("label") or req_id

        if status == "WRONG":
            factual_errors.append(f"[{code}] {label}")
        elif status == "MISSING" and req_id not in {
            "rir_08_question_alignment",
            "rir_09_analysis_to_action_linkage",
        }:
            missing_requirements.append(f"[{code}] {label}")
        elif (
            status == "PARTIAL"
            and str(row.get("evidence_level") or "") == "MENTION"
            and req_id not in {"rir_08_question_alignment", "rir_09_analysis_to_action_linkage"}
        ):
            mention_only_codes.append(f"[{code}] {label}")

    for finding in grade.get("technical_precision_findings") or []:
        if not isinstance(finding, Mapping):
            continue
        lbl = str(finding.get("label") or finding.get("code") or "기술 정확성 오류").strip()
        msg = str(finding.get("message") or "").strip()
        factual_errors.append(f"{lbl}: {msg}" if msg else lbl)

    qa_eval = grade.get("question_alignment_evaluation") or {}
    qa_metrics = qa_eval.get("alignment_metrics") or {}
    missing_demands = [
        _DEMAND_LABELS.get(str(d), str(d))
        for d in (qa_metrics.get("missing_demands") or [])
        if str(d).strip()
    ]
    if missing_demands:
        missing_requirements.append("미충족 문항 요구 축: " + ", ".join(missing_demands))

    lnk_eval = grade.get("analysis_to_action_linkage_evaluation") or {}
    lnk_status = str(lnk_eval.get("status") or "").strip()
    if lnk_eval and lnk_status != "SATISFIED":
        stages = lnk_eval.get("linkage_stages") or {}
        missing_stages = [
            name
            for flag_key, name in (
                ("analysis_stage", "정량·구조 중요도 분석"),
                ("decision_stage", "의사결정·우선순위 근거"),
                ("action_stage", "개선·중복 수단"),
                ("explicit_chain_link", "분석→판단→행동 인과 연결"),
            )
            if not stages.get(flag_key)
        ]
        if missing_stages:
            logic_flow_gaps.append(
                f"분석→판단→행동 연결 미흡 ({', '.join(missing_stages)} 보완 필요)"
            )
    if mention_only_codes:
        logic_flow_gaps.append("단순 언급(MENTION) 수준 항목: " + ", ".join(mention_only_codes))

    if qa_metrics.get("knowledge_centric_drift"):
        core_ratio = float(qa_metrics.get("core_volume_ratio") or 0.0)
        periph_ratio = float(qa_metrics.get("peripheral_volume_ratio") or 0.0)
        pe_perspective_gaps.append(
            f"개념 부족보다 문제 중심 사고 부족 (핵심 비중 {core_ratio:.0%} · 주변 지식 비중 {periph_ratio:.0%}; '이 내용이 문제 풀이에 직접 필요한가?' 점검 필요)"
        )

    bd = _breakdown_map(grade)
    if "D_engineering_judgment" in bd and bd["D_engineering_judgment"][0] < 1.5:
        pe_perspective_gaps.append(
            "공학적 판단 근거(D) 부족 (선정 기준·운전 조건·트레이드오프 보완 필요)"
        )

    return {
        "factual_errors": factual_errors,
        "missing_requirements": missing_requirements,
        "logic_flow_gaps": logic_flow_gaps,
        "pe_perspective_gaps": pe_perspective_gaps,
    }


def _breakdown_map(grade: Mapping[str, Any]) -> dict[str, tuple[float, float]]:
    out: dict[str, tuple[float, float]] = {}
    for row in grade.get("breakdown") or []:
        item = str(row.get("item") or "").strip()
        if item:
            out[item] = (
                float(row.get("score") or 0.0),
                float(row.get("max_score") or 0.0),
            )
    if not out:
        det = (grade.get("deterministic_score") or {}).get("score_breakdown") or {}
        maxes = {
            "A_structure": 3.0,
            "B_requirement_completeness": 6.0,
            "C_fact_correctness": 8.0,
            "D_engineering_judgment": 6.0,
            "E_linkage": 2.0,
        }
        for key, maximum in maxes.items():
            if key in det:
                out[key] = (float(det[key]), maximum)
    return out


def _status_reason(row: Mapping[str, Any], meta: Mapping[str, str]) -> str:
    status = str(row.get("status") or "")
    evidence = str(row.get("evidence_text") or "").strip()
    label = meta.get("label") or str(row.get("requirement_id") or "")
    if status == "SATISFIED":
        return f"핵심 기준 충족 (근거: \"{evidence}\")" if evidence else "핵심 기준 충족"
    if status == "PARTIAL":
        return (
            f"관련 개념을 언급했으나 세부 원리·수식 또는 적용 설명이 부족함 (근거: \"{evidence}\")"
            if evidence
            else f"{label} 관련 표현이 부분적으로 확인되었으나 설명 깊이가 부족함"
        )
    if status == "WRONG":
        return (
            f"기술적 오류 확인 (작성 문장: \"{evidence}\") — {meta.get('accurate_fact') or '정확한 원리와 상충'}"
            if evidence
            else f"{label} 관련 기술적 오류가 확인됨"
        )
    if status == "UNRESOLVED":
        spans = row.get("ocr_uncertainty_spans") or []
        raw = str(spans[0].get("text") or "").strip() if spans else evidence
        return (
            f"OCR 판독 불확실(원본 이미지 재확인 필요, 대상: \"{raw}\")"
            if raw
            else "OCR 판독 불확실 또는 의미 해석 보류(원본 확인 필요)"
        )
    return f"답안에서 {label} 관련 내용이 확인되지 않음(누락)"


def format_structured_grade_report(
    grade: Mapping[str, Any],
    *,
    question_text: str,
    answer_text: str,
    previous_grade: Mapping[str, Any] | None = None,
    change_reason: str | None = None,
) -> str:
    """Format a deterministic grade dict into the 5-section structured report."""
    lines: list[str] = []

    # ① 답안지 원문
    lines.append("## ① 답안지 원문")
    lines.append("")
    lines.append(f"문제: {question_text.strip()}")
    lines.append("")
    lines.append(answer_text.strip())
    lines.append("")

    # ② 채점기 판단
    lines.append("## ② 채점기 판단")
    lines.append("")
    req_summary = grade.get("requirement_summary") or {}
    lines.append(
        "- 요구사항 판정 요약: "
        + " · ".join(
            f"{k} {req_summary.get(k, 0)}"
            for k in ("SATISFIED", "PARTIAL", "WRONG", "MISSING", "UNRESOLVED")
        )
    )
    requirements = list(grade.get("requirements") or [])
    for row in requirements:
        req_id = str(row.get("requirement_id") or "")
        meta = _REQUIREMENT_META.get(req_id, {})
        code = meta.get("code") or req_id
        label = meta.get("label") or req_id
        status = str(row.get("status") or "")
        level = str(row.get("evidence_level") or "").strip()
        level_tag = f" (수준: {level})" if level else ""
        reason = _status_reason(row, meta)
        lines.append(f"- [{code}] {label}: **{status}**{level_tag} — {reason}")

    asr_candidates = list((grade.get("asr_normalization_candidates") or {}).get("candidates") or [])
    if asr_candidates:
        lines.append("- 음성인식/표기 정규화 후보 기록:")
        for cand in asr_candidates:
            span = cand.get("source_span") or {}
            lines.append(
                f"  - 원문 `{cand.get('raw_text')}` [{span.get('start')}:{span.get('end')}]"
                f" → 후보 `{cand.get('normalized_candidate')}`"
                f" (신뢰도 {cand.get('confidence')}, 판정 {cand.get('decision')}: {cand.get('reason')})"
            )

    excluded_anchors = list(grade.get("excluded_unrequested_anchors") or [])
    if excluded_anchors:
        lines.append("- 문항 비관련 제외 항목(감점 제외): " + ", ".join(excluded_anchors))

    qa_eval = grade.get("question_alignment_evaluation") or {}
    qa_metrics = qa_eval.get("alignment_metrics") or {}
    if qa_metrics:
        lines.append(
            f"- [문제 대응도 진단] 요구 대응률 {float(qa_metrics.get('demand_coverage_ratio') or 0.0):.0%}, "
            f"핵심 내용 비중 {float(qa_metrics.get('core_volume_ratio') or 0.0):.0%}, "
            f"주변 지식 비중 {float(qa_metrics.get('peripheral_volume_ratio') or 0.0):.0%}"
        )

    score_evidence = (grade.get("deterministic_score") or {}).get("score_evidence") or {}
    d_reason = (score_evidence.get("engineering_judgment") or {}).get("reason")
    e_reason = (score_evidence.get("linkage") or {}).get("reason")
    if d_reason:
        lines.append(f"- [D 기술적 판단 근거] {d_reason}")
    if e_reason:
        lines.append(f"- [E 논리적 연계 근거] {e_reason}")
    lines.append("")

    # ③ 틀린 부분 및 감점 사유
    lines.append("## ③ 틀린 부분 및 감점 사유")
    lines.append("")
    deduction_rows = [
        row for row in requirements
        if str(row.get("status") or "") in {"WRONG", "PARTIAL", "MISSING", "UNRESOLVED"}
    ]
    precision_findings = list(grade.get("technical_precision_findings") or [])
    has_diagnostic_context = any(
        bool(grade.get(k))
        for k in (
            "question_alignment_evaluation",
            "analysis_to_action_linkage_evaluation",
            "technical_precision_findings",
            "excluded_unrequested_anchors",
        )
    )
    if has_diagnostic_context:
        four_cat = summarize_four_category_deductions(grade)
        four_cat_lines: list[str] = []
        for idx, (key, title) in enumerate(
            (
                ("factual_errors", "사실관계 오류"),
                ("missing_requirements", "문제 요구사항 누락"),
                ("logic_flow_gaps", "논리 전개 부족"),
                ("pe_perspective_gaps", "기술사 관점·문제 중심성 부족"),
            ),
            start=1,
        ):
            items = four_cat.get(key) or []
            if items:
                four_cat_lines.append(f"- ({idx}) {title}: " + " / ".join(items))
        if four_cat_lines:
            lines.append("### 감점 사유 4분류 요약")
            lines.extend(four_cat_lines)
            lines.append("")
    if not deduction_rows and not precision_findings:
        lines.append("- 확인된 요구사항 감점 항목 없음.")
    else:
        for row in deduction_rows:
            req_id = str(row.get("requirement_id") or "")
            meta = _REQUIREMENT_META.get(req_id, {})
            code = meta.get("code") or req_id
            label = meta.get("label") or req_id
            status = str(row.get("status") or "")
            evidence = str(row.get("evidence_text") or "").strip()
            if status == "WRONG":
                axis = "C 사실 정확성 감점 (기술적 오류)"
                detail = (
                    f"작성 문장: \"{evidence}\" → {meta.get('accurate_fact') or '정확한 공학 원리와 불일치'}"
                    if evidence
                    else meta.get("accurate_fact") or "정확한 공학 원리와 불일치"
                )
            elif status == "PARTIAL":
                axis = "B 요구사항 충족도 부분 감점 (설명 구체성 부족)"
                detail = (
                    f"작성 문장: \"{evidence}\" → {meta.get('missing_concept') or '세부 원리·조건 보완 필요'}"
                    if evidence
                    else meta.get("missing_concept") or "세부 원리·조건 보완 필요"
                )
            elif status == "UNRESOLVED":
                axis = "OCR 판독 불확실(오답 확정 보류)"
                spans = row.get("ocr_uncertainty_spans") or []
                raw = str(spans[0].get("text") or "").strip() if spans else evidence
                detail = f"판독 불명확 문구: \"{raw}\" → 원본 이미지 재확인 필요"
            else:
                axis = "B 요구사항 충족도 감점 (내용 누락)"
                detail = meta.get("missing_concept") or f"{label} 내용 누락"
            lines.append(f"- [{code}] {label} ({status} / {axis}): {detail}")
        for finding in precision_findings:
            ev = str(finding.get("evidence_text") or "").strip()
            quote_part = f"작성 문장: \"{ev}\" → " if ev else ""
            lines.append(
                f"- [기술 정확성 점검: {finding.get('label')}] {quote_part}{finding.get('message')}"
            )
    lines.append("")

    # ④ 보완 부분
    lines.append("## ④ 보완 부분")
    lines.append("")
    remediation_rows = [
        row for row in deduction_rows
        if str(row.get("status") or "") in {"WRONG", "PARTIAL", "MISSING"}
    ]
    if not remediation_rows:
        lines.append("- 추가 보완이 필요한 핵심 요구사항 없음.")
    else:
        for row in remediation_rows:
            req_id = str(row.get("requirement_id") or "")
            meta = _REQUIREMENT_META.get(req_id, {})
            code = meta.get("code") or req_id
            label = meta.get("label") or req_id
            lines.append(f"### [{code}] {label}")
            lines.append(
                f"- 부족한 개념: {meta.get('missing_concept') or row.get('requirement_text') or label}"
            )
            lines.append(
                f"- 정확한 기술 내용: {meta.get('accurate_fact') or row.get('requirement_text') or label}"
            )
            if meta.get("suggested_expression"):
                lines.append(f"- 보완할 문장 또는 수식: {meta['suggested_expression']}")
            if meta.get("field_application"):
                lines.append(f"- 추가해야 할 현장 적용 내용: {meta['field_application']}")
    lines.append("")

    # ⑤ 최종 점수
    lines.append("## ⑤ 최종 점수")
    lines.append("")
    total = float(grade.get("total_score") or 0.0)
    max_score = float(grade.get("max_score") or 25.0)
    lines.append(f"- 총점: **{total:.2f}/{max_score:g}** (판정: {grade.get('verdict')})")
    bd = _breakdown_map(grade)
    for key in (
        "A_structure",
        "B_requirement_completeness",
        "C_fact_correctness",
        "D_engineering_judgment",
        "E_linkage",
    ):
        if key in bd:
            sc, mx = bd[key]
            lines.append(f"- {key}: {sc:.2f}/{mx:g}")

    if previous_grade is not None:
        prev_total = float(previous_grade.get("total_score") or 0.0)
        lines.append("")
        lines.append(f"- 변경 전후 총점: {prev_total:.2f}/{max_score:g} → {total:.2f}/{max_score:g}")
        prev_bd = _breakdown_map(previous_grade)
        diffs = []
        for key in (
            "A_structure",
            "B_requirement_completeness",
            "C_fact_correctness",
            "D_engineering_judgment",
            "E_linkage",
        ):
            if key in bd and key in prev_bd and round(bd[key][0], 2) != round(prev_bd[key][0], 2):
                diffs.append(f"{key}: {prev_bd[key][0]:.2f}→{bd[key][0]:.2f}")
        if diffs:
            lines.append("- 항목별 변경: " + ", ".join(diffs))
        if change_reason:
            lines.append(f"- 변경 근거: {change_reason}")

    return "\n".join(lines).strip() + "\n"
