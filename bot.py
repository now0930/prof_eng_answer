#!/usr/bin/env python3
import json
import math
import os
import re
import time
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from grading_agents import run_agent_pipeline
from grading.scoring.grade_output_summarizer import summarize_grade_for_telegram
from grading.providers.settings import get_chat_provider, set_chat_provider, reset_chat_provider, provider_label
from grading.scoring.grade_score_reconciler import reconcile_grade_score
from grading.scoring.deterministic_primary_grader import DeterministicPrimaryError
from grading.scoring.grade_submission_normalizer import (
    attach_submission_normalization,
    normalize_grade_submission,
)

# Container deployments keep the historical default; host/CI and reproducibility
# runners may provide an explicit repository root without changing grading logic.
BASE_DIR = Path(os.getenv("PROF_ENG_BASE_DIR", "/workspace/prof_eng_answer")).resolve()
DATA_DIR = BASE_DIR / "data"
SESSIONS_DIR = DATA_DIR / "sessions"
LOG_DIR = BASE_DIR / "logs"
RUBRIC_FILE = BASE_DIR / "rubrics" / "default.json"
STATE_FILE = DATA_DIR / "state.json"
LOG_FILE = LOG_DIR / "prof_eng_answer.log"

TELEGRAM_TOKEN = (
    os.getenv("TELEGRAM_TOKEN")
    or os.getenv("TELEGRAM_BOT_TOKEN")
    or os.getenv("BOT_TOKEN")
)

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://ollama:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "hermes3:latest")
OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "900"))
AUTHORIZED_CHAT_ID = os.getenv("PROF_ENG_CHAT_ID", "").strip()


HELP_TEXT = """
기술사 답안 채점 MVP

사용 순서:

1) 새 세션 시작
/new

2) 답안지 사진 3장 업로드
가능하면 사진보다 파일로 업로드하세요.

3) Google OCR 텍스트 채점
/grade
문제: ○○○에 대해 설명하시오.
배점: 25
답안:
1. 서론
...
2. 본론
...
3. 결론
...

기타 명령:
/status  현재 세션 상태
/rubric  현재 채점 기준 보기
/review <topic_id 또는 주제명>  원하는 주제 바로 복습
/help    도움말
/provider 현재 LLM Provider 확인
/provider auto|gemini|clova|reset
/review done <topic_id>  선택한 주제의 복습 완료 기록
""".strip()


def ensure_dirs():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)


def log(msg):
    """로그를 stdout에 한 번만 기록한다.

    서비스 실행 스크립트가 stdout/stderr를
    logs/prof_eng_answer.log로 리다이렉트하므로,
    여기서 같은 파일에 직접 append하면 로그가 중복된다.
    """
    ensure_dirs()
    line = f"[{datetime.now().isoformat(timespec='seconds')}] {msg}"
    print(line, flush=True)


def load_state():
    ensure_dirs()
    default_state = {
        "last_update_id": 0,
        "chats": {},
    }

    try:
        if not STATE_FILE.exists():
            return default_state

        state = json.loads(
            STATE_FILE.read_text(
                encoding="utf-8"
            )
        )

        if not isinstance(state, dict):
            raise ValueError(
                "state root must be a JSON object"
            )

        last_update_id = state.get(
            "last_update_id",
            0,
        )

        if (
            isinstance(last_update_id, bool)
            or not isinstance(last_update_id, int)
            or last_update_id < 0
        ):
            raise ValueError(
                "state.last_update_id must be "
                "a non-negative integer"
            )

        chats = state.get("chats", {})

        if not isinstance(chats, dict):
            raise ValueError(
                "state.chats must be a JSON object"
            )

        state["last_update_id"] = (
            last_update_id
        )
        state["chats"] = chats

        return state

    except (
        OSError,
        UnicodeError,
        ValueError,
        TypeError,
    ) as error:
        print(
            "[bot] state load failed; "
            "using default state: "
            f"{error!r}"
        )
        return default_state


def save_state(state):
    tmp = STATE_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(STATE_FILE)


def tg_api(method, params=None):
    if not TELEGRAM_TOKEN:
        raise RuntimeError("TELEGRAM_TOKEN 또는 TELEGRAM_BOT_TOKEN 환경변수가 없습니다.")

    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/{method}"
    data = None
    if params is not None:
        data = urllib.parse.urlencode(params).encode("utf-8")

    req = urllib.request.Request(url, data=data)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))



# === send boundary legacy GENERAL cleanup v1 ===
def _cleanup_legacy_general_text_for_send(text):
    """Clean legacy GENERAL wording before any Telegram send."""
    if not isinstance(text, str):
        return text

    import re

    out = text

    out = re.sub(
        r"\s*문제 유형은\s*GENERAL\(일반 설명형\)로 판단하고,\s*C항목은 해당 유형의 Fact 설명 렌즈로 평가했습니\s*다\.?",
        "",
        out,
    )

    out = re.sub(
        r"\s*문제 유형은\s*GENERAL\(일반 설명형\)로 판단했습니다\.?",
        "",
        out,
    )

    out = re.sub(
        r"-\s*C항목 보완:\s*일반 설명형 유형에서는\s*'[^']*'\s*를 충족하도록 답안을 전개하세요\.",
        "- C항목 보완: 문제 유형 lens에 맞는 핵심 fact, 적용 범위, 구성·절차·판정 기준, 실무 의미를 구조적으로 설명하세요.",
        out,
    )

    out = re.sub(
        r"C항목 보완:\s*일반 설명형 유형에서는\s*'[^']*'\s*를 충족하도록 답안을 전개하세요\.",
        "C항목 보완: 문제 유형 lens에 맞는 핵심 fact, 적용 범위, 구성·절차·판정 기준, 실무 의미를 구조적으로 설명하세요.",
        out,
    )

    out = re.sub(r"[ \t]{2,}", " ", out)
    out = re.sub(r"\n{3,}", "\n\n", out)

    return out.strip()


def send_message(chat_id, text):
    text = _cleanup_legacy_general_text_for_send(text)
    text = text or ""
    max_len = 3900

    chunks = []
    while len(text) > max_len:
        cut = text.rfind("\n", 0, max_len)
        if cut < 1000:
            cut = max_len
        chunks.append(text[:cut])
        text = text[cut:].lstrip()
    chunks.append(text)

    for chunk in chunks:
        tg_api("sendMessage", {
            "chat_id": chat_id,
            "text": chunk,
            "disable_web_page_preview": "true"
        })


def get_updates(offset):
    return tg_api("getUpdates", {
        "timeout": 30,
        "offset": offset,
        "allowed_updates": json.dumps(["message"], ensure_ascii=False)
    })


def get_file_path(file_id):
    res = tg_api("getFile", {"file_id": file_id})
    if not res.get("ok"):
        raise RuntimeError(f"getFile 실패: {res}")
    return res["result"]["file_path"]


def download_telegram_file(file_id, dest):
    file_path = get_file_path(file_id)
    url = f"https://api.telegram.org/file/bot{TELEGRAM_TOKEN}/{file_path}"
    with urllib.request.urlopen(url, timeout=120) as resp:
        dest.write_bytes(resp.read())
    return dest


def chat_allowed(chat_id):
    if not AUTHORIZED_CHAT_ID:
        return True
    return str(chat_id) == AUTHORIZED_CHAT_ID


def new_session(chat_id, state):
    # COLLISION_SAFE_SESSION_ID_V1
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    sid = f"{timestamp}_{chat_id}"
    session_dir = SESSIONS_DIR / sid
    collision_index = 1

    while session_dir.exists():
        sid = (
            f"{timestamp}_{collision_index}_{chat_id}"
        )
        session_dir = SESSIONS_DIR / sid
        collision_index += 1
    (session_dir / "images").mkdir(parents=True, exist_ok=True)

    state["chats"][str(chat_id)] = {
        "active_session": sid,
        "created_at": datetime.now().isoformat(timespec="seconds")
    }
    save_state(state)

    meta = {
        "session_id": sid,
        "chat_id": chat_id,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "images": [],
        "status": "created"
    }
    (session_dir / "meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
    return sid


def get_active_session(chat_id, state):
    chat = state["chats"].get(str(chat_id)) or {}
    sid = chat.get("active_session")
    if not sid:
        sid = new_session(chat_id, state)
    return sid


def load_meta(sid):
    path = SESSIONS_DIR / sid / "meta.json"
    if not path.exists():
        return {"session_id": sid, "images": [], "status": "unknown"}
    return json.loads(path.read_text(encoding="utf-8"))


def save_meta(sid, meta):
    path = SESSIONS_DIR / sid / "meta.json"
    path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")


def save_incoming_image(message, chat_id, state):
    sid = get_active_session(chat_id, state)
    session_dir = SESSIONS_DIR / sid
    image_dir = session_dir / "images"
    image_dir.mkdir(parents=True, exist_ok=True)

    file_id = None
    ext = ".jpg"

    if "photo" in message:
        photo = message["photo"][-1]
        file_id = photo["file_id"]
        ext = ".jpg"
    elif "document" in message:
        doc = message["document"]
        file_id = doc["file_id"]
        name = doc.get("file_name", "document")
        ext = Path(name).suffix or ".bin"
    else:
        return None

    idx = len(list(image_dir.glob("*"))) + 1
    dest = image_dir / f"page_{idx:02d}{ext}"
    download_telegram_file(file_id, dest)

    meta = load_meta(sid)
    meta.setdefault("images", []).append(str(dest))
    meta["status"] = "images_received"
    save_meta(sid, meta)

    return sid, dest, len(meta["images"])


def load_rubric():
    return json.loads(RUBRIC_FILE.read_text(encoding="utf-8"))


def build_prompt(raw_text, rubric, sid, image_count):
    return f"""
너는 기술사 논술형 답안 채점자다.

절대 규칙:
- OCR 텍스트에 없는 내용을 임의로 보완하지 마라.
- 점수는 항목별 배점 합산으로 산정하라.
- 장점과 감점 사유를 분리하라.
- 채점 기준이 부족하면 "임시 판단"이라고 표시하라.
- 결과는 반드시 JSON 하나만 출력하라.
- JSON 밖의 설명은 쓰지 마라.

세션 ID:
{sid}

첨부 이미지 수:
{image_count}
이미지는 원본 보관용이다. 채점은 사용자가 제공한 OCR 텍스트 기준으로 한다.

채점 기준:
{json.dumps(rubric, ensure_ascii=False, indent=2)}

사용자 입력:
{raw_text}

아래 JSON 형식으로만 답하라:
{{
  "session_id": "{sid}",
  "total_score": 0,
  "max_score": 25,
  "score_range": "예: 14~16",
  "grade_confidence": "high|medium|low",
  "one_line_summary": "한 줄 총평",
  "breakdown": [
    {{
      "item": "항목명",
      "score": 0,
      "max": 0,
      "reason": "점수 사유"
    }}
  ],
  "strengths": ["장점1", "장점2"],
  "weaknesses": ["약점1", "약점2"],
  "missing_keywords": ["누락 키워드1", "누락 키워드2"],
  "rewrite_advice": ["보완점1", "보완점2"],
  "model_answer_outline": ["모범 답안 목차1", "모범 답안 목차2"],
  "next_practice_focus": ["다음 연습 포인트1", "다음 연습 포인트2"]
}}
""".strip()



from grading.scoring.telegram_formatter import (
    _display_score,
    _filter_advice_for_logic_check,
    _filter_strengths_for_logic_check,
    _filter_weaknesses_for_logic_check,
    _format_question_type_coverage_display,
    _format_result_core,
    _logic_check_display_items,
    _logic_check_has_fatal,
    _qtype_find_grade_for_display,
    _qtype_short_join,
    format_result as _format_result_impl,
    normalize_grade_for_display,
)


def _clean_display_list(items):
    if not items:
        return []

    if isinstance(items, str):
        items = [items]

    cleaned = []
    for item in items:
        text = str(item).strip()
        if not text:
            continue
        if text in {"없음", "없습니다", "해당 없음", "None", "null", "-"}:
            continue
        if text not in cleaned:
            cleaned.append(text)

    return cleaned


def _build_ollama_request(prompt):
    from grading.providers.sampling import (
        build_llm_request_contract,
    )

    options = {
        "temperature": 0.0,
        "top_p": 1.0,
        "top_k": 64,
        "seed": 0,
        "num_predict": 4096,
    }

    payload = {
        "model": OLLAMA_MODEL,
        "stream": False,
        "format": "json",
        "options": options,
        "messages": [
            {
                "role": "system",
                "content": (
                    "너는 기술사 답안 채점자다. "
                    "반드시 JSON만 출력한다."
                ),
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
    }

    request_contract = (
        build_llm_request_contract(
            provider="ollama",
            model=OLLAMA_MODEL,
            prompt=prompt,
            requested_sampling={
                "temperature": 0.0,
                "top_p": 1.0,
                "candidate_count": 1,
                "top_k": 64,
                "seed": 0,
            },
            applied_sampling={
                "temperature": options[
                    "temperature"
                ],
                "top_p": options["top_p"],
                "candidate_count": 1,
                "top_k": options["top_k"],
                "seed": options["seed"],
                "num_predict": options[
                    "num_predict"
                ],
            },
            unsupported_settings=[],
        )
    )

    return payload, request_contract


def _call_ollama(
    prompt,
    *,
    include_metadata=False,
):
    url = OLLAMA_URL + "/api/chat"

    payload, request_contract = (
        _build_ollama_request(prompt)
    )

    encoded_payload = json.dumps(
        payload,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=encoded_payload,
        headers={
            "Content-Type": "application/json"
        },
        method="POST",
    )

    with urllib.request.urlopen(
        req,
        timeout=OLLAMA_TIMEOUT,
    ) as resp:
        data = json.loads(
            resp.read().decode("utf-8")
        )

    content = (
        data.get("message", {})
        .get("content", "")
    )

    if include_metadata:
        return {
            "content": content,
            "llm_request": request_contract,
        }

    return content


def call_ollama(prompt):
    return _call_ollama(
        prompt,
        include_metadata=False,
    )


def call_ollama_score_adjudicator(prompt):
    return _call_ollama(
        prompt,
        include_metadata=True,
    )



# === BOT_FINAL_GRADE_PERSISTENCE_V1 ===
def _finalize_grade_before_bot_persistence(
    parsed,
):
    if not isinstance(parsed, dict):
        return parsed

    from grading_agents import finalize_grade_after_score_reconciliation

    output = finalize_grade_after_score_reconciliation(parsed)

    if isinstance(output, dict):
        reconciliation = output.get(
            "verified_defect_reconciliation"
        )

        if isinstance(reconciliation, dict):
            reconciliation[
                "bot_persistence"
            ] = {
                "marker": (
                    "BOT_FINAL_GRADE_PERSISTENCE_V1"
                ),
                "position": (
                    "after_reconcile_grade_score_"
                    "before_grade_json_write"
                ),
                "score_effect": "none",
            }

    return output


def grade_answer(chat_id, raw_text, state):
    sid = get_active_session(chat_id, state)
    session_dir = SESSIONS_DIR / sid
    session_dir.mkdir(parents=True, exist_ok=True)

    meta = load_meta(sid)
    image_count = len(meta.get("images", []))
    rubric = load_rubric()

    raw_submission = raw_text
    submission_normalization = normalize_grade_submission(
        raw_submission
    )
    raw_text = submission_normalization[
        "normalized_text"
    ]
    (session_dir / "input.raw.txt").write_text(
        raw_submission,
        encoding="utf-8",
    )
    (session_dir / "input.txt").write_text(
        raw_text,
        encoding="utf-8",
    )
    (session_dir / "input.normalized.txt").write_text(
        raw_text,
        encoding="utf-8",
    )
    normalization_evidence = {
        key: value
        for key, value in submission_normalization.items()
        if key not in {
            "normalized_text",
            "answer_text",
        }
    }
    (session_dir / "submission_normalization.json").write_text(
        json.dumps(
            normalization_evidence,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    boundary = submission_normalization.get(
        "question_answer_boundary"
    ) or {}
    if (
        not submission_normalization.get("question_text")
        or not submission_normalization.get("answer_text")
        or boundary.get("manual_review_required")
    ):
        # Preserve the submitted original and normalization evidence, but do
        # not let an uncertain boundary reach topic routing or scoring.
        meta["status"] = "input_review_required"
        meta["input_boundary_status"] = boundary.get("status")
        save_meta(sid, meta)
        return sid, {"input_review_required": True}, None

    try:
        raw_result, parsed = run_agent_pipeline(
            call_ollama_fn=call_ollama,
            raw_text=raw_text,
            rubric=rubric,
            sid=sid,
            image_count=image_count,
            session_dir=session_dir,
            qualitative_de_provider=get_chat_provider(chat_id),
            require_d_intent_llm=(
                (os.getenv("VALIDATION_LIVE_API") or "").strip() != "0"
            ),
        )
    except DeterministicPrimaryError as exc:
        if exc.failure_stage not in {"deterministic_topic_routing", "llm_api_key_error"}:
            raise
        occurred_at = datetime.now().isoformat(timespec="seconds")
        failure = {
            "schema_version": "grading_failure.v1",
            "session_id": sid,
            "failure_stage": exc.failure_stage,
            "reason": str(exc),
            "routing_context": exc.failure_context or {},
            "occurred_at": occurred_at,
            "telegram_notification": {"status": "pending"},
        }
        (session_dir / "grading_failure.json").write_text(
            json.dumps(failure, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        meta["status"] = "grading_abstained"
        meta["grading_failure"] = {
            "session_id": sid,
            "failure_stage": exc.failure_stage,
            "occurred_at": occurred_at,
        }
        save_meta(sid, meta)
        if exc.failure_stage == "llm_api_key_error":
            err_reason = (exc.failure_context or {}).get("reason") or "llm_api_key_error"
            log(
                f"grading stopped session={sid} "
                f"failure_stage={exc.failure_stage} reason={err_reason}"
            )
            return sid, {
                "llm_key_error": True,
                "failure_stage": exc.failure_stage,
                "error_reason": err_reason,
            }, None
        hold_reason = (exc.failure_context or {}).get("hold_reason") or str(exc)
        log(
            f"grading stopped session={sid} "
            f"failure_stage={exc.failure_stage} hold_reason={hold_reason}"
        )
        return sid, {
            "topic_routing_abstained": True,
            "failure_stage": exc.failure_stage,
        }, None

    if parsed:
        parsed = reconcile_grade_score(
            parsed=parsed,
            raw_text=raw_text,
            call_llm_fn=(
                call_ollama_score_adjudicator
            ),
        )

        # BOT_FINAL_GRADE_PERSISTENCE_V1
        parsed = (
            _finalize_grade_before_bot_persistence(
                parsed
            )
        )
        parsed = attach_submission_normalization(
            parsed,
            normalization_evidence,
        )
        if parsed.get("marker") != "DETERMINISTIC_GRADING_PRIMARY_V1":
            from grading.scoring.verdict_consistency import (
                enforce_final_decision_consistency,
            )
            parsed = enforce_final_decision_consistency(
                parsed
            )

        if parsed.get("marker") == "DETERMINISTIC_GRADING_PRIMARY_V1":
            argon_applied = parsed.get("llm_score_authority") == "D_E_ONLY"
            parsed["backend"] = (
                "deterministic_abc_qualitative_de" if argon_applied else "deterministic"
            )
            de_evaluation = parsed.get("qualitative_de_evaluation") or {}
            parsed["model"] = de_evaluation.get("model_id") if argon_applied else None
        else:
            parsed["backend"] = "ollama"
            parsed["model"] = OLLAMA_MODEL

        (session_dir / "grade.json").write_text(
            json.dumps(parsed, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )

        topic_id = parsed.get("topic_id") or parsed.get("inferred_topic_id")
        if topic_id:
            try:
                from study.learning_runtime import record_completed_grade
                from study.training_history import TrainingHistoryStore

                history_path = Path(
                    os.getenv("TRAINING_HISTORY_DB")
                    or (DATA_DIR / "training_history.sqlite3")
                )
                if not history_path.is_absolute():
                    history_path = BASE_DIR / history_path
                snapshot = record_completed_grade(
                    TrainingHistoryStore(history_path),
                    learner_id=str(chat_id),
                    sid=sid,
                    grade=parsed,
                    submission_normalization=submission_normalization,
                    master_directory=BASE_DIR / "master_topic_packs",
                    session_directory=session_dir,
                )
                log(
                    "learning history saved: "
                    f"session={sid} attempt={snapshot['attempt_id']} "
                    f"queue_items={len(snapshot['queue']['items'])}"
                )
            except Exception as exc:
                # Learning history is a secondary write. It must never alter
                # the already finalized grade or block the grading response.
                try:
                    log(f"learning history write failed for {sid}: {exc}")
                except Exception:
                    pass

    meta["status"] = "graded"
    meta["graded_at"] = datetime.now().isoformat(timespec="seconds")
    meta["model"] = (
        None
        if isinstance(parsed, dict)
        and parsed.get("marker") == "DETERMINISTIC_GRADING_PRIMARY_V1"
        else OLLAMA_MODEL
    )
    meta["agent_pipeline"] = "2026-06-27-agent-v1"
    save_meta(sid, meta)

    return sid, raw_result, parsed



def format_result(*args, **kwargs):
    kwargs.setdefault("call_ollama_fn", call_ollama)
    kwargs.setdefault("summarize_fn", summarize_grade_for_telegram)
    return _format_result_impl(*args, **kwargs)


GRADE_END_MARKERS = {"끝", "끝.", "/end", "/done"}
GRADE_CANCEL_MARKERS = {"/cancel", "/grade_cancel"}


def _norm_line(value):
    return str(value or "").strip()


def _contains_grade_end_marker(text):
    lines = [_norm_line(line) for line in str(text or "").splitlines()]
    return any(line in GRADE_END_MARKERS for line in lines)


def _remove_grade_end_markers(text):
    kept = []
    for line in str(text or "").splitlines():
        if _norm_line(line) in GRADE_END_MARKERS:
            continue
        kept.append(line)
    return "\n".join(kept).strip()


def _chat_state(state, chat_id):
    state.setdefault("chats", {})
    return state["chats"].setdefault(str(chat_id), {})


def _has_pending_grade(chat_id, state):
    chat = _chat_state(state, chat_id)
    pending = chat.get("pending_grade")
    return (
        isinstance(pending, dict)
        and pending.get("active") is True
        and isinstance(pending.get("parts"), list)
    )


def _start_pending_grade(chat_id, state, first_text=""):
    chat = _chat_state(state, chat_id)
    parts = []
    if str(first_text or "").strip():
        parts.append(str(first_text).strip())

    chat["pending_grade"] = {
        "active": True,
        "parts": parts,
        "started_at": datetime.now().isoformat(timespec="seconds"),
    }
    save_state(state)


def _append_pending_grade(chat_id, state, text):
    chat = _chat_state(state, chat_id)
    pending = chat.get("pending_grade")
    if not isinstance(pending, dict):
        pending = {
            "active": True,
            "parts": [],
            "started_at": datetime.now().isoformat(timespec="seconds"),
        }
        chat["pending_grade"] = pending

    pending.setdefault("parts", [])
    pending["parts"].append(str(text or ""))
    pending["updated_at"] = datetime.now().isoformat(timespec="seconds")
    save_state(state)


def _clear_pending_grade(chat_id, state):
    chat = _chat_state(state, chat_id)
    chat.pop("pending_grade", None)
    save_state(state)


# === GRADE_SESSION_ISOLATION_V1 ===
def _ensure_fresh_grade_session(
    chat_id,
    state,
):
    sid = get_active_session(
        chat_id,
        state,
    )
    meta = load_meta(sid)
    status = str(
        meta.get("status") or ""
    ).strip().lower()

    if status in {"graded", "grading_abstained"}:
        sid = new_session(
            chat_id,
            state,
        )

    return sid


def _notify_llm_key_error(chat_id, sid, raw_result):
    if not isinstance(raw_result, dict) or not raw_result.get("llm_key_error"):
        return False

    failure_path = SESSIONS_DIR / sid / "grading_failure.json"
    failure = json.loads(failure_path.read_text(encoding="utf-8"))
    reason = str(raw_result.get("error_reason") or "")
    if reason == "missing_api_key":
        message = (
            "LLM API 키가 설정되지 않아 의도 기반 채점을 진행할 수 없어 채점을 중단했습니다.\n"
            "API 키(GEMINI_API_KEY 또는 CLOVA_API_KEY) 설정을 확인한 뒤 다시 시도해 주세요."
        )
    else:
        message = (
            "LLM API 키 인증 오류로 의도 기반 채점을 진행할 수 없어 채점을 중단했습니다.\n"
            "API 키 유효성과 권한을 확인한 뒤 다시 시도해 주세요."
        )
    try:
        send_message(chat_id, message)
    except Exception as exc:
        failure["telegram_notification"] = {
            "status": "failed",
            "failure_stage": "telegram_notification",
            "error_type": type(exc).__name__,
        }
        failure_path.write_text(
            json.dumps(failure, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        log(
            f"llm key error notice failed session={sid} "
            f"error={type(exc).__name__}"
        )
        return True

    failure["telegram_notification"] = {
        "status": "sent",
        "sent_at": datetime.now().isoformat(timespec="seconds"),
    }
    failure_path.write_text(
        json.dumps(failure, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return True


def _notify_topic_routing_abstention(chat_id, sid, raw_result):
    if not isinstance(raw_result, dict) or not raw_result.get("topic_routing_abstained"):
        return False

    failure_path = SESSIONS_DIR / sid / "grading_failure.json"
    failure = json.loads(failure_path.read_text(encoding="utf-8"))
    message = "문제에 맞는 채점 기준을 확정하지 못해 채점을 종료했습니다"
    try:
        send_message(chat_id, message)
    except Exception as exc:
        failure["telegram_notification"] = {
            "status": "failed",
            "failure_stage": "telegram_notification",
            "error_type": type(exc).__name__,
        }
        failure_path.write_text(
            json.dumps(failure, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        log(
            f"Telegram notification failed session={sid} "
            f"failure_stage=telegram_notification error_type={type(exc).__name__}"
        )
        return True

    failure["telegram_notification"] = {"status": "sent"}
    failure_path.write_text(
        json.dumps(failure, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return True


def _finalize_pending_grade(chat_id, state):
    chat = _chat_state(state, chat_id)
    pending = chat.pop("pending_grade", None)
    save_state(state)

    if not isinstance(pending, dict):
        send_message(chat_id, "현재 수집 중인 답안이 없습니다. /grade 로 새 채점을 시작하세요.")
        return

    parts = pending.get("parts") or []
    full_answer = _remove_grade_end_markers("\n\n".join(str(x) for x in parts)).strip()

    if not full_answer:
        send_message(chat_id, "채점할 답안 내용이 없습니다. /grade 로 다시 시작하세요.")
        return

    deterministic_requested = str(
        os.getenv("DETERMINISTIC_GRADING_PRIMARY") or ""
    ).strip().lower() in {"1", "true", "yes", "on"}
    if deterministic_requested:
        if str(os.getenv("QUALITATIVE_DE_MODE") or "off").strip().lower() == "argon":
            selected_provider = get_chat_provider(chat_id)
            de_provider_label = "Naver CLOVA" if selected_provider == "clova" else "Gemini 4 Argon"
            engine_message = (
                "채점을 시작합니다.\n"
                "A/B/C: Topic Pack + Engineering Ontology 결정론적 평가\n"
                f"D/E: {de_provider_label} 근거 제한 정성 평가(실패 시 기존 방식 사용)\n"
                "오답 상한·최종 판정: 기존 규칙"
            )
        else:
            engine_message = (
                "채점을 시작합니다.\n"
                "A/B/C: Topic Pack + Engineering Ontology 결정론적 평가\n"
                "D 의도 보정: LLM 문제 의도 기반 정성 평가(기본 활성)\n"
                "오답 상한·최종 판정: 기존 규칙"
            )
    else:
        engine_message = (
            "채점을 시작합니다.\n"
            "채점 엔진: Gemini semantic grader + Python scoring rules\n"
            f"보조 모델: {OLLAMA_MODEL}"
        )

    preflight = normalize_grade_submission(full_answer)
    preflight_boundary = preflight.get(
        "question_answer_boundary"
    ) or {}
    if (
        not preflight.get("question_text")
        or not preflight.get("answer_text")
        or preflight_boundary.get("manual_review_required")
    ):
        prepared_sid = _ensure_fresh_grade_session(
            chat_id,
            state,
        )
        sid, raw_result, _parsed = grade_answer(
            chat_id,
            full_answer,
            state,
        )
        if sid != prepared_sid:
            log(
                "grade session mismatch: "
                f"prepared={prepared_sid} actual={sid}"
            )
        if _notify_topic_routing_abstention(chat_id, sid, raw_result):
            return
        if isinstance(raw_result, dict) and raw_result.get(
            "input_review_required"
        ):
            send_message(
                chat_id,
                "문항과 답안의 경계를 확인하지 못해 채점하지 않았습니다. "
                "원문은 세션에 보존했습니다. 문항이 없다면 문제를 임의로 추정하지 않습니다.\n\n"
                "다음처럼 다시 보내 주세요:\n"
                "문제: 질문 내용을 입력\n"
                "답안:\n"
                "작성한 답안을 입력\n"
                "끝.",
            )
        return

    send_message(chat_id, engine_message)
    prepared_sid = _ensure_fresh_grade_session(
        chat_id,
        state,
    )
    sid, raw_result, parsed = grade_answer(
        chat_id,
        full_answer,
        state,
    )

    if sid != prepared_sid:
        log(
            "grade session mismatch: "
            f"prepared={prepared_sid} actual={sid}"
        )
    if _notify_topic_routing_abstention(chat_id, sid, raw_result):
        return
    if _notify_llm_key_error(chat_id, sid, raw_result):
        return
    if isinstance(raw_result, dict) and raw_result.get(
        "input_review_required"
    ):
        send_message(
            chat_id,
            "문항과 답안의 경계를 확인하지 못해 채점하지 않았습니다. "
            "원문은 세션에 보존했습니다. 문항이 없다면 문제를 임의로 추정하지 않습니다.\n\n"
            "다음처럼 다시 보내 주세요:\n"
            "문제: 질문 내용을 입력\n"
            "답안:\n"
            "작성한 답안을 입력\n"
            "끝.",
        )
        return

    send_message(chat_id, format_result(parsed, raw_result))
    send_message(chat_id, f"저장 위치: {BASE_DIR}/data/sessions/{sid}")
    if (SESSIONS_DIR / sid / "learning_history.json").exists():
        send_message(
            chat_id,
            "학습 이력을 저장했습니다. 복습할 때 /review <topic_id 또는 주제명>을 "
            "입력하고, 완료 후 /review done <topic_id> 로 기록할 수 있습니다.",
        )


def _handle_review_command(chat_id, command_text):
    from study.learning_runtime import (
        LearningRuntimeError,
        complete_topic_review,
        review_material_for_topic,
        resolve_review_topic,
    )
    from study.training_history import TrainingHistoryStore

    master_directory = BASE_DIR / "master_topic_packs"
    arguments = command_text.split(maxsplit=2)
    if len(arguments) == 1:
        send_message(
            chat_id,
            "복습할 주제를 직접 지정해 주세요.\n"
            "사용법: /review <topic_id 또는 주제명>\n"
            "복습 완료 기록: /review done <topic_id>",
        )
        return

    def resolve_or_explain(query):
        selected, matches = resolve_review_topic(master_directory, query)
        if selected is not None:
            return selected
        if matches:
            choices = "\n".join(
                f"- {item['title_ko']} ({item['topic_id']})"
                for item in matches[:8]
            )
            send_message(chat_id, "주제가 여러 개와 일치합니다. topic_id로 지정해 주세요.\n" + choices)
        else:
            send_message(
                chat_id,
                f"Master Topic에서 '{query}'를 찾지 못했습니다. topic_id 또는 주제명을 확인해 주세요.",
            )
        return None

    if arguments[1].lower() == "done":
        if len(arguments) != 3 or not arguments[2].strip():
            send_message(chat_id, "사용법: /review done <topic_id>")
            return
        master = resolve_or_explain(arguments[2].strip())
        if master is None:
            return
        history_path = Path(
            os.getenv("TRAINING_HISTORY_DB")
            or (DATA_DIR / "training_history.sqlite3")
        )
        if not history_path.is_absolute():
            history_path = BASE_DIR / history_path
        history = TrainingHistoryStore(history_path)
        try:
            complete_topic_review(
                history,
                learner_id=str(chat_id),
                topic_id=master["topic_id"],
            )
        except LearningRuntimeError as exc:
            send_message(chat_id, f"복습 완료를 기록하지 못했습니다: {exc}")
            return
        send_message(
            chat_id,
            f"복습 완료를 기록했습니다: {master['title_ko']}\n"
            "다음 복습도 원하는 때 /review <topic_id 또는 주제명>으로 요청할 수 있습니다.",
        )
        return

    query = command_text.split(maxsplit=1)[1].strip()
    master = resolve_or_explain(query)
    if master is None:
        return

    history_path = Path(
        os.getenv("TRAINING_HISTORY_DB")
        or (DATA_DIR / "training_history.sqlite3")
    )
    if not history_path.is_absolute():
        history_path = BASE_DIR / history_path
    history = TrainingHistoryStore(history_path)
    try:
        topic_id = master["topic_id"]
        title = master["title_ko"]
        material = review_material_for_topic(
            history,
            learner_id=str(chat_id),
            topic_id=topic_id,
            master_directory=master_directory,
            sessions_directory=SESSIONS_DIR,
        )
    except Exception as exc:
        log(f"review material unavailable for {master['topic_id']}: {exc}")
        send_message(chat_id, "선택한 주제의 복습 자료를 불러오지 못했습니다. 잠시 후 다시 시도해 주세요.")
        return

    lines = [f"요청 주제 복습: {title}", f"topic_id: {topic_id}"]

    def display_item(value):
        if isinstance(value, str):
            text = value.strip()
            return text if len(text) <= 180 else text[:177].rstrip() + "..."
        if not isinstance(value, dict):
            return ""
        main = next(
            (
                value.get(key)
                for key in ("section", "statement", "claim", "description", "pattern", "text")
                if isinstance(value.get(key), str) and value.get(key).strip()
            ),
            "",
        )
        intent = value.get("intent")
        text = f"{main} — {intent}" if main and isinstance(intent, str) and intent.strip() else main
        return text if len(text) <= 180 else text[:177].rstrip() + "..."

    training = material["training"]
    examples = training.get("question_examples", [])
    if not isinstance(examples, list) or not examples:
        examples = [
            item.get("pattern") for item in training.get("question_patterns", [])
            if isinstance(item, dict) and isinstance(item.get("pattern"), str)
        ]
    question = next((item.strip() for item in examples if isinstance(item, str) and item.strip()), "")
    if question:
        lines.append("복습 문제: " + question)
    outline = [display_item(value) for value in training.get("recommended_outline", [])]
    outline = [value for value in outline if value][:2]
    if outline:
        lines.append("학습 개요: " + " / ".join(outline))
    facts = [display_item(value) for value in training.get("fact_anchors", [])]
    facts = [value for value in facts if value][:2]
    if facts:
        lines.append("핵심 사실: " + " / ".join(facts))
    high_score = [display_item(value) for value in training.get("high_score_points", [])]
    high_score = [value for value in high_score if value][:2]
    if high_score:
        lines.append("고득점 포인트: " + " / ".join(high_score))

    from study.review_presentation import source_review_lines
    lines.extend(source_review_lines(training))

    feedback = material.get("feedback")
    from study.review_presentation import feedback_lesson_lines
    lines.extend(feedback_lesson_lines(feedback, training))
    if isinstance(feedback, dict) and feedback.get("score_effect") == "none":
        missing = [display_item(value) for value in feedback.get("common_missing_points", [])]
        missing = [value for value in missing if value][:2]
        guidance = feedback.get("diagnostic_guidance", {})
        focus = guidance.get("focus", []) if isinstance(guidance, dict) else []
        focus = [display_item(value) for value in focus]
        focus = [value for value in focus if value][:2]
        advice = missing or focus
        if advice:
            lines.append("이전 채점 시점의 피드백 가이드 (점수 영향 없음): " + " / ".join(advice))

    prior = material.get("prior_diagnosis", {})
    if isinstance(prior, dict):
        weaknesses = [display_item(value) for value in prior.get("weaknesses", [])]
        weaknesses = [value for value in weaknesses if value][:2]
        if weaknesses:
            lines.append("이전 진단 약점: " + " / ".join(weaknesses))
    from study.review_presentation import learning_review_messages, review_model_answer_messages
    learning_messages = learning_review_messages(training)
    if material.get("matched_question") or not material.get("has_attempts"):
        learning_messages.extend(review_model_answer_messages(training, material.get("question_review_attempts")))
    completion = f"복습 후 /review done {topic_id} 로 완료를 기록하세요."
    if not learning_messages:
        lines.append(completion)
    send_message(chat_id, "\n".join(lines))
    for learning_message in learning_messages:
        send_message(chat_id, learning_message)
    if learning_messages:
        send_message(chat_id, completion)


def handle_text(message, chat_id, state):
    text = message.get("text", "")

    if text.startswith("/start") or text.startswith("/help"):
        send_message(chat_id, HELP_TEXT)
        return

    review_match = re.match(r"^/review(?:@[A-Za-z0-9_]+)?(?=\s|$)", text.strip(), re.IGNORECASE)
    if review_match:
        command_text = re.sub(
            r"^/review(?:@[A-Za-z0-9_]+)?",
            "/review",
            text.strip(),
            count=1,
            flags=re.IGNORECASE,
        )
        _handle_review_command(chat_id, command_text)
        return

    if text.startswith("/new"):
        sid = new_session(chat_id, state)
        send_message(chat_id, f"새 채점 세션을 만들었습니다.\n세션: {sid}\n\n사진 3장을 올리고, OCR 텍스트는 /grade 뒤에 붙여 보내고, 여러 메시지로 나눌 때는 마지막 줄에 '끝.'을 보내세요.")
        return

    if text.startswith("/status"):
        sid = get_active_session(chat_id, state)
        meta = load_meta(sid)
        send_message(chat_id, f"현재 세션: {sid}\n상태: {meta.get('status')}\n이미지 수: {len(meta.get('images', []))}")
        return

    if text.startswith("/rubric"):
        rubric = load_rubric()
        send_message(chat_id, json.dumps(rubric, ensure_ascii=False, indent=2)[:3800])
        return


    if text.startswith("/provider"):
        raw = text[len("/provider"):].strip()

        if not raw:
            current = get_chat_provider(chat_id)
            send_message(
                chat_id,
                "현재 채점 LLM Provider: " + provider_label(current) + "\n\n"
                "사용 가능한 명령:\n"
                "/provider auto   - Gemini 우선, 실패 시 Clova fallback\n"
                "/provider gemini - Gemini만 사용\n"
                "/provider clova  - Clova만 사용\n"
                "/provider reset  - 기본값으로 초기화"
            )
            return

        value = raw.split()[0].strip().lower()

        if value in ("reset", "default"):
            current = reset_chat_provider(chat_id)
            send_message(
                chat_id,
                "LLM Provider 설정을 기본값으로 초기화했습니다.\n"
                "현재 Provider: " + provider_label(current)
            )
            return

        try:
            current = set_chat_provider(chat_id, value)
        except Exception:
            send_message(
                chat_id,
                "지원하지 않는 Provider입니다.\n"
                "사용 가능: auto, gemini, clova\n\n"
                "예:\n"
                "/provider auto\n"
                "/provider gemini\n"
                "/provider clova"
            )
            return

        send_message(
            chat_id,
            "LLM Provider를 변경했습니다.\n"
            "현재 Provider: " + provider_label(current)
        )
        return

    if text.strip() in GRADE_CANCEL_MARKERS:
        if _has_pending_grade(chat_id, state):
            _clear_pending_grade(chat_id, state)
            send_message(chat_id, "진행 중인 답안 수집을 취소했습니다.")
        else:
            send_message(chat_id, "현재 수집 중인 답안이 없습니다.")
        return

    if text.startswith("/grade"):
        raw = text[len("/grade"):].strip()

        _start_pending_grade(chat_id, state, raw)

        if not raw:
            send_message(
                chat_id,
                "답안 수신을 시작했습니다.\n"
                "여러 메시지로 이어서 보내고, 마지막 줄에 '끝.'을 보내면 채점합니다.\n"
                "취소하려면 /cancel 을 입력하세요.",
            )
            return

        if _contains_grade_end_marker(raw):
            _finalize_pending_grade(chat_id, state)
            return

        send_message(
            chat_id,
            "답안 앞부분을 수신했습니다.\n"
            "이어서 보내고, 마지막 줄에 '끝.'을 보내면 전체 답안을 채점합니다.\n"
            "취소하려면 /cancel 을 입력하세요.",
        )
        return

    if _has_pending_grade(chat_id, state):
        _append_pending_grade(chat_id, state, text)

        if _contains_grade_end_marker(text):
            _finalize_pending_grade(chat_id, state)
            return

        send_message(
            chat_id,
            "답안 일부를 추가했습니다.\n"
            "마지막 줄에 '끝.'을 보내면 전체 답안을 채점합니다.",
        )
        return

    if text.strip() in GRADE_END_MARKERS:
        send_message(chat_id, "현재 수집 중인 답안이 없습니다. /grade 로 새 채점을 시작하세요.")
        return

    send_message(chat_id, "알 수 없는 명령입니다. /help 를 입력하세요.")


def handle_message(message, state):
    chat = message.get("chat", {})
    chat_id = chat.get("id")
    if chat_id is None:
        return

    if not chat_allowed(chat_id):
        send_message(chat_id, "허용되지 않은 chat_id입니다.")
        return

    if "text" in message:
        handle_text(message, chat_id, state)
        return

    if "photo" in message or "document" in message:
        saved = save_incoming_image(message, chat_id, state)
        if saved:
            sid, dest, count = saved
            send_message(chat_id, f"파일 저장 완료: {dest.name}\n세션: {sid}\n현재 이미지 수: {count}")
        return


def main():
    ensure_dirs()

    if not TELEGRAM_TOKEN:
        raise RuntimeError("TELEGRAM_TOKEN 또는 TELEGRAM_BOT_TOKEN 환경변수가 없습니다.")

    log(f"bot started. ollama={OLLAMA_URL}, model={OLLAMA_MODEL}")

    state = load_state()

    while True:
        try:
            offset = int(state.get("last_update_id", 0)) + 1
            res = get_updates(offset)

            if not res.get("ok"):
                log(f"getUpdates failed: {res}")
                time.sleep(5)
                continue

            for update in res.get("result", []):
                state["last_update_id"] = update["update_id"]
                save_state(state)

                message = update.get("message")
                if message:
                    handle_message(message, state)

            save_state(state)

        except KeyboardInterrupt:
            log("bot stopped")
            break
        except Exception as e:
            log(f"ERROR: {repr(e)}")
            time.sleep(5)


if __name__ == "__main__":
    main()
