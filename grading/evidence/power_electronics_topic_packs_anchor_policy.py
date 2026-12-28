"""Bounded deterministic relation policies for power electronics Topic Packs.

Covers 40 anchors across 6 packs:
- power_semiconductor_switching_device_characteristics (7 anchors, PSW-E001..E004)
- rectifier_source_inductance_commutation_overlap (7 anchors, RSC-E001..E004)
- power_electronics_waveform_rms_fourier_foundations (5 anchors, PEWF-E001..E003)
- nonisolated_dc_dc_converter_buck_boost_cuk_design (7 anchors, DCDC-E001..E004)
- voltage_source_inverter_half_bridge_three_phase_pwm (7 anchors, VSI-E001..E004)
- renewable_energy_power_conversion_wind_pv_mppt_fuel_cell_ess (7 anchors, REP-E001..E004)
"""

from __future__ import annotations

import re
import unicodedata

PSW_TOPIC_ID = "power_semiconductor_switching_device_characteristics"
RSC_TOPIC_ID = "rectifier_source_inductance_commutation_overlap"
PEWF_TOPIC_ID = "power_electronics_waveform_rms_fourier_foundations"
DCDC_TOPIC_ID = "nonisolated_dc_dc_converter_buck_boost_cuk_design"
VSI_TOPIC_ID = "voltage_source_inverter_half_bridge_three_phase_pwm"
REP_TOPIC_ID = "renewable_energy_power_conversion_wind_pv_mppt_fuel_cell_ess"

_QUOTED_OR_NEGATED = re.compile(
    r'["“”「」『』\'`]|(?:라고|라는)\s*(?:주장|가정|인용|오해|표현|단정|오류|생각|말|보기)|'
    r"틀린\s*(?:주장|예|표현|논리|생각)|잘못된\s*(?:주장|예|표현|논리|생각)|"
    r"오개념|오해|혼동|오기(?:다|이다|이며)|"
    r"(?:금지|해서는\s*안|아니다|아니며|아니라|아니고|아니므로|아닌|않는다|않고|않으며|않아야|"
    r"볼\s*수\s*없|하면\s*안|할\s*수\s*없|불가(?:하다|능)?|부적절|부족하다|무관하지\s*않)"
)

_SHORT_HEADING_PAT = re.compile(
    r"^\s*(?:#{1,4}\s*|\d+[.)]\s*|[ⅠⅡⅢⅣⅤⅥ]+[.)]?\s*)[^.!?。]{1,48}$"
)


def _norm(value: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", value).casefold()).strip()


def _iter_line_spans(answer_text: str) -> list[tuple[int, int, str, str]]:
    rows: list[tuple[int, int, str, str]] = []
    start = 0
    for raw_line in answer_text.splitlines(keepends=True):
        raw_content = raw_line.rstrip("\r\n")
        end = start + len(raw_content)
        norm = _norm(raw_content)
        if norm:
            rows.append((start, end, raw_content, norm))
        start += len(raw_line)
    return rows


def _collect_spans(
    lines: list[tuple[int, int, str, str]],
    pattern: re.Pattern[str],
    *,
    limit: int = 5,
) -> list[dict[str, int]]:
    body_spans: list[dict[str, int]] = []
    heading_spans: list[dict[str, int]] = []
    for start, end, raw, norm in lines:
        if not pattern.search(norm):
            continue
        span = {"start": start, "end": end}
        if _SHORT_HEADING_PAT.match(raw):
            heading_spans.append(span)
        else:
            body_spans.append(span)
    return (body_spans or heading_spans)[:limit]


def _find_wrong_spans(
    lines: list[tuple[int, int, str, str]],
    pattern: re.Pattern[str],
) -> list[dict[str, int]]:
    return [
        {"start": s, "end": e}
        for s, e, raw, norm in lines
        if pattern.search(norm)
        and not (_QUOTED_OR_NEGATED.search(raw) or _QUOTED_OR_NEGATED.search(norm))
    ]


def _judge_anchor(
    answer_text: str,
    *,
    wrong_pat: re.Pattern[str] | None,
    satisfied: bool,
    partial: bool,
    span_pat: re.Pattern[str],
) -> tuple[str, list[dict[str, int]]]:
    lines = _iter_line_spans(answer_text)
    if wrong_pat is not None:
        wrong_spans = _find_wrong_spans(lines, wrong_pat)
        if wrong_spans:
            return "WRONG", wrong_spans
    spans = _collect_spans(lines, span_pat)
    if satisfied:
        return "SATISFIED", spans
    if partial:
        return "PARTIAL", spans
    return "MISSING", []


# ---------------------------------------------------------------------------
# 1. power_semiconductor_switching_device_characteristics (Ch.2)
# ---------------------------------------------------------------------------
def evaluate_psw_a01(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_ideal = bool(re.search(r"이상적?\s*스위치|on.{0,12}v\s*=\s*0|off.{0,12}i\s*=\s*0|손실\s*=\s*0|무손실", full))
    has_cond = bool(re.search(r"도통\s*손실|r_?ds\s*\(on\)|rds\(?on\)?|v_?on\s*·?\s*i_?avg|p_?c", full))
    has_sw = bool(re.search(r"스위칭\s*손실|e_?on|e_?off|p_?sw|트레이드\s*오프|필터", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(r"스위칭\s*주파수.{0,20}(?:높여도|증가해도).{0,20}손실.{0,12}(?:없|0|전혀)"),
        satisfied=sum((has_ideal, has_cond, has_sw)) >= 2 and (has_cond and has_sw),
        partial=any((has_ideal, has_cond, has_sw)),
        span_pat=re.compile(r"이상적?\s*스위치|도통\s*손실|스위칭\s*손실|rds|e_?on|e_?off"),
    )


def evaluate_psw_a02(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_storage = bool(re.search(r"역회복|소수\s*캐리어|저장\s*전하", full))
    has_params = bool(re.search(r"t_?rr|i_?rrm|q_?rr|적분|면적", full))
    has_schottky = bool(re.search(r"쇼트키|schottky|다수\s*캐리어", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(
            r"q_?rr.{0,18}작으려면.{0,24}(?:둘\s*다|모두).{0,18}(?:반드시|항상)\s*작|"
            r"t_?rr\s*만.{0,16}(?:보면|확인하면).{0,16}(?:충분|무관)"
        ),
        satisfied=has_storage and has_params and (has_schottky or bool(re.search(r"q_?rr", full))),
        partial=has_storage or has_params or has_schottky,
        span_pat=re.compile(r"역회복|t_?rr|i_?rrm|q_?rr|쇼트키|저장\s*전하"),
    )


def evaluate_psw_a03(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_un = bool(re.search(r"비제어|다이오드", full))
    has_semi = bool(re.search(r"반제어|scr|triac|유지\s*전류|소호", full))
    has_full = bool(re.search(r"완전\s*제어|gto|mosfet|igbt|bjt", full))
    has_drive = bool(re.search(r"전류\s*제어|전압\s*제어|절연\s*게이트|역\s*게이트", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(
            r"(?:일반\s*)?(?:scr|triac|사이리스터).{0,24}게이트\s*(?:신호|전압)?\s*(?:만|제거|반대).{0,24}(?:즉시|임의|직접)\s*턴\s*오프"
        ),
        satisfied=(has_semi and has_full and (has_un or has_drive)),
        partial=sum((has_un, has_semi, has_full, has_drive)) >= 1,
        span_pat=re.compile(r"비제어|반제어|완전\s*제어|scr|triac|gto|전류\s*제어|전압\s*제어"),
    )


def evaluate_psw_a04(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_mos = bool(re.search(r"mosfet.{0,24}(?:고주파|고속|다수\s*캐리어|smps)", full))
    has_igbt = bool(re.search(r"igbt.{0,28}(?:고전압|대전류|꼬리\s*전류|바이폴라)", full))
    has_sel = bool(re.search(r"선정|비교|달링턴|정격|속도|손실", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(
            r"igbt.{0,24}(?:꼬리\s*전류.{0,10}없|항상.{0,14}mosfet.{0,10}보다.{0,12}(?:고주파|빠르))"
        ),
        satisfied=(has_mos and has_igbt),
        partial=has_mos or has_igbt or has_sel,
        span_pat=re.compile(r"mosfet|igbt|꼬리\s*전류|달링턴|선정|비교"),
    )


def evaluate_psw_a05(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_soa = bool(re.search(r"\bsoa\b|안전\s*동작\s*영역", full))
    has_bounds = bool(re.search(r"정전력|펄스\s*폭|접합\s*온도|열\s*폭주|2차\s*항복|동시", full))
    has_limit = bool(re.search(r"동시.{0,16}(?:인가.{0,10}(?:불가|안|없)|사용.{0,10}(?:불가|안))|600\s*v.{0,12}50\s*a|p\s*=\s*v\s*[×x·*]?\s*i", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(
            r"(?:600\s*v.{0,10}50\s*a|최대\s*(?:정격\s*)?전압.{0,12}최대\s*(?:정격\s*)?전류).{0,30}동시.{0,16}(?:인가|사용)\s*(?:가능|할\s*수\s*있)"
        ),
        satisfied=has_soa and (has_bounds or has_limit),
        partial=has_soa or has_bounds,
        span_pat=re.compile(r"\bsoa\b|안전\s*동작\s*영역|정전력|열\s*폭주|2차\s*항복"),
    )


def evaluate_psw_a06(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_body = bool(re.search(r"바디\s*다이오드|body\s*diode|p.?바디|n.?드리프트", full))
    has_wbg = bool(re.search(r"sic|gan|와이드\s*밴드갭|wbg", full))
    has_caveat = bool(re.search(r"변위\s*전류|역회복|emi|레이아웃|기생|오버슈트|링잉|고온|고주파", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(
            r"바디\s*다이오드.{0,20}역회복.{0,12}(?:전혀\s*없|0)|"
            r"sic\s*쇼트키.{0,26}(?:변위\s*전류|모든\s*(?:스위칭\s*)?과도\s*전류).{0,14}(?:전혀\s*없|0)"
        ),
        satisfied=(has_body and has_wbg) and has_caveat,
        partial=has_body or has_wbg,
        span_pat=re.compile(r"바디\s*다이오드|body\s*diode|sic|gan|와이드\s*밴드갭|변위\s*전류"),
    )


def evaluate_psw_a07(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_drive = bool(re.search(r"게이트\s*구동|게이트\s*저항|게이트\s*전하|데드\s*타임|밀러", full))
    has_therm = bool(re.search(r"방열|열\s*저항|열\s*임피던스|rθ|zθ|접합\s*온도|냉각", full))
    has_prot = bool(re.search(r"스너버|클램프|tvs|크로우바|desaturation|과전류|과전압\s*보호", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(r"스너버.{0,18}(?:만|있으면).{0,22}(?:정격|방열|soa).{0,14}생략"),
        satisfied=sum((has_drive, has_therm, has_prot)) >= 2,
        partial=any((has_drive, has_therm, has_prot)),
        span_pat=re.compile(r"게이트\s*구동|방열|열\s*저항|스너버|클램프|크로우바|데드\s*타임"),
    )


# ---------------------------------------------------------------------------
# 2. rectifier_source_inductance_commutation_overlap (Ch.3)
# ---------------------------------------------------------------------------
def evaluate_rsc_a01(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_ls = bool(re.search(r"전원\s*(?:측\s*)?인덕턴스|누설\s*인덕턴스|배선\s*인덕턴스|l_?s", full))
    has_cont = bool(re.search(r"전류\s*연속|순간적?.{0,12}(?:변하|바뀌|반전).{0,10}(?:못|불가)|di\s*/\s*dt", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(r"전원\s*인덕턴스.{0,20}(?:크면|있으면).{0,20}(?:중첩|겹침).{0,10}(?:사라|없어)"),
        satisfied=has_ls and has_cont,
        partial=has_ls or has_cont,
        span_pat=re.compile(r"인덕턴스|l_?s|전류\s*연속|di\s*/\s*dt"),
    )


def evaluate_rsc_a02(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_sim = bool(re.search(r"동시\s*도통|겹침|겹쳐|중복\s*각|μ", full))
    has_diff = bool(re.search(r"점호\s*(?:지연)?\s*각|α|소호\s*각|β", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(
            r"중복\s*각.{0,14}(?:점호\s*(?:지연)?\s*각|소호\s*각|α|β).{0,14}(?:같다|동일한|동일하다|같은\s*값)"
        ),
        satisfied=has_sim and has_diff,
        partial=has_sim or has_diff,
        span_pat=re.compile(r"동시\s*도통|중복\s*각|점호\s*각|소호\s*각|μ|α|β"),
    )


def evaluate_rsc_a03(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_drop = bool(re.search(r"노치|평균.{0,10}(?:직류\s*)?(?:출력\s*)?전압.{0,12}(?:감소|저하|낮아)", full))
    has_eq = bool(re.search(r"1\s*[-−]\s*2\s*i_?o\s*x_?s|2\s*v_?m\s*/\s*π|1\s*\+\s*cos|단상\s*브리지|3상\s*브리지", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(
            r"(?:커뮤테이션\s*)?중첩.{0,24}평균.{0,12}(?:출력\s*)?전압.{0,14}(?:증가|상승|높아진|커진)|"
            r"단상\s*(?:브리지\s*)?(?:중복각\s*)?(?:공식|식).{0,22}3상\s*브리지.{0,14}(?:그대로|혼용)"
        ),
        satisfied=has_drop and has_eq,
        partial=has_drop or has_eq,
        span_pat=re.compile(r"노치|출력\s*전압.{0,10}(?:감소|저하)|단상\s*브리지|3상\s*브리지|cos"),
    )


def evaluate_rsc_a04(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_pq = bool(re.search(r"왜곡|고조파|역률", full))
    has_stress = bool(re.search(r"스트레스|스위칭\s*손실|발열|열적\s*여유", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(r"중복\s*각.{0,20}(?:고조파|스트레스|손실).{0,16}(?:무관|영향.{0,6}없)"),
        satisfied=has_pq and has_stress,
        partial=has_pq or has_stress,
        span_pat=re.compile(r"왜곡|고조파|역률|스트레스|스위칭\s*손실|발열"),
    )


def evaluate_rsc_a05(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_design = bool(re.search(r"인덕턴스\s*(?:최소화|저감)|스너버|보호\s*회로|소자\s*정격", full))
    has_meas = bool(re.search(r"동시\s*측정|전압.{0,10}전류.{0,10}(?:함께|동시)|오실로스코프|전류\s*프로브|읽기\s*순서", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(r"전압\s*파형\s*만.{0,20}(?:중첩|전류\s*전환).{0,18}(?:완벽|모두)\s*파악"),
        satisfied=has_design and has_meas,
        partial=has_design or has_meas,
        span_pat=re.compile(r"인덕턴스\s*(?:최소화|저감)|스너버|동시\s*측정|오실로스코프|전류\s*프로브"),
    )


def evaluate_rsc_a06(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_rl = bool(re.search(r"r\s*[-–]?\s*l.{0,20}(?:소호\s*각|β|π\s*이후|영점)", full))
    has_cap = bool(re.search(r"커패시터\s*필터.{0,28}(?:충전\s*펄스|좁고\s*큰|봉우리)", full))
    has_bigl = bool(re.search(r"큰\s*(?:인덕턴스|l).{0,22}(?:연속|구형파)", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(
            r"커패시터\s*필터.{0,28}(?:다이오드|입력)\s*전류.{0,20}(?:정현파|펄스\s*없)"
        ),
        satisfied=sum((has_rl, has_cap, has_bigl)) >= 2,
        partial=any((has_rl, has_cap, has_bigl)),
        span_pat=re.compile(r"소호\s*각|커패시터\s*필터|충전\s*펄스|구형파|연속\s*전류"),
    )


def evaluate_rsc_a07(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_scr = bool(re.search(r"위상\s*제어|점호\s*각|α|음수\s*구간", full))
    has_acvc = bool(re.search(r"ac\s*전압\s*제어기.{0,26}(?:주파수.{0,8}유지|실효값)", full))
    has_cyc = bool(re.search(r"사이클로\s*컨버터|저주파.{0,12}(?:교류|직접)", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(
            r"ac\s*전압\s*제어기.{0,24}(?:출력\s*)?주파수.{0,14}(?:자유롭게\s*)?(?:변환|변경|낮출\s*수\s*있)"
        ),
        satisfied=(has_acvc and has_cyc) or (has_scr and (has_acvc or has_cyc)),
        partial=any((has_scr, has_acvc, has_cyc)),
        span_pat=re.compile(r"위상\s*제어|점호\s*각|음수\s*구간|ac\s*전압\s*제어기|사이클로\s*컨버터"),
    )


# ---------------------------------------------------------------------------
# 3. power_electronics_waveform_rms_fourier_foundations (Ch.1)
# ---------------------------------------------------------------------------
def evaluate_pewf_01(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_def = bool(re.search(r"전력\s*전자.{0,24}(?:변환|스위칭)", full))
    has_4 = sum(bool(re.search(p, full)) for p in (r"ac\s*[→\-to]+\s*dc|정류", r"dc\s*[→\-to]+\s*dc|초퍼", r"dc\s*[→\-to]+\s*ac|인버터", r"ac\s*[→\-to]+\s*ac|사이클로\s*컨버터|매트릭스\s*컨버터"))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(r"전력\s*전자.{0,24}저항으로\s*열.{0,12}소모해\s*크기만"),
        satisfied=has_def and has_4 >= 3,
        partial=has_def or has_4 >= 1,
        span_pat=re.compile(r"전력\s*전자|정류|초퍼|인버터|사이클로\s*컨버터|매트릭스\s*컨버터"),
    )


def evaluate_pewf_02(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_avg = bool(re.search(r"평균\s*값|x_?avg", full))
    has_rms = bool(re.search(r"실효\s*값|\brms\b|x_?rms", full))
    has_heat = bool(re.search(r"열\s*효과|등가\s*직류|직류\s*성분|평균.{0,10}0.{0,18}실효.{0,10}(?:0이\s*아니|아니다|존재)", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(
            r"평균\s*(?:값)?이?\s*0.{0,20}(?:실효\s*값|rms|발열).{0,12}(?:도\s*0|영이다|없다)|"
            r"평균\s*값과\s*실효\s*값.{0,14}(?:항상\s*)?(?:같은|동일한)\s*물리량"
        ),
        satisfied=has_avg and has_rms and has_heat,
        partial=has_avg or has_rms,
        span_pat=re.compile(r"평균\s*값|실효\s*값|\brms\b|열\s*효과"),
    )


def evaluate_pewf_03(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_p = bool(re.search(r"i_?rms\s*[²^2]?\s*·?\s*r|p\s*=\s*i.{0,6}r|∫\s*i", full))
    has_eval = bool(re.search(r"발열|열적|도체|전류\s*용량|정격", full))
    has_comp = bool(re.search(r"평균\s*전류|전하\s*전달|직류\s*출력|상호\s*보완", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(r"발열.{0,18}평균\s*전류\s*만.{0,16}(?:충분|필요).{0,18}(?:rms|실효).{0,10}불필요"),
        satisfied=has_eval and (has_p or has_comp),
        partial=has_p or has_eval or has_comp,
        span_pat=re.compile(r"i_?rms|발열|전류\s*용량|전하\s*전달|열량"),
    )


def evaluate_pewf_04(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_fourier = bool(re.search(r"푸리에\s*급수|fourier", full))
    has_parts = bool(re.search(r"기본파", full) and re.search(r"고조파", full))
    has_sym = bool(re.search(r"대칭|짝수|홀수", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(
            r"모든\s*비정현파.{0,24}(?:대칭.{0,12}무관|언제나|항상).{0,20}홀수(?:차)?\s*(?:고조파)?\s*만"
        ),
        satisfied=has_fourier and has_parts and has_sym,
        partial=has_fourier or has_parts,
        span_pat=re.compile(r"푸리에\s*급수|기본파|고조파|대칭성?|짝수|홀수"),
    )


def evaluate_pewf_05(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_app = bool(re.search(r"필터|스펙트럼|분포|기여도", full))
    has_phase = bool(re.search(r"위상\s*(?:관계|차)|부하.{0,10}주파수\s*특성", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(
            r"(?:위상\s*관계|부하.{0,10}주파수).{0,18}(?:무시|몰라도).{0,20}고조파\s*크기\s*만.{0,20}(?:전력|손실).{0,10}(?:계산|결정)"
        ),
        satisfied=has_app and has_phase,
        partial=has_app or has_phase,
        span_pat=re.compile(r"필터|스펙트럼|위상\s*(?:관계|차)|주파수\s*특성"),
    )


# ---------------------------------------------------------------------------
# 4. nonisolated_dc_dc_converter_buck_boost_cuk_design (Ch.4.1~4.5)
# ---------------------------------------------------------------------------
def evaluate_dcdc_01(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_top = bool(re.search(r"강압|buck", full) and re.search(r"승압|boost", full))
    has_assump = bool(re.search(r"이상적?|정상\s*상태|ccm|연속\s*도통", full))
    has_dcm = bool(re.search(r"dcm|불연속|휴지\s*구간", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(r"dcm.{0,24}ccm.{0,20}(?:이득\s*)?식.{0,16}(?:그대로|변화\s*없이)\s*(?:정확히\s*)?성립"),
        satisfied=has_top and has_assump and has_dcm,
        partial=has_top or has_assump,
        span_pat=re.compile(r"buck|boost|ccm|dcm|정상\s*상태|비절연"),
    )


def evaluate_dcdc_02(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_vs = bool(re.search(r"volt\s*[-–]?\s*second|볼트\s*[-–]?\s*세컨드|평균\s*전압.{0,8}0|∫.{0,8}v_?l", full))
    has_cs = bool(re.search(r"current\s*[-–]?\s*second|ampere\s*[-–]?\s*second|평균\s*전류.{0,8}0|전하\s*평형", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(r"인덕터.{0,16}평균\s*전압.{0,12}(?:출력\s*전압과\s*같|0이\s*아니)"),
        satisfied=has_vs and has_cs,
        partial=has_vs or has_cs,
        span_pat=re.compile(r"volt\s*[-–]?\s*second|current\s*[-–]?\s*second|ampere\s*[-–]?\s*second|평균\s*전압|평균\s*전류"),
    )


def evaluate_dcdc_03(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_ccm = bool(re.search(r"buck|강압", full) and re.search(r"v_?o\s*/\s*v_?i\s*=\s*d\b|이득.{0,8}\bd\b", full))
    has_dcm = bool(re.search(r"d\s*/\s*d_?a", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(
            r"buck.{0,24}(?:ccm.{0,12})?(?:전압\s*)?이득.{0,12}1\s*/\s*\(\s*1\s*[-−]\s*d\s*\)"
        ),
        satisfied=has_ccm and has_dcm,
        partial=has_ccm or has_dcm,
        span_pat=re.compile(r"buck|강압|v_?o\s*/\s*v_?i|d\s*/\s*d_?a|v_?i\s*[-−]\s*v_?o"),
    )


def evaluate_dcdc_04(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_ccm = bool(re.search(r"boost|승압", full) and re.search(r"1\s*/\s*\(\s*1\s*[-−]\s*d\s*\)", full))
    has_dcm_or_lim = bool(re.search(r"d_?a\s*/\s*\(\s*d_?a\s*[-−]\s*d\s*\)|1\s*[-−]\s*d\s*/\s*d_?a|무한\s*(?:승압|대).{0,10}(?:불가|못)|손실", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(
            r"boost.{0,24}(?:ccm.{0,12})?(?:전압\s*)?이득.{0,10}=\s*d\b|"
            r"실제\s*boost.{0,28}무한대?\s*(?:출력\s*)?(?:전압|승압).{0,12}(?:가능|얻을\s*수\s*있)"
        ),
        satisfied=has_ccm and has_dcm_or_lim,
        partial=has_ccm or has_dcm_or_lim,
        span_pat=re.compile(r"boost|승압|1\s*/\s*\(\s*1\s*[-−]\s*d\s*\)|d_?a\s*/\s*\(\s*d_?a|무한"),
    )


def evaluate_dcdc_05(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_bb = bool(re.search(r"buck\s*[-–]?\s*boost|승강압", full))
    has_gain = bool(re.search(r"[-−]\s*d\s*/\s*\(\s*1\s*[-−]\s*d\s*\)|반전", full))
    has_cuk = bool(re.search(r"cuk|쿠크|중간\s*커패시터|c1", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(
            r"buck\s*[-–]?\s*boost.{0,26}(?:비반전|동극성)|"
            r"d\s*<\s*0\.?5.{0,12}승압.{0,16}d\s*>\s*0\.?5.{0,12}강압"
        ),
        satisfied=has_bb and has_gain and has_cuk,
        partial=has_bb or has_cuk,
        span_pat=re.compile(r"buck\s*[-–]?\s*boost|cuk|반전|c1|0\.?5"),
    )


def evaluate_dcdc_06(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_r = bool(re.search(r"리플\s*률|r\s*=\s*Δi|r\s*<\s*2|r\s*=\s*2|i_?max|i_?min", full))
    has_l = bool(re.search(r"l_?bcm|2\s*f_?sw|r\s*\(\s*1\s*[-−]\s*d\s*\)|인덕턴스", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(r"인덕터\s*값.{0,24}(?:주파수|리플\s*률).{0,16}무관.{0,18}ccm.{0,10}항상\s*유지"),
        satisfied=has_r and has_l,
        partial=has_r or has_l,
        span_pat=re.compile(r"리플\s*률|i_?max|i_?min|l_?bcm|bcm|f_?sw"),
    )


def evaluate_dcdc_07(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_c = bool(re.search(r"8\s*·?\s*c\s*·?\s*f_?sw|8\s*c\s*f|Δv_?c|출력\s*커패시터\s*리플", full))
    has_real = bool(re.search(r"esr|포화\s*전류|i_?l,?\s*rms|실효\s*전류|차단\s*전압", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(
            r"(?:esr|인덕터\s*포화).{0,26}(?:고려|검토).{0,12}(?:할\s*)?필요.{0,8}없"
        ),
        satisfied=has_c and has_real,
        partial=has_c or has_real,
        span_pat=re.compile(r"Δv_?c|8\s*·?\s*c|esr|포화|i_?l,?\s*rms|정격"),
    )


# ---------------------------------------------------------------------------
# 5. voltage_source_inverter_half_bridge_three_phase_pwm (Ch.6)
# ---------------------------------------------------------------------------
def evaluate_vsi_01(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_vsi_csi = bool(re.search(r"vsi.{0,22}커패시터|전압원\s*인버터.{0,22}커패시터", full) and re.search(r"csi.{0,22}인덕터|전류원\s*인버터.{0,22}인덕터", full))
    has_hb = bool(re.search(r"하프\s*브리지|±\s*v_?dc\s*/\s*2|데드\s*타임|역병렬\s*다이오드|중점\s*(?:전압\s*)?균형", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(
            r"vsi.{0,24}인덕터.{0,14}일정\s*전류|"
            r"데드\s*타임\s*없이.{0,20}(?:동시|상\s*·?\s*하단).{0,18}(?:단락.{0,8}안|안전)"
        ),
        satisfied=has_vsi_csi and has_hb,
        partial=has_vsi_csi or has_hb,
        span_pat=re.compile(r"vsi|csi|하프\s*브리지|데드\s*타임|역병렬\s*다이오드|중점"),
    )


def evaluate_vsi_02(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_tau = bool(re.search(r"시정수|τ\s*=\s*l\s*/\s*r|36\.8", full))
    has_eq = bool(re.search(r"v\s*=\s*ri|e\^?\(?[-−]t\s*/\s*τ|구간별|초기\s*전류|불연속.{0,8}(?:아니|불가)", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(r"rl\s*부하.{0,26}인덕터\s*전류.{0,14}(?:즉시|순간적으로)\s*반전"),
        satisfied=has_tau and has_eq,
        partial=has_tau or has_eq,
        span_pat=re.compile(r"시정수|l\s*/\s*r|rl\s*부하|초기\s*전류|36\.8"),
    )


def evaluate_vsi_03(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_sq = bool(re.search(r"구형파|48\.3|4\s*\(?\s*v_?dc", full))
    has_spwm = bool(re.search(r"spwm|정현파\s*pwm|m_?a|m_?f|변조비", full))
    has_ov = bool(re.search(r"과변조|m_?a\s*>\s*1|비선형|저차\s*고조파", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(
            r"과변조.{0,28}(?:선형\s*(?:적|비례)|저차\s*고조파.{0,10}(?:항상\s*)?감소)"
        ),
        satisfied=has_spwm and has_ov and (has_sq or bool(re.search(r"선형", full))),
        partial=has_sq or has_spwm or has_ov,
        span_pat=re.compile(r"구형파|spwm|m_?a|m_?f|과변조|저차\s*고조파"),
    )


def evaluate_vsi_04(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_6s = bool(re.search(r"6\s*[-–]?\s*스텝|6\s*[-–]?\s*step|180\s*°|60\s*°", full))
    has_rms = bool(re.search(r"극\s*전압.{0,14}(?:v_?dc\s*/\s*2|50\s*v)|선간.{0,14}(?:√?\(?2\s*/\s*3|81\.65|77\.97|√6\s*/\s*π)", full))
    has_y = bool(re.search(r"v_?no|v_?an\s*=\s*v_?ao|중성점", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(
            r"선간\s*전압.{0,12}(?:전체\s*)?실효값과.{0,16}기본파\s*실효값.{0,18}(?:모두\s*)?동일"
        ),
        satisfied=has_6s and (has_rms or has_y),
        partial=has_6s or has_rms or has_y,
        span_pat=re.compile(r"6\s*[-–]?\s*스텝|6\s*[-–]?\s*step|극\s*전압|선간\s*전압|v_?no|v_?an"),
    )


def evaluate_vsi_05(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_ab = bool(re.search(r"svpwm|공간\s*벡터|αβ|alpha\s*beta", full))
    has_vec = bool(re.search(r"유효\s*벡터|영\s*벡터|t_?s\s*=\s*t_?x\s*\+\s*t_?y\s*\+\s*t_?z|000|111", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(r"svpwm.{0,22}영\s*벡터\s*없이.{0,18}단일\s*유효\s*벡터\s*만"),
        satisfied=has_ab and has_vec,
        partial=has_ab or has_vec,
        span_pat=re.compile(r"svpwm|공간\s*벡터|αβ|유효\s*벡터|영\s*벡터|t_?x"),
    )


def evaluate_vsi_06(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_she = bool(re.search(r"(?<![a-z])she(?![a-z])|선택적\s*고조파\s*소거|k\s*[-−]\s*1|비선형\s*연립", full))
    has_triplen = bool(re.search(r"3\s*배수|선간.{0,12}상쇄|극\s*전압.{0,12}(?:v_?ao|남|잔존)", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(
            r"(?<![a-z])she(?![a-z]).{0,22}svpwm.{0,14}(?:단순\s*)?(?:정밀\s*)?확장|"
            r"극\s*전압.{0,14}3\s*배수.{0,14}(?:항상\s*)?사라"
        ),
        satisfied=has_she and has_triplen,
        partial=has_she or has_triplen,
        span_pat=re.compile(r"(?<![a-z])she(?![a-z])|선택적\s*고조파\s*소거|3\s*배수|선간|극\s*전압"),
    )


def evaluate_vsi_07(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    hits = sum(bool(re.search(p, full)) for p in (r"히스테리시스", r"삼각파\s*비교", r"예측\s*전류\s*제어"))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(r"전압원\s*인버터.{0,20}전류\s*제어.{0,12}(?:구현.{0,6}불가|불가능)"),
        satisfied=hits >= 2,
        partial=hits >= 1,
        span_pat=re.compile(r"히스테리시스|삼각파\s*비교|예측\s*전류\s*제어|전류\s*피드백"),
    )


# ---------------------------------------------------------------------------
# 6. renewable_energy_power_conversion_wind_pv_mppt_fuel_cell_ess (Ch.9)
# ---------------------------------------------------------------------------
def evaluate_rep_01(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_betz = bool(re.search(r"베츠|betz|16\s*/\s*27|59\.3", full))
    has_tsr = bool(re.search(r"주속비|\btsr\b|피치\s*제어|v[³^3]|c_?p", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(
            r"베츠\s*한계.{0,22}(?:초과|넘어|이상\s*추출)|"
            r"바람\s*에너지.{0,18}(?:[6-9]\d|100)\s*%.{0,14}추출\s*(?:가능|할\s*수\s*있)"
        ),
        satisfied=has_betz and has_tsr,
        partial=has_betz or has_tsr,
        span_pat=re.compile(r"베츠|59\.3|16\s*/\s*27|주속비|tsr|피치\s*제어"),
    )


def evaluate_rep_02(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_pmsg = bool(re.search(r"pmsg|영구\s*자석\s*동기\s*발전기", full))
    has_gear = bool(re.search(r"여자.{0,8}(?:불필요|없)|기어\s*(?:박스|리스|생략)|직접\s*구동|dfig", full))
    has_conv = bool(re.search(r"정류|dc\s*[-–]?\s*dc|계통.{0,8}인버터|비용|무게|크기", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(
            r"모든\s*pmsg.{0,24}(?:예외\s*없이\s*)?(?:항상\s*)?기어리스|"
            r"블레이드\s*모터에\s*자석"
        ),
        satisfied=has_pmsg and has_gear and has_conv,
        partial=has_pmsg or has_gear,
        span_pat=re.compile(r"pmsg|영구\s*자석\s*동기\s*발전기|기어|여자|dfig"),
    )


def evaluate_rep_03(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_po = bool(re.search(r"p\s*&\s*o|섭동|진동", full))
    has_inc = bool(re.search(r"inccond|증분\s*컨덕턴스|i\s*/\s*v\s*\+\s*di\s*/\s*dv|dp\s*/\s*dv|Δi\s*/\s*Δv", full))
    has_env = bool(re.search(r"일사량|온도|부분\s*음영|국소\s*최대", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(r"부분\s*음영.{0,22}(?:항상\s*)?단일\s*최대점\s*만"),
        satisfied=(has_po and has_inc) and (has_env or bool(re.search(r"mppt", full))),
        partial=has_po or has_inc or has_env,
        span_pat=re.compile(r"mppt|p\s*&\s*o|inccond|증분\s*컨덕턴스|부분\s*음영|일사량"),
    )


def evaluate_rep_04(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_duty = bool(re.search(r"듀티\s*비|duty\s*ratio|v_?ref|전압\s*기준", full))
    has_stage = bool(re.search(r"dc\s*[-–]?\s*dc|단일\s*단계|토폴로지|동작점", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(r"mppt.{0,22}듀티\s*비.{0,12}(?:와|과)\s*무관"),
        satisfied=has_duty and has_stage,
        partial=has_duty or has_stage,
        span_pat=re.compile(r"듀티\s*비|duty\s*ratio|v_?ref|dc\s*[-–]?\s*dc|동작점"),
    )


def evaluate_rep_05(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    types = sum(bool(re.search(t, full)) for t in (r"\bafc\b", r"\bpafc\b", r"\bmcfc\b", r"\bsofc\b", r"\bpemfc\b", r"\bdmfc\b"))
    has_cond = bool(re.search(r"단방향|승압|dc\s*[-–]?\s*dc|인터리브드|2\s*h.?2|전기\s*화학|활성화", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(r"연료\s*전지.{0,26}(?:이차\s*전지처럼|양방향\s*(?:충\s*·?\s*방전|저장\s*장치))"),
        satisfied=types >= 4 and has_cond,
        partial=types >= 1 or has_cond,
        span_pat=re.compile(r"연료\s*전지|afc|pafc|mcfc|sofc|pemfc|dmfc|인터리브드"),
    )


def evaluate_rep_06(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_bms = bool(re.search(r"(?<![a-z])bms(?![a-z]).{0,45}(?:soc|soh|밸런싱|보호|과충전|과방전|열\s*보호)", full))
    has_pcs = bool(re.search(r"(?<![a-z])pcs(?![a-z]).{0,45}(?:양방향|인버터|정류|dc.{0,4}ac)", full))
    has_pms = bool(re.search(r"(?<![a-z])(?:pms|ems)(?![a-z]).{0,45}(?:스케줄|지령|총괄|상위)", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(
            r"(?<![a-z])pmc(?![a-z])|"
            r"pcs.{0,20}(?:상위\s*)?스케줄러|"
            r"bms.{0,26}(?:셀\s*)?전압\s*만\s*감시"
        ),
        satisfied=has_bms and has_pcs and has_pms,
        partial=sum((has_bms, has_pcs, has_pms)) >= 1,
        span_pat=re.compile(r"(?<![a-z])(?:bms|pcs|pms|ems)(?![a-z])|밸런싱|양방향|스케줄"),
    )


def evaluate_rep_07(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    full = _norm(answer_text)
    has_dcdc = bool(re.search(r"인터리브드", full) and re.search(r"\bdab\b|듀얼\s*액티브\s*브리지", full))
    has_grid = bool(re.search(r"계통\s*연계|동기화|3상\s*전압원\s*인버터|보호", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(r"계통\s*동기화.{0,14}(?:없이|불필요).{0,20}(?:투입|연계)\s*(?:가능|해도)"),
        satisfied=has_dcdc and has_grid,
        partial=has_dcdc or has_grid,
        span_pat=re.compile(r"인터리브드|\bdab\b|듀얼\s*액티브\s*브리지|동기화|계통\s*연계"),
    )
