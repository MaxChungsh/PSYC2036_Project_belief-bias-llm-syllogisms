#!/bin/zsh
# Start the local server, run the given command, then stop the server.
# Usage: scripts/with_model.sh python3 scripts/smoke_test.py
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
if [[ $# -lt 1 ]]; then
  echo "usage: scripts/with_model.sh <command> [args...]" >&2
  exit 2
fi
"$ROOT/scripts/stop_model.sh" >/dev/null || true
SERVE_SCRIPT="${SERVE_SCRIPT:-$ROOT/scripts/serve_model.sh}"
"$SERVE_SCRIPT" &
SERVER_PID=$!
cleanup() {
  kill "$SERVER_PID" 2>/dev/null || true
  wait "$SERVER_PID" 2>/dev/null || true
  "$ROOT/scripts/stop_model.sh" >/dev/null || true
}
trap cleanup EXIT INT TERM
# First HF pull of a large GGUF can take many minutes; override with READY_WAIT_SECS.
READY_WAIT_SECS="${READY_WAIT_SECS:-600}"
ready=0
for _ in $(seq 1 "$READY_WAIT_SECS"); do
  if curl -sf "http://127.0.0.1:8088/health" >/dev/null; then
    ready=1
    break
  fi
  if ! kill -0 "$SERVER_PID" 2>/dev/null; then
    echo "server exited before it was ready" >&2
    exit 1
  fi
  sleep 1
done
if [[ "$ready" -ne 1 ]]; then
  echo "server did not become ready after ${READY_WAIT_SECS}s" >&2
  exit 1
fi
"$@"
