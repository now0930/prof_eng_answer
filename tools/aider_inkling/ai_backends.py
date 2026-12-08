"""Provider adapters for the V6 planner and editor contracts."""

import json
import os
import shutil
import socket
import subprocess
import sys
from pathlib import Path
from dataclasses import dataclass
from urllib.parse import urlparse


DEFAULT_LOCAL_MODEL = "openai/qwen4-35b-a3b-compact"
DEFAULT_LOCAL_API_BASE = "http://127.0.0.1:8081/v1"
DEFAULT_LOCAL_API_KEY = "sk-no-key"


def configured_command(env, name):
    if name not in env:
        return None
    try:
        argv = json.loads(env[name])
    except json.JSONDecodeError as exc:
        raise ValueError(f"{name} must be a JSON argument array") from exc
    if (
        not isinstance(argv, list)
        or not argv
        or any(not isinstance(arg, str) or not arg or "\0" in arg for arg in argv)
    ):
        raise ValueError(f"{name} must be a nonempty JSON array of strings")
    executable = shutil.which(argv[0], path=env.get("PATH"))
    if executable is None:
        raise ValueError(f"Executable for {name} is unavailable")
    return [os.path.abspath(executable), *argv[1:]]


def ollama_command(env, role, argv):
    prefix = f"V6_OLLAMA_{role.upper()}"
    model = env.get(f"{prefix}_MODEL")
    if model is None:
        return argv
    if argv is not None or not model.strip():
        raise ValueError(f"Select one nonempty {role} backend")
    adapter = Path(__file__).with_name("ollama_backend.py").resolve()
    command = [sys.executable, str(adapter), role, "--model", model]
    if role == "plan":
        try:
            paths = json.loads(env.get("V6_OLLAMA_PLAN_CONTEXT", "[]"))
        except json.JSONDecodeError as exc:
            raise ValueError("V6_OLLAMA_PLAN_CONTEXT must be a JSON path array") from exc
        if (
            not isinstance(paths, list)
            or not paths
            or any(not isinstance(path, str) or not path for path in paths)
        ):
            raise ValueError("V6_OLLAMA_PLAN_CONTEXT must be a nonempty JSON path array")
        for path in paths:
            command.extend(["--context", path])
    return command


@dataclass
class PlanBackend:
    argv: list[str] | None

    @classmethod
    def from_env(cls, env):
        argv = ollama_command(env, "plan", configured_command(env, "V6_PLANNER_COMMAND"))
        if argv is None:
            if env.get("COPILOT_FREE_CONFIRMED") != "1":
                raise ValueError("Copilot 추가 과금 차단 확인 필요")
            if not shutil.which("copilot", path=env.get("PATH")):
                raise ValueError("Copilot CLI 없음")
        return cls(argv)

    @property
    def stdout_name(self):
        return "planner_raw.txt" if self.argv else "copilot_raw.txt"

    @property
    def stderr_name(self):
        return "planner_stderr.log" if self.argv else "copilot_stderr.log"

    def run(self, prompt, workspace, run_dir, env):
        cmd = self.argv or [
            "copilot",
            "--available-tools=view,grep,glob",
            "--allow-tool=read",
            "--deny-tool=write,shell",
            "--no-ask-user",
            "--silent",
            "-p", prompt,
        ]
        with (run_dir / self.stdout_name).open("wb") as out:
            with (run_dir / self.stderr_name).open("wb") as err:
                return subprocess.run(
                    cmd,
                    input=prompt.encode("utf-8") if self.argv else None,
                    cwd=workspace,
                    stdout=out,
                    stderr=err,
                    env=env,
                    timeout=900,
                )


@dataclass
class EditBackend:
    argv: list[str] | None
    model: str = DEFAULT_LOCAL_MODEL
    api_base: str = DEFAULT_LOCAL_API_BASE
    api_key: str = DEFAULT_LOCAL_API_KEY

    @classmethod
    def from_env(cls, env):
        return cls(ollama_command(env, "edit", configured_command(env, "V6_EDITOR_COMMAND")))

    def preflight(self):
        if self.argv is None:
            parsed = urlparse(self.api_base)
            host = parsed.hostname or "127.0.0.1"
            port = parsed.port or (443 if parsed.scheme == "https" else 80)
            try:
                with socket.create_connection((host, port), timeout=3):
                    pass
            except OSError as exc:
                raise ValueError(
                    f"로컬 Qwen4 서버({host}:{port})가 실행 중이 아닙니다."
                ) from exc

    def command(self, task_file, files, root, repo):
        if self.argv is not None:
            return [*self.argv, str(task_file), *files], repo

        existing = subprocess.check_output([
            "docker", "ps", "-a", "-q",
            "--filter", "name=^/aider_batch$"
        ]).strip()

        if existing:
            raise ValueError("기존 aider_batch 컨테이너가 존재합니다.")

        (root / "aider_home").mkdir(mode=0o700, exist_ok=True)
        cmd = [
            "docker", "compose", "run", "--rm", "-T",
            "--name", "aider_batch",
            "-v", f"{task_file}:/app/task.md:ro",
            "-e", f"OPENAI_API_BASE={self.api_base}",
            "-e", f"OPENAI_API_KEY={self.api_key}",
            "-e", "PYTHONUNBUFFERED=1",
            "--entrypoint", "/bin/sh",
            "aider_inkling",
            "-c", 'exec timeout 3600 aider "$@"',
            "sh",
            "--model", self.model,
            "--weak-model", self.model,
            "--model-settings-file", "/app/.aider.model.settings.yml",
            "--map-tokens", "0",
            "--max-chat-history-tokens", "8192",
            "--no-show-model-warnings",
            "--no-auto-commits",
            "--no-dirty-commits",
            "--no-gitignore",
            "--chat-history-file", "/app/aider_home/.aider.chat.history.md",
            "--input-history-file", "/app/aider_home/.aider.input.history",
            "--no-auto-lint",
            "--no-auto-test",
            "--no-suggest-shell-commands",
            "--no-pretty",
            "--no-stream",
            "--yes-always",
            "--message-file", "/app/task.md",
        ]

        for name in files:
            cmd.extend(["--file", name])

        return cmd, root
