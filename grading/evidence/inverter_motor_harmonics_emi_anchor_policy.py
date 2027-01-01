"""Bounded deterministic relation policies for inverter motor drive harmonics & EMI."""

from __future__ import annotations

import re
import unicodedata

IMHE_TOPIC_ID = "inverter_motor_drive_harmonics_emi_causes_impacts_mitigation"

_QUOTED_OR_NEGATED = re.compile(
    r'["“”「」『』\'`]|(?:라고|라는)\s*(?:주장|가정|인용|오해|표현|단정|오류|생각|말|보기)|'
    r"틀린\s*(?:주장|예|표현|논리|생각)|잘못된\s*(?:주장|예|표현|논리|생각)|"
    r"오개념|오해|혼동|오기(?:다|이다|이며)|"
    r"(?:금지|해서는\s*안|아니다|아니며|아니라|아니고|아니므로|아닌|아님|않는다|않고|않으며|않아야|않음|않은|"
    r"해당하지|의미하지는?\s*않|"
    r"볼\s*수\s*없|하면\s*안|할\s*수\s*없|불가(?:하다|능)?|부적절|부족하다|무관하지\s*않|"
    r"해제하면\s*안|떼면\s*안|끊으면\s*안|사라지지\s*않|0이\s*아니)"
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


def evaluate_imhe_01(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    """IMHE-01: Rectifier 6k±1 input harmonics + PWM/square-wave switching voltage harmonics."""
    full = _norm(answer_text)
    has_rect = bool(re.search(r"정류\s*부|정류기|6\s*[-–]?\s*펄스|6\s*[kn]\s*(?:±|\+\s*/?\s*-)\s*1|5차|7차|11차|13차|비선형\s*(?:부하|정류)", full))
    has_pwm = bool(re.search(r"구형파|pwm|스위칭|푸리에|고차\s*고조파|기본파", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(r"인버터\s*(?:입력|출력).{0,20}고조파.{0,16}(?:전혀\s*없|0)"),
        satisfied=has_rect and has_pwm,
        partial=has_rect or has_pwm,
        span_pat=re.compile(r"정류|6\s*[-–]?\s*펄스|6[kn]|5차|7차|11차|13차|구형파|pwm|푸리에|고조파"),
    )


def evaluate_imhe_02(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    """IMHE-02: High dv/dt, di/dt, parasitic ringing, and common-mode voltage (not spark)."""
    full = _norm(answer_text)
    has_trans = bool(
        re.search(
            r"dv\s*/\s*dt|di\s*/\s*dt|\\frac\s*\{\s*d\s*[vi]\s*\}\s*\{\s*d\s*t\s*\}|급격한\s*(?:전압|전류)\s*변화|기생\s*(?:인덕턴스|커패시턴스|용량|성분)|링잉",
            full,
        )
    )
    has_cm = bool(re.search(r"공통\s*모드|common\s*mode|v_?cm|전도성?\s*노이즈|방사성?\s*노이즈", full))
    has_sw_ctx = bool(re.search(r"스위칭|반도체|igbt|mosfet|commutation|커뮤테이션", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=re.compile(
            r"(?:스위칭|반도체|인버터|igbt|mosfet).{0,24}(?:물리적\s*)?(?:스파크|spark|아크\s*방전)"
        ),
        satisfied=has_trans and (has_cm or has_sw_ctx),
        partial=has_trans or has_cm or has_sw_ctx,
        span_pat=re.compile(
            r"dv\s*/\s*dt|di\s*/\s*dt|\\frac\s*\{\s*d\s*[vi]\s*\}\s*\{\s*d\s*t\s*\}|distributed|분포\s*정수|공통\s*모드|common\s*mode|링잉|기생|스위칭"
        ),
    )


def evaluate_imhe_03(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    """IMHE-03: Source-Path-Victim coupling (conducted, inductive, capacitive, radiated, crosstalk)."""
    full = _norm(answer_text)
    modes = sum(
        bool(re.search(p, full))
        for p in (
            r"전도\s*(?:성|결합)|conducted|공통\s*임피던스",
            r"유도\s*(?:성|결합)|inductive|자계|전자기\s*유도",
            r"용량\s*(?:성|결합)|capacitive|전계|정전\s*결합",
            r"방사\s*(?:성|결합)|radiated",
            r"누화|cross\s*talk|유기",
        )
    )
    has_spv = bool(re.search(r"간섭원|결합\s*경로|피해\s*(?:설비|기기)|발생원|수신", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=None,
        satisfied=modes >= 2 and (has_spv or modes >= 3),
        partial=modes >= 1 or has_spv,
        span_pat=re.compile(r"전도|유도성?|용량성?|방사성?|누화|cross\s*talk|결합\s*경로|간섭원|유기"),
    )


def evaluate_imhe_04(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    """IMHE-04: Motor/power system impacts (copper/iron loss, torque ripple, resonance, reflected wave, bearing EDM, zero-sequence 3n)."""
    full = _norm(answer_text)
    hits = sum(
        bool(re.search(p, full))
        for p in (
            r"동손|철손|추가\s*손실|발열|과열|디레이팅|효율\s*저하|표피\s*효과|근접\s*효과|교류\s*저항|히스테리시스|와전류|적층\s*(?:강판|철심)",
            r"토크\s*리플|토크\s*맥동|역\s*토크|역방향\s*회전\s*자계|진동|소음",
            r"공진|진상\s*콘덴서",
            r"권선\s*(?:절연|스트레스|열화|분포)|절연\s*(?:스트레스|열화|파괴)|부분\s*방전|턴\s*간|첫\s*번째\s*턴|전압\s*오버슈트|서지\s*전압|(?:모터|전동기|동력|장거리)\s*케이블[^.,;\n]{0,20}반사파|반사파[^.,;\n]{0,20}(?:절연|권선|오버슈트|과전압|서지)",
            r"축\s*전압|베어링\s*(?:전식|전류|방전|손상|부식)|bearing\s*current|(?<![a-z])edm(?![a-z])",
            r"영상(?:분)?\s*고조파|3\s*n\s*차|중성선\s*(?:과전류|전류\s*(?:증가|집중|과다)|과열|소손)|변압기\s*(?:과열|순환\s*전류|델타|δ|Δ)",
        )
    )
    wrong_pat = re.compile(
        r"(?:통신선|통신).{0,16}만.{0,16}영향.{0,24}(?:전동기|모터).{0,24}(?:영향\s*없|무관)|"
        r"(?:일반(?:적인)?\s*)?(?:전력\s*)?케이블.{0,24}(?:철손|히스테리시스\s*손실|와전류\s*손실).{0,16}(?:발생|주요|크다|크게)|"
        r"반사파.{0,24}(?:전압\s*)?오버슈트.{0,24}(?:곧바로|직접적으로|자동으로|그대로)\s*(?:동손|철손)|"
        r"정상\s*(?:인\s*)?절연.{0,24}턴\s*사이.{0,20}직접(?:적인)?\s*도전성?\s*전류.{0,14}(?:흐른|발생)"
    )
    return _judge_anchor(
        answer_text,
        wrong_pat=wrong_pat,
        satisfied=hits >= 3,
        partial=hits >= 1,
        span_pat=re.compile(
            r"동손|철손|표피\s*효과|근접\s*효과|히스테리시스|와전류|발열|토크\s*리플|토크\s*맥동|진동|소음|공진|반사파|오버슈트|턴\s*간|부분\s*방전|절연|권선|서지|축\s*전압|베어링|bearing\s*current|(?<![a-z])edm(?![a-z])|영상(?:분)?\s*고조파|3\s*n\s*차|중성선|변압기\s*(?:과열|순환\s*전류)"
        ),
    )


def evaluate_imhe_05(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    """IMHE-05: Instrumentation/comm/control malfunction impacts (CRC, retransmission, false trip)."""
    full = _norm(answer_text)
    has_comm = bool(re.search(r"통신|crc|재송신|재전송|재시도|retry|fext|next|네트워크|network|노이즈\s*유도|아날로그|센서\s*신호", full))
    has_trip = bool(re.search(r"오동작|불요\s*트립|급정거|가동률\s*저하|신호\s*차단|제어\s*입력|채널\s*사용률\s*(?:증가|상승)|결정론적\s*통신\s*시간\s*미확보|실시간성\s*(?:저하|미확보)|통신\s*지연", full))
    return _judge_anchor(
        answer_text,
        wrong_pat=None,
        satisfied=has_comm and has_trip,
        partial=has_comm or has_trip,
        span_pat=re.compile(r"통신|crc|재송신|재전송|재시도|retry|fext|next|채널\s*사용률|결정론적\s*통신|오동작|급정거|불요\s*트립|가동률|센서"),
    )


def evaluate_imhe_06(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    """IMHE-06: Modulation (SPWM/SVPWM/SHE), input reactor/filter (grid emission suppression), and EMI/output filter mitigation."""
    full = _norm(answer_text)
    has_mod = bool(re.search(r"spwm|svpwm|she|programmed|선택적\s*고조파\s*소거|반송파|삼각파", full))
    has_input_filt = bool(
        re.search(
            r"리액터|reactor|다중\s*펄스|12\s*펄스|18\s*펄스|afe|ahf|능동\s*(?:고조파\s*)?필터|수동\s*(?:고조파\s*)?필터|lpf",
            full,
        )
    )
    has_emi_out_filt = bool(
        re.search(
            r"emi\s*필터|emc\s*(?:라인\s*)?필터|cm\s*(?:[/·]\s*dm)?\s*초크|dm\s*초크|공통\s*모드\s*초크|차동\s*모드\s*초크|dv\s*/\s*dt\s*필터|정현파\s*(?:lc\s*)?필터|사인파\s*(?:lc\s*)?필터|sine\s*-?\s*wave",
            full,
        )
    )
    has_any_filt = has_input_filt or has_emi_out_filt or bool(re.search(r"필터", full))
    spwm_wrong_pat = re.compile(
        r"spwm.{0,30}(?:모든|전체)\s*고조파.{0,18}(?:완전히\s*)?(?:0|사라|제거)"
    )
    return _judge_anchor(
        answer_text,
        wrong_pat=spwm_wrong_pat,
        satisfied=has_mod and has_input_filt and has_emi_out_filt,
        partial=has_mod or has_any_filt,
        span_pat=re.compile(
            r"spwm|svpwm|she|programmed|리액터|reactor|필터|emi\s*필터|초크|사인파|정현파|dv\s*/\s*dt|lpf|afe|12\s*펄스"
        ),
    )


def evaluate_imhe_07(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    """IMHE-07: EMC equipment, frequency-appropriate shield grounding, separation/90° crossing, PE kept."""
    full = _norm(answer_text)
    has_emc = bool(re.search(r"emc|emi|ems|적합\s*제품|내성|방출", full))
    has_wire = bool(re.search(r"트레이|세퍼레이터|격벽|직각|90\s*°|이격|거리\s*확보", full))
    has_shield = bool(re.search(r"실드|shield|차폐|본딩|360\s*(?:°|도)|접지", full))
    has_freq_gnd = bool(re.search(r"양단\s*접지|양단\s*360|360\s*(?:°|도)|고주파\s*본딩|주파수.{0,16}(?:한쪽|양단|접지)|그라운드\s*루프|ground\s*loop|한쪽\s*접지|단일\s*점\s*접지|근거리장|원거리장|1\s*/\s*d\s*\^?\s*[23]", full))
    wrong_pat = re.compile(
        r"p\s*=\s*k\s*/\s*p_?t\s*\^?\s*4|"
        r"(?:보호\s*접지|(?<![a-z])pe(?![a-z])).{0,22}(?:해제|제거|분리|떼어|끊어)(?:해|하|야|면\s*된|도\s*된)|"
        r"(?:모든\s*)?(?:고주파|vfd|emi).{0,32}(?:무조건|예외\s*없이|항상)\s*한\s*쪽\s*(?:끝\s*)?만\s*접지|"
        r"(?:실드|shield).{0,24}무조건\s*한\s*쪽\s*(?:끝\s*)?만\s*접지"
    )
    return _judge_anchor(
        answer_text,
        wrong_pat=wrong_pat,
        satisfied=sum((has_emc, has_wire, has_shield)) >= 3 and has_freq_gnd,
        partial=sum((has_emc, has_wire, has_shield)) >= 1,
        span_pat=re.compile(r"emc|emi|ems|실드|shield|차폐|트레이|세퍼레이터|직각|본딩|360\s*(?:°|도)|접지|이격"),
    )


def evaluate_imhe_08(answer_text: str) -> tuple[str, list[dict[str, int]]]:
    """IMHE-08: International standards & quantitative criteria (IEEE 519, IEC 61800-3, IEC 60034-17/25)."""
    full = _norm(answer_text)
    has_ieee519 = bool(re.search(r"ieee\s*(?:std\.?\s*)?519", full))
    has_iec61800 = bool(re.search(r"iec\s*61800\s*[-–]?\s*3", full))
    has_iec60034 = bool(re.search(r"iec\s*60034\s*[-–]?\s*(?:17|25)", full))
    has_quant = bool(
        re.search(
            r"(?<![a-z])thd(?:_[vi])?(?![a-z])|(?<![a-z])tdd(?![a-z])|총\s*고조파\s*왜형률|전류\s*왜형률|전압\s*왜형률|범주\s*c\s*[1-4]|category\s*c\s*[1-4]|(?<![a-z])pcc(?![a-z])|공통\s*결합점|방출\s*한계|내성\s*기준",
            full,
        )
    )
    return _judge_anchor(
        answer_text,
        wrong_pat=None,
        satisfied=(has_ieee519 and has_iec61800) or ((has_ieee519 or has_iec61800) and (has_quant or has_iec60034)),
        partial=has_ieee519 or has_iec61800 or has_iec60034 or has_quant,
        span_pat=re.compile(r"ieee\s*(?:std\.?\s*)?519|iec\s*61800\s*[-–]?\s*3|iec\s*60034\s*[-–]?\s*(?:17|25)|(?<![a-z])thd(?:_[vi])?(?![a-z])|(?<![a-z])tdd(?![a-z])|범주\s*c\s*[1-4]|category\s*c\s*[1-4]|(?<![a-z])pcc(?![a-z])|공통\s*결합점|왜형률|방출\s*한계|내성\s*기준"),
    )
