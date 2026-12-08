#!/usr/bin/env bash
set -euo pipefail

export PYTHONDONTWRITEBYTECODE=1

PLATFORM_DIR="$(cd "$(dirname "$(realpath "$0")")" && pwd)"
PYTEST_PYTHON="${HOME}/hermes/validation/.venv-xdist/bin/python"
TIMESTAMP="$(date +%Y%m%d_%H%M%S)"
EVIDENCE_DIR="${PLATFORM_DIR}/runs/qwen4_live_test_${TIMESTAMP}"

if [[ ! -x "${PYTEST_PYTHON}" ]]; then
  echo "오류: pytest 가상환경을 찾을 수 없습니다: ${PYTEST_PYTHON}" >&2
  exit 1
fi

TMP_BASE="$(mktemp -d /tmp/qwen4_live_test.XXXXXX)"
APP_DIR="${TMP_BASE}/aider_inkling"
trap 'rm -rf -- "${TMP_BASE}"' EXIT

mkdir -p "${APP_DIR}/repo/grading" "${APP_DIR}/repo/tests" "${APP_DIR}/test_answers" "${APP_DIR}/aider_home" "${EVIDENCE_DIR}"
cp "${PLATFORM_DIR}/"{develop.py,develop.sh,planner.py,compiler.py,executor.py,validator.py,run_context.py,ai_backends.py,edit_contract.py,gemini_backend.py,plan_schema.py,docker-compose.yml,.aider.model.settings.yml} "${APP_DIR}/"

cd "${APP_DIR}"

cat > repo/grading/sample.py <<'PY'
"""Sample grading helper for live Qwen4 edit verification."""


def clamp_score(value, maximum=25.0):
    if value < 0:
        return 0.0
    return float(value)
PY

cat > repo/tests/test_sample.py <<'PY'
from grading.sample import clamp_score


def test_clamp_score_caps_upper_bound():
    assert clamp_score(30.0, 25.0) == 25.0
    assert clamp_score(-3.0, 25.0) == 0.0
    assert clamp_score(12.5, 25.0) == 12.5
PY

git -C repo init -q
git -C repo add grading tests
git -C repo -c user.name=Test -c user.email=test@example.invalid commit -qm baseline

printf 'fixture answer for live Qwen4 smoke test\n' > test_answers/feedback_control.txt
cat > validate_answer.sh <<'SH'
#!/usr/bin/env bash
echo "채점 완료: 12.5 / 25"
SH
chmod +x validate_answer.sh

cat > plan.json <<'JSON'
{
  "schema_version": "inkling_plan_v6",
  "objective": "Clamp score to upper maximum bound in clamp_score",
  "analysis": {
    "root_cause": "clamp_score returns float(value) without enforcing maximum",
    "inspected_files": ["grading/sample.py"]
  },
  "tasks": [
    {
      "id": 1,
      "files": ["grading/sample.py"],
      "target_symbols": ["clamp_score"],
      "instruction": "Cap returned value at maximum in clamp_score",
      "edits": [
        {
          "search": "    if value < 0:\n        return 0.0\n    return float(value)\n",
          "replace": "    if value < 0:\n        return 0.0\n    if value > maximum:\n        return float(maximum)\n    return float(value)\n"
        }
      ],
      "acceptance": ["clamp_score caps values above maximum"],
      "test_files": ["tests/test_sample.py"]
    }
  ]
}
JSON

echo "=== [1/3] 수정 전 pytest 확인 (실패해야 정상) ==="
if (cd repo && "${PYTEST_PYTHON}" -m pytest -q) > "${EVIDENCE_DIR}/before_pytest.log" 2>&1; then
  echo "오류: 수정 전 테스트가 실패하지 않았습니다." >&2
  exit 1
fi
cat "${EVIDENCE_DIR}/before_pytest.log"

echo ""
echo "=== [2/3] 실제 develop.py + Docker Aider + 로컬 Qwen4 실행 ==="
printf 'y\n' | python3 develop.py --plan plan.json | tee "${EVIDENCE_DIR}/develop_stdout.log"

RUN_DIR="$(find "${APP_DIR}/runs" -mindepth 1 -maxdepth 1 -type d | head -n 1)"
cp -r "${RUN_DIR}/." "${EVIDENCE_DIR}/"
git -C repo diff > "${EVIDENCE_DIR}/after_git_diff.patch"
cp repo/grading/sample.py "${EVIDENCE_DIR}/after_sample.py"

echo ""
echo "=== [3/3] 수정 후 git diff ==="
cat "${EVIDENCE_DIR}/after_git_diff.patch"

echo ""
echo "========================================"
echo "라이브 Qwen4 테스트 통과!"
echo "확인용 결과물 저장 위치: ${EVIDENCE_DIR}"
echo "  - Aider + Qwen4 로그: ${EVIDENCE_DIR}/aider_1.log"
echo "  - 수정 전 pytest:     ${EVIDENCE_DIR}/before_pytest.log"
echo "  - 수정 후 pytest:     ${EVIDENCE_DIR}/pytest_full.log"
echo "  - 최종 diff:          ${EVIDENCE_DIR}/after_git_diff.patch"
echo "  - 실행 계획:          ${EVIDENCE_DIR}/plan.json"
echo "========================================"
