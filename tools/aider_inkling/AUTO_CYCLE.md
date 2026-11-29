# V6 deterministic publication driver

The installed runtime remains outside the isolated `repo` checkout. `auto_cycle.py` uses the read-only Copilot CLI profile to create a bounded JSON repair plan and independently review the staged diff. No AI tool executes Git commands. `run-v6.sh` executes the plan, Aider + Inkling edits, and the existing validator records evidence. The existing publisher stages, validates and pushes one reviewed task. The driver verifies the actual remote SHA and writes a local result. HOLD or a failed subprocess exits nonzero; the next task does not start. No force, main commit, merge or deployment. The code assumes an owner-authorized development branch and configured Git authentication. CLI restrictions are not a security sandbox. No new paid grading API calls are intended. Copilot subscription usage still applies.

`./start-auto-cycle.sh both` is the authorized F03 recovery and tool publication sequence. `f03` and `tool` are separate phases. F03 uses the original preserved patch and synthetic ceiling input; it rejects a changed baseline rather than replaying blindly. Tool publication requires a clean checkout and uses only named portable files. A failed stage/publish retains the index or local commit for inspection. Future tasks should supply their own reviewed plan/context and score acceptance contract; this F03 recovery is intentionally task-specific.

GitHub source files under `tools/aider_inkling/` are portable. The driver itself does not update the server runtime after publication. After an approved merge, start a fresh development branch from current main; do not automatically merge or delete branches. The full release/contract/private-path checks remain in `publish_task.py`.

For an F03 preflight HOLD, restart with `./start-auto-cycle.sh both --reuse-plan runs/<previous>/F03/plan.normalized.json` only when the saved baseline patch is identical. The driver preserves the plan and normalizes only provably equivalent trailing newlines before the unchanged compiler gate.

## Bounded recovery

The driver regenerates an exact F03 plan against the current source after a failed V6 subprocess, at most three attempts. Each attempt has its own directory and logs; it never reapplies the old plan blindly or discards edits. The original synthetic-input restore, exact file scope, unchanged HEAD, offline regression and independent review gates still apply. Read-only model invocation/JSON failures are retried at most three times. A review HOLD, changed scope/HEAD, or exhausted retries remains HOLD.

Git remote lookup, fetch and push retry recognized transport failures at most three times with 2/4 second backoff. Authentication errors, rejected pushes and divergent history stop. A commit is created once after validation; commit failures stop rather than risk duplicate commits. Before push, a pending-push checkpoint records the exact commit, parent, tree, branch and validation base. A resumed push requires a clean identical checkout, an allowlisted origin, unchanged remote parent (or the already-published SHA), and passing existing contract/private-tree checks. No force push is used.

Resume the already validated F03 patch with:

```sh
./start-auto-cycle.sh both --resume-run runs/20261129_131944_690985
```

The receipt, HEAD, full patch hash, score equality, staged patch, offline regrade logs and independent review must match before publication. This mode also accepts an unchanged staged patch left by an interrupted review. It does not rerun edits.

If a post-commit guard or push fails after retries, resume only that publication using its printed `runs/publish_*` directory:

```sh
./start-auto-cycle.sh f03 --resume-publication runs/publish_TIMESTAMP
```

This completes only the pending publication; it never creates another commit. If tool publication remains, run the `tool` phase separately. Main merge, production deployment and service restart remain outside this driver.
