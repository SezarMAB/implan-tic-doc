# `infra/` — local dev stack

`docker-compose.yaml` brings up Postgres + the backend + the frontend dev
server. Self-hosted only — no third-party cloud vision/inference API.

## Quickstart

```bash
make dev       # docker compose up --build
make down      # docker compose down -v
```

Files added in later tasks:
- `docker-compose.yaml` (T1.4 / T1.7)
- `postgres/init/` (T1.4 seed catalog)
- `.env.example`
