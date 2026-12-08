"""Bounded deterministic relation policies for Pneumatic Signal/Actuator Topic Pack (PSA-01..08).

Enforces:
- Source-grounded SATISFIED / PARTIAL / MISSING boundaries for psa_01..psa_08
- Explicit misconception/exaggeration detection (PSA-E001..PSA-E008) as WRONG
  with grounded source spans, while excluding quoted or corrected misconceptions.
"""

from __future__ import annotations

import re
import unicodedata

PNEUMATIC_SIGNAL_ACTUATOR_TOPIC_ID = "pneumatic_signal_actuator_hybrid_control_hart_dcs"

_QUOTED_OR_NEGATED = re.compile(
    r'["“”「」『』\'`]|(?:라고|라는)\s*(?:주장|가정|인용|오해|표현|단정|이분법)|'
    r"틀린\s*(?:주장|예|표현)|잘못된\s*(?:주장|예|표현)|오개념|오해|"
    r"(?:금지|해서는\s*안|아니다|아니며|아니라|아니고|볼\s*수\s*없|"
    r"뜻은\s*아니다|뜻하지\s*않|의미하지\s*않|"
    r"보장(?:하|되)지\s*않|입증(?:하|되)(?:는\s*것은\s*)?않|"
    r"자동으로\s*표시된다고.{0,12}않|자동으로.{0,12}보장.{0,10}않|"
    r"사라진\s*것은\s*아니다|없어졌다고\s*단정|"
    r"불가능하다고.{0,12}(?:단정|평가|보지)|양분(?:하|해)지\s*않|"
    r"단정(?:하|해)면\s*부족|단정할\s*수\s*없|정확하지\s*않)"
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


_SHORT_HEADING_PAT = re.compile(
    r"^\s*(?:#{1,4}\s*|\d+[.)]\s*|[ⅠⅡⅢⅣⅤⅥ]+[.)]?\s*)[^.!?。]{1,38}$"
)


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
    selected = body_spans if body_spans else heading_spans
    return selected[:limit]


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


def evaluate_psa_01_signal_vs_actuation_energy_separation(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """PSA-01: Separate control signal (3-15 psig -> 4-20 mA/digital) from actuation energy; flags PSA-E001."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    # PSA-E001: 3-15 psig / pneumatic signal or actuator completely vanished everywhere
    wrong_pat = re.compile(
        r"(?:3[\s–-]*15\s*psig|공압\s*(?:제어\s*)?신호|공압\s*액추에이터).{0,28}"
        r"(?:모든\s*현장에서\s*)?(?:완전히\s*(?:사라졌|없어졌)|완전\s*소멸|전혀\s*(?:쓰|사용되)지\s*않|"
        r"전면\s*대체되어\s*존재하지\s*않)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_signal = bool(
        re.search(
            r"(?:정보|명령|제어)\s*신호|3[\s–-]*15\s*psig|4[\s–-]*20\s*ma|디지털\s*통신",
            full,
        )
    )
    has_energy = bool(
        re.search(
            r"구동\s*에너지|구동\s*방식|구동원|동력원|계기용\s*공기|전동기\s*전원",
            full,
        )
    )
    has_separation_and_shift = bool(
        re.search(r"분리|구분|별개|다르|이동|대체", full)
        and re.search(r"공압\s*(?:액추에이터|구동)", full)
        and re.search(r"4[\s–-]*20\s*ma|디지털|3[\s–-]*15\s*psig|공압\s*신호", full)
    )
    spans = _collect_spans(
        lines,
        re.compile(
            r"3[\s–-]*15\s*psig|4[\s–-]*20\s*ma|구동\s*에너지|정보.{0,4}명령\s*신호|공압\s*(?:신호|액추에이터)"
        ),
    )

    if has_signal and has_energy and has_separation_and_shift:
        return "SATISFIED", spans
    if has_signal and (has_energy or has_separation_and_shift):
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_psa_02_dcs_hart_positioner_hybrid_loop(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """PSA-02: Hybrid DCS 4-20 mA/HART -> digital positioner -> pneumatic actuator; flags PSA-E002, PSA-E003."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    # PSA-E002: HART auto-displays all diagnostics in DCS without support/config
    # PSA-E003: separate external I/P always required with digital positioner
    wrong_pat = re.compile(
        r"(?<![a-z])hart(?![a-z]).{0,28}(?:달기만|설치만|연결만).{0,24}모든\s*진단.{0,16}자동.{0,12}(?:dcs|표시)|"
        r"(?<![a-z])hart(?![a-z]).{0,24}(?:모듈|ams|호스트).{0,15}(?:지원|설정)\s*없이.{0,18}자동|"
        r"디지털\s*(?:밸브\s*)?포지셔너.{0,28}(?:별도|외장|외부)\s*i\s*/\s*p.{0,18}(?:항상\s*필수|반드시\s*필요|무조건\s*필요)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_hybrid_chain = bool(
        re.search(r"(?<![a-z])dcs(?![a-z])|분산\s*제어\s*시스템|아날로그\s*출력", full)
        and re.search(r"포지셔너|positioner", full)
        and re.search(r"계기용\s*공기|공압\s*(?:출력|릴레이)|액추에이터\s*챔버", full)
    )
    has_ip_or_hart_condition = bool(
        re.search(
            r"i\s*/\s*p.{0,16}(?:내장|포함)|별도\s*(?:외장\s*)?i\s*/\s*p.{0,14}(?:항상\s*필요|필수).{0,10}아|"
            r"(?:입력\s*모듈|통신\s*경로|호스트|ams|자산\s*관리).{0,24}(?:지원|설정)",
            full,
        )
    )
    spans = _collect_spans(
        lines,
        re.compile(
            r"하이브리드|디지털\s*(?:밸브\s*)?포지셔너|i\s*/\s*p|(?<![a-z])hart(?![a-z])|(?<![a-z])ams(?![a-z])|계기용\s*공기"
        ),
    )

    if has_hybrid_chain and has_ip_or_hart_condition:
        return "SATISFIED", spans
    if has_hybrid_chain or (
        re.search(r"(?<![a-z])hart(?![a-z])", full)
        and re.search(r"포지셔너|ams|입력\s*모듈|진단", full)
    ):
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_psa_03_spring_return_stored_energy_failsafe(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """PSA-03: Spring-return stored mechanical energy & fault-event differentiation; flags PSA-E004."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    # PSA-E004: air pressure (not spring) drives fail-safe on air loss, or all fault events give identical fail position
    wrong_pat = re.compile(
        r"공기\s*상실.{0,22}(?:공기압|압축\s*공기)(?:으로|에\s*의해|가)\s*fail[\s-]*safe|"
        r"스프링\s*리턴.{0,28}모든\s*(?:고장|사건).{0,18}(?:항상\s*)?동일.{0,12}fail\s*position"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_spring_energy = bool(
        re.search(r"스프링\s*리턴|spring[\s-]*return", full)
        and re.search(r"기계\s*에너지|저장\s*(?:된\s*)?에너지|스프링\s*(?:힘|반력|에너지)", full)
        and re.search(r"공기\s*상실|fail[\s-]*safe|fail\s*(?:open|close|position)|안전\s*위치", full)
    )
    has_fault_differentiation = bool(
        re.search(
            r"신호\s*단절|전원\s*상실|챔버\s*누설|솔레노이드\s*탈전|고장\s*(?:종류|사건)|"
            r"복동형|double[\s-]*acting|리시버|축압기|lock[\s-]*up",
            full,
        )
    )
    spans = _collect_spans(
        lines,
        re.compile(
            r"스프링\s*리턴|기계\s*에너지|저장\s*에너지|fail[\s-]*(?:safe|open|close|position)|복동형|솔레노이드\s*탈전|신호\s*단절"
        ),
    )

    if has_spring_energy and has_fault_differentiation:
        return "SATISFIED", spans
    if has_spring_energy or (
        re.search(r"스프링\s*리턴|spring[\s-]*return", full) and has_fault_differentiation
    ):
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_psa_04_pneumatic_thrust_force_balance_limits(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """PSA-04: Fair ≈ Pgauge × Aeffective and net available thrust factors; flags PSA-E005."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    # PSA-E005: pneumatic always stronger, or P×A alone determines net thrust without friction/spring
    wrong_pat = re.compile(
        r"공압.{0,22}(?:항상|무조건)\s*(?:추력|힘)이\s*(?:더\s*)?세|"
        r"fair\s*[=≈]\s*p.{0,12}a.{0,16}만으로.{0,22}(?:마찰|스프링\s*반력).{0,10}없이\s*(?:순\s*)?추력"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_force_eq = bool(
        re.search(
            r"fair|pgauge|aeffective|유효\s*면적.{0,18}(?:공기압|압력)|"
            r"(?:다이어프램|피스톤).{0,16}(?:유효\s*면적|추력)",
            full,
        )
    )
    net_factors = sum(
        bool(cond)
        for cond in (
            re.search(r"스프링\s*반력", full),
            re.search(r"패킹.{0,8}마찰|기계\s*마찰|마찰", full),
            re.search(r"공급\s*압력\s*저하|유효\s*면적\s*변화", full),
            re.search(r"유체력|시트\s*하중|힘[\s-]*스트로크|순\s*(?:가용\s*)?추력", full),
        )
    )
    spans = _collect_spans(
        lines,
        re.compile(r"fair|pgauge|aeffective|유효\s*면적|순\s*(?:가용\s*)?추력|스프링\s*반력|패킹.{0,8}마찰|힘[\s-]*스트로크"),
    )

    if has_force_eq and net_factors >= 2:
        return "SATISFIED", spans
    if has_force_eq or net_factors >= 2:
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_psa_05_hazardous_area_protection_non_exclusivity(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """PSA-05: Hazardous-area Ex is not exclusive to pneumatics & pneumatic accessories need Ex check; flags PSA-E006."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    # PSA-E006: only pneumatic can be used in Ex zones / pneumatic needs no Ex check on accessories
    wrong_pat = re.compile(
        r"위험\s*(?:지역|장소).{0,22}공압만\s*(?:쓸\s*수\s*있|사용\s*가능).{0,22}전동식.{0,12}(?:불가|사용할\s*수\s*없)|"
        r"공압\s*액추에이터.{0,26}(?:포지셔너|솔레노이드|리미트\s*스위치|전기\s*부품).{0,20}방폭.{0,12}(?:불필요|필요\s*없|검토할\s*필요)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_electric_ex = bool(
        re.search(r"방폭|위험\s*(?:지역|장소)", full)
        and re.search(
            r"본질\s*안전|intrinsic\s*safety|보호\s*방식|인증|전기기기|전동.{0,12}(?:적용|가능)|독점.{0,8}아니|장점만",
            full,
        )
    )
    has_accessory_ex = bool(
        re.search(r"포지셔너|솔레노이드|리미트\s*스위치|전기\s*부[품속]", full)
        and re.search(r"방폭|위험\s*(?:지역|장소)|적합성|인증|별도.{0,10}확인", full)
    )
    spans = _collect_spans(
        lines,
        re.compile(r"방폭|위험\s*(?:지역|장소)|본질\s*안전|intrinsic\s*safety|솔레노이드|리미트\s*스위치"),
    )

    if has_electric_ex and has_accessory_ex:
        return "SATISFIED", spans
    if has_electric_ex or has_accessory_ex:
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_psa_06_brownfield_modernization_and_utility_tradeoffs(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """PSA-06: Brownfield incremental modernization & instrument-air utility constraints."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    has_brownfield = bool(
        re.search(r"brownfield|브라운필드|기존\s*(?:설비|플랜트|밸브|공압\s*배관)|단계적\s*개조", full)
        and re.search(r"유지|개조|포지셔너|dcs|인터페이스|정비|생애주기", full)
    )
    has_air_utility = bool(
        re.search(r"계기용\s*공기|공압\s*공급|공기\s*공급", full)
        and re.search(
            r"무한|무고장|신뢰도|품질|용량|누설|동결|부식|소음|에너지\s*비용",
            full,
        )
    )
    spans = _collect_spans(
        lines,
        re.compile(r"brownfield|브라운필드|단계적\s*개조|기존\s*(?:밸브|공압\s*배관)|계기용\s*공기|누설|동결|부식"),
    )

    if has_brownfield and has_air_utility:
        return "SATISFIED", spans
    if has_brownfield or has_air_utility:
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_psa_07_electric_fail_to_position_and_holistic_selection(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """PSA-07: Electric fail-to-position capability & holistic actuator selection criteria; flags PSA-E007."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    # PSA-E007: electric actuator cannot do fail-safe / only pneumatic can
    wrong_pat = re.compile(
        r"전동\s*(?:액추에이터|구동기|방식)?(?:은|는)\s*fail[\s-]*safe.{0,14}(?:불가능|안\s*되|못\s*하)|"
        r"공압(?:식)?만\s*fail[\s-]*safe(?:가|이)?\s*가능"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_electric_ftp = bool(
        re.search(r"전동\s*(?:액추에이터|구동|식)|전기유압", full)
        and re.search(r"배터리|커패시터|축전기|스프링|전기유압|저장\s*에너지|backup", full)
        and re.search(r"fail[\s-]*to[\s-]*position|fail[\s-]*safe|전원\s*상실|특정\s*위치", full)
    )
    criteria_count = sum(
        bool(cond)
        for cond in (
            re.search(r"추력|토크", full),
            re.search(r"스트로크\s*시간|응답\s*속도", full),
            re.search(r"동작\s*빈도|duty", full),
            re.search(r"fail\s*위치|fail[\s-]*to[\s-]*position", full),
            re.search(r"유틸리티|전원.{0,6}공기", full),
            re.search(r"생애주기\s*비용|유지보수|위험지역\s*인증|주변\s*환경", full),
        )
    )
    spans = _collect_spans(
        lines,
        re.compile(
            r"전동\s*(?:액추에이터|식)|fail[\s-]*to[\s-]*position|배터리|커패시터|전기유압|생애주기\s*비용|선정\s*기준"
        ),
    )

    if has_electric_ftp and criteria_count >= 3:
        return "SATISFIED", spans
    if has_electric_ftp or criteria_count >= 2:
        return "PARTIAL", spans
    return "MISSING", []


def evaluate_psa_08_sis_esd_sil_verification_boundary(
    answer_text: str,
) -> tuple[str, list[dict[str, int]]]:
    """PSA-08: Spring-return structure alone does not prove SIS/ESD or SIL; flags PSA-E008."""
    lines = _iter_line_spans(answer_text)
    full = _norm(answer_text)

    # PSA-E008: spring-return structure alone guarantees/proves SIS/ESD or SIL
    wrong_pat = re.compile(
        r"스프링\s*리턴.{0,22}(?:구조)?만으로.{0,22}(?:sis|esd|sil|안전\s*기능).{0,15}(?:보장|입증|달성|확보)"
    )
    wrong_spans = _find_wrong_spans(lines, wrong_pat)
    if wrong_spans:
        return "WRONG", wrong_spans

    has_sis_sil = bool(
        re.search(r"(?<![a-z])(?:sis|esd|sil)(?![a-z])|안전\s*기능|안전\s*무결성", full)
    )
    has_non_proof = bool(
        re.search(r"스프링\s*리턴|공압\s*액추에이터", full)
        and re.search(r"별도|별개|입증.{0,10}(?:되는\s*것은\s*아니|않|불가)|보장.{0,10}않", full)
    )
    has_verification = bool(
        re.search(r"위험\s*분석|안전\s*설계|고장\s*모드|솔레노이드|공압\s*회로|검증", full)
    )
    spans = _collect_spans(
        lines,
        re.compile(r"(?<![a-z])(?:sis|esd|sil)(?![a-z])|안전\s*기능|안전\s*설계|위험\s*분석"),
    )

    if has_sis_sil and has_non_proof and has_verification:
        return "SATISFIED", spans
    if has_sis_sil and (has_non_proof or has_verification):
        return "PARTIAL", spans
    return "MISSING", []
