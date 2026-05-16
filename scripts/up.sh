#!/usr/bin/env bash
# Boot the local Implantic POC stack (backend + frontend) in the
# background. Idempotent: re-running kills the previous instance first.
#
# Ports (override via env):
#   IMPLANTIC_API_PORT  default 8092
#   IMPLANTIC_WEB_PORT  default 8093
#
# Artifacts:
#   /tmp/poc-backend.log
#   /tmp/poc-frontend.log
#   /tmp/poc-backend.pid
#   /tmp/poc-frontend.pid

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
API_PORT="${IMPLANTIC_API_PORT:-8092}"
WEB_PORT="${IMPLANTIC_WEB_PORT:-8093}"
DB_PATH="${ROOT}/backend/poc.db"
FIXTURES_DIR="${IMPLANTIC_FIXTURES_DIR:-${ROOT}/ml/fixtures/out}"
FIXTURES_MANIFEST="${IMPLANTIC_FIXTURES_MANIFEST_PATH:-${FIXTURES_DIR}/labels.json}"

say()  { printf "\033[1;34m[implantic]\033[0m %s\n" "$*"; }
warn() { printf "\033[1;33m[implantic]\033[0m %s\n" "$*" >&2; }
die()  { printf "\033[1;31m[implantic]\033[0m %s\n" "$*" >&2; exit 1; }

# --- preconditions ---

[[ -x "${ROOT}/backend/.venv/bin/uvicorn" ]] || die "backend venv missing: run 'cd backend && make install'"
[[ -d "${ROOT}/frontend/node_modules" ]] || die "frontend deps missing: run 'cd frontend && make install'"

if [[ ! -f "${FIXTURES_MANIFEST}" ]]; then
  say "fixtures missing, generating one set..."
  ( cd "${ROOT}/ml" && [[ -x .venv/bin/python ]] || python3 -m venv .venv && \
    .venv/bin/pip install -q -e ".[dev]" >/dev/null && \
    .venv/bin/python -m fixtures.generate >/dev/null )
fi

# --- kill prior instances if any ---

bash "${ROOT}/scripts/down.sh" >/dev/null 2>&1 || true

# --- backend ---

say "starting backend on http://127.0.0.1:${API_PORT}"
(
  cd "${ROOT}/backend"
  IMPLANTIC_DATABASE_URL="sqlite:///${DB_PATH}" \
  IMPLANTIC_FIXTURES_DIR="${FIXTURES_DIR}" \
  IMPLANTIC_FIXTURES_MANIFEST_PATH="${FIXTURES_MANIFEST}" \
  PYTHONPATH="${ROOT}/ml" \
  nohup .venv/bin/uvicorn app.main:app --host 127.0.0.1 --port "${API_PORT}" \
    >/tmp/poc-backend.log 2>&1 &
  echo $! >/tmp/poc-backend.pid
)

# --- frontend ---

say "starting frontend on http://127.0.0.1:${WEB_PORT}"
(
  cd "${ROOT}/frontend"
  IMPLANTIC_API_TARGET="http://127.0.0.1:${API_PORT}" \
  IMPLANTIC_DEV_PORT="${WEB_PORT}" \
  nohup npm run dev -- --strictPort --host 127.0.0.1 \
    >/tmp/poc-frontend.log 2>&1 &
  echo $! >/tmp/poc-frontend.pid
)

# --- wait for readiness ---

say "waiting for backend health..."
for _ in $(seq 1 30); do
  if curl -s "http://127.0.0.1:${API_PORT}/api/health" >/dev/null 2>&1; then
    say "backend ready"
    break
  fi
  sleep 1
done

say "waiting for frontend dev server..."
for _ in $(seq 1 30); do
  if curl -s "http://127.0.0.1:${WEB_PORT}/" >/dev/null 2>&1; then
    say "frontend ready"
    break
  fi
  sleep 1
done

# --- summary ---

cat <<EOF

  Implantic POC is up:

    backend   http://127.0.0.1:${API_PORT}/api/health
    frontend  http://127.0.0.1:${WEB_PORT}/

    logs      tail -f /tmp/poc-backend.log /tmp/poc-frontend.log
    stop      make down

EOF
