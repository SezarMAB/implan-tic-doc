#!/usr/bin/env bash
# Stop the local Implantic POC stack started by scripts/up.sh.

set -euo pipefail

say() { printf "\033[1;34m[implantic]\033[0m %s\n" "$*"; }

API_PORT="${IMPLANTIC_API_PORT:-8092}"
WEB_PORT="${IMPLANTIC_WEB_PORT:-8093}"

stop_pid() {
  local pid_file="$1"
  if [[ -f "${pid_file}" ]]; then
    local pid
    pid="$(cat "${pid_file}")"
    if kill -0 "${pid}" 2>/dev/null; then
      kill "${pid}" 2>/dev/null || true
      say "stopped pid ${pid} (${pid_file})"
    fi
    rm -f "${pid_file}"
  fi
}

stop_pid /tmp/poc-backend.pid
stop_pid /tmp/poc-frontend.pid

# Belt-and-braces: anything still bound to our ports.
fuser -k "${API_PORT}/tcp" "${WEB_PORT}/tcp" 2>/dev/null || true

say "done"
