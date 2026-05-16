# `shared/contract/` — frozen API contract

This directory holds the **single source of truth** for the backend/frontend
API.

- `openapi.yaml` — frozen OpenAPI 3.1 contract for `/analyze` and `/feedback`
  (T0.3). **Do not edit without halt-and-ask.**
- `generated/` — gitignored. Pydantic models + TS types + zod schemas are
  regenerated from `openapi.yaml` and copied to the consuming packages.

## Regenerate

```bash
make contract
```

(Generates into `backend/app/contract/generated/` and
`frontend/src/contract/generated/`.)
