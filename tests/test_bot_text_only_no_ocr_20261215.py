from __future__ import annotations

import json
import sys
from pathlib import Path
from unittest.mock import patch

WT = Path(__file__).resolve().parents[1]
if str(WT) not in sys.path:
    sys.path.insert(0, str(WT))

import bot
from grading.scoring.grade_submission_normalizer import normalize_grade_submission


def test_bot_help_and_commands_omit_ocr_and_photo_upload(tmp_path: Path) -> None:
    assert "OCR" not in bot.HELP_TEXT
    assert "사진 3장" not in bot.HELP_TEXT
    assert "/grade" in bot.HELP_TEXT

    sessions_dir = tmp_path / "sessions"
    state = {"chats": {}}
    sent: list[tuple[int, str]] = []

    with (
        patch.object(bot, "SESSIONS_DIR", sessions_dir),
        patch.object(bot, "save_state", lambda _s: None),
        patch.object(bot, "send_message", lambda cid, msg: sent.append((cid, msg))),
    ):
        bot.handle_text({"text": "/new"}, 12345, state)
        sid = state["chats"]["12345"]["active_session"]
        session_dir = sessions_dir / sid
        assert session_dir.is_dir()
        assert not (session_dir / "images").exists()
        meta = json.loads((session_dir / "meta.json").read_text(encoding="utf-8"))
        assert "images" not in meta

        bot.handle_text({"text": "/status"}, 12345, state)
        bot.handle_message({"chat": {"id": 12345}, "photo": [{"file_id": "f1"}]}, state)
        bot.handle_message(
            {"chat": {"id": 12345}, "document": {"file_id": "f2", "file_name": "a.jpg"}},
            state,
        )
        assert not (session_dir / "images").exists()

    assert len(sent) == 4
    new_reply, status_reply, photo_reply, doc_reply = [m for _, m in sent]
    assert "OCR" not in new_reply and "사진 3장" not in new_reply and "/grade" in new_reply
    assert "OCR" not in status_reply and "이미지 수" not in status_reply
    assert "지원하지 않습니다" in photo_reply
    assert "지원하지 않습니다" in doc_reply


def test_bot_build_prompt_normalizer_gemini_and_scoring_model_omit_ocr() -> None:
    prompt_3 = bot.build_prompt("답안", {"max_score": 25}, "sid_1")
    prompt_4 = bot.build_prompt("답안", {"max_score": 25}, "sid_1", 0)
    assert prompt_3 == prompt_4
    assert "OCR" not in prompt_3
    assert "첨부 이미지 수" not in prompt_3

    norm = normalize_grade_submission(
        "업로드하신 스캔 문서의 손글씨 내용을 순서와 문맥에 맞춰 정리한 텍스트입니다.\n\n"
        "문제: 캐비테이션을 설명하시오.\n1. 서론\n압력 강하 설명"
    )
    assert "ocr_preamble_removed" not in norm["events"]

    gemini_src = (WT / "grading" / "providers" / "gemini.py").read_text(encoding="utf-8")
    assert "OCR" not in gemini_src

    scoring_model = json.loads(
        (WT / "rubrics" / "scoring_model" / "default.json").read_text(encoding="utf-8")
    )
    notes = scoring_model["answer_sheet_volume_policy"]["important_notes"]
    assert all("OCR" not in note and "사진" not in note for note in notes)
