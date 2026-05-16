# `backend/` — FastAPI + PostgreSQL

Self-hosted FastAPI service exposing the frozen contract from
`shared/contract/openapi.yaml`. Stub-first: inference goes through an
`InferenceSource` interface (T1.3) backed by a deterministic stub until the
real model (T3.6) is ready.

## Quickstart (local)

```bash
make install          # uv/pip install
make lint             # ruff
make typecheck        # mypy
make test             # pytest
make dev              # uvicorn against local Postgres (see infra/)
```

## Layout

```
backend/
├── app/
│   ├── main.py                # FastAPI app factory
│   ├── api/                   # routers: analyze, feedback, health, auth
│   ├── auth/                  # access-list + short-lived token middleware
│   ├── contract/generated/    # pydantic models from openapi.yaml (gitignored)
│   ├── db/                    # SQLAlchemy models, migrations (Alembic)
│   ├── inference/             # InferenceSource interface + stub + real
│   ├── explanation/           # T1.5 template engine (pure functions)
│   ├── gating/                # T1.6 confidence + unknown gate (pure functions)
│   └── ingest/                # T1.8 anonymisation + content hash
└── tests/                     # pytest
```
