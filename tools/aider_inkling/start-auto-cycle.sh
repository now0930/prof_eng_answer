#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$(realpath "$0")")"
phase=${1:-both}
if (($#)); then shift; fi
case "$phase" in f03|tool|both) ;; *) exit 2;; esac
export XDG_RUNTIME_DIR=/run/user/$(id -u)
export DBUS_SESSION_BUS_ADDRESS="unix:path=$XDG_RUNTIME_DIR/bus"
export DOCKER_HOST=unix://$XDG_RUNTIME_DIR/docker.sock
job="v6-auto-$(date +%Y%m%d-%H%M%S)"
log="$PWD/runs/$job.log"
echo "JOB: $job"
echo "LOG: $log"
systemd-run --user --wait --unit="$job" --working-directory="$PWD" \
  --property=RuntimeMaxSec=2h --property=TimeoutStopSec=30s \
  --property=KillMode=control-group --property="StandardOutput=append:$log" \
  --property="StandardError=append:$log" \
  --setenv="PATH=$HOME/hermes/validation/.venv-xdist/bin:$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin" \
  --setenv="DOCKER_HOST=$DOCKER_HOST" /usr/bin/flock -n "$PWD/.agent-job.lock" \
  /usr/bin/python3 "$PWD/auto_cycle.py" "$phase" "$@"
