#!/usr/bin/env bash
# Regenerate language bindings from shared/contract/openapi.yaml.
# Backend: Pydantic models. Frontend: TS types + zod client.
#
# This script is idempotent — re-run any time openapi.yaml changes.
# It MUST NOT modify openapi.yaml itself.

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CONTRACT="${REPO_ROOT}/shared/contract/openapi.yaml"

if [[ ! -f "${CONTRACT}" ]]; then
  echo "[generate-contract] missing ${CONTRACT}" >&2
  exit 1
fi

# --------- backend Pydantic models ----------

BE_OUT="${REPO_ROOT}/backend/app/contract/generated/models.py"
BE_VENV="${REPO_ROOT}/backend/.venv"

if [[ -x "${BE_VENV}/bin/datamodel-codegen" ]]; then
  mkdir -p "$(dirname "${BE_OUT}")"
  "${BE_VENV}/bin/datamodel-codegen" \
    --input "${CONTRACT}" \
    --input-file-type openapi \
    --output "${BE_OUT}" \
    --output-model-type pydantic_v2.BaseModel \
    --use-double-quotes \
    --field-constraints \
    --use-schema-description \
    --target-python-version 3.11 \
    --use-standard-collections \
    --use-union-operator
  echo "[generate-contract] backend models → ${BE_OUT}"
else
  echo "[generate-contract] backend venv missing; run 'cd backend && make install' first." >&2
fi

# --------- frontend TS + zod ----------

FE_DIR="${REPO_ROOT}/frontend"
FE_OUT_TS="${FE_DIR}/src/contract/generated/openapi.d.ts"
FE_OUT_ZOD="${FE_DIR}/src/contract/generated/client.ts"

if [[ -d "${FE_DIR}/node_modules" ]]; then
  mkdir -p "$(dirname "${FE_OUT_TS}")"
  ( cd "${FE_DIR}" && npx --no-install openapi-typescript \
      "../shared/contract/openapi.yaml" -o "${FE_OUT_TS}" )
  ( cd "${FE_DIR}" && npx --no-install openapi-zod-client \
      "../shared/contract/openapi.yaml" -o "${FE_OUT_ZOD}" )
  echo "[generate-contract] frontend types → ${FE_OUT_TS}"
  echo "[generate-contract] frontend zod   → ${FE_OUT_ZOD}"
else
  echo "[generate-contract] frontend node_modules missing; run 'cd frontend && make install' first." >&2
fi
