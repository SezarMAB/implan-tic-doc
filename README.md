# Implantic — Local POC (dental implant recognition, synthetic data only)

> **⚠ POC — not for clinical use, synthetic data only.**
> Runs entirely on `localhost`. No cloud, no auth, no real patient data.
> Active spec: [`Implant-ID-Local-POC.md`](Implant-ID-Local-POC.md).
> Decisions log: [`DECISIONS.md`](DECISIONS.md) (see D0.1 for the pivot).

---

## How to run it locally

Prerequisites: Python 3.11+, Node 20+. No accounts, no cloud, no API keys.

### One-shot

```bash
# first time only
( cd backend  && python -m venv .venv && source .venv/bin/activate && pip install -e ".[dev]" )
( cd ml       && python -m venv .venv && source .venv/bin/activate && pip install -e ".[dev]" )
( cd frontend && npm install )

# then any time
make up        # backend :8092, frontend :8093, fixtures auto-generated
make logs      # tail backend + frontend logs
make down      # stop both
```

Open <http://127.0.0.1:8093>, click **New analysis**, drag in any image from
`ml/fixtures/out/`, watch the in-browser quality gate run, click **Analyze**,
see top-3 + decision + deterministic explanation, submit feedback.

Ports are overridable: `IMPLANTIC_API_PORT=8094 IMPLANTIC_WEB_PORT=8095 make up`.

### Step-by-step (without the helper)

```bash
cd backend  && source .venv/bin/activate && make seed && make dev     # :8000 default
cd ml       && source .venv/bin/activate && make fixtures
cd frontend && npm run dev                                            # :5173 default
```

### Docker Compose

```bash
docker compose -f infra/docker-compose.yaml up        # api :8092 + web :8093
```

### End-to-end smoke (Playwright)

```bash
cd frontend
npx playwright install chromium     # one-time
npm run e2e                          # boots both servers, runs 3 specs
```

---

## Layout

```
implantic/
├── frontend/                React + TS + Vite + Tailwind + TanStack Query + zod
│   ├── src/                 (app, components, pages, lib, workers, contract schemas)
│   ├── tests/               vitest + Testing Library
│   └── e2e/                 Playwright (poc-happy-path.spec.ts)
├── backend/                 FastAPI + SQLAlchemy + Alembic (SQLite for POC)
│   ├── app/                 api / db / inference / catalog / pipeline / ingest / explanation / gating
│   ├── alembic/             single 0001_initial migration
│   └── tests/               pytest (contract / db / inference / pipeline / ingest / explanation / gating)
├── ml/                      synthetic fixture generator + Phase-3 training stubs (deferred)
├── shared/contract/         openapi.yaml — frozen API contract (v0.2.0)
├── DECISIONS.md             append-only locked decisions
├── Implant-ID-Local-POC.md  active spec (POC)
├── Implant-ID-Manual-Tasks.md   off-ramp for human-only / regulatory work
└── Implant-ID-*.md          original MVP design docs (superseded by D0.1)
```

## POC safety invariants (encoded in code, not just docs)

1. **Deterministic explanation templates.** `backend/app/explanation/` —
   no LLM, no free-text path; slot values are whitelisted.
2. **POC banner on every screen.** Const in the contract
   (`warning_banner`, per-implant `warning`); rendered by `PocBanner`
   on every route.
3. **Top-3 + calibrated confidence + explicit `unknown`.**
   `backend/app/gating/` produces the decision; the UI never surfaces
   prediction names on the `unknown` path (`UnknownState` component).
4. **Anonymise at ingest.** `backend/app/ingest/anonymise.py` strips
   EXIF / IPTC / XMP / ICC / PNG-text chunks before any other code
   touches the image; only the content hash of the cleaned bytes is
   persisted; no image bytes ever land in logs.
5. **No data leaves localhost.** No cloud, no third-party inference,
   no auth, no network egress.

## Out of scope (deliberate deferrals)

See `Implant-ID-Local-POC.md` for the full deferred list:
real datasets, real GPU training, clinical/SME evaluation, cloud
deployment, regulatory compliance.

For the concrete how-to on the manual tasks (with vendor links, NHS
HRA references, MHRA software-as-medical-device guidance, public
dataset URLs, and DPIA templates), see **[NEXT_STEPS.md](NEXT_STEPS.md)**.
The high-level off-ramp is `Implant-ID-Manual-Tasks.md`.

## Glossary of task tags

| Tag      | Meaning                                                         |
|----------|-----------------------------------------------------------------|
| `[A]`    | Agent owns end-to-end; human reviews the diff/PR.               |
| `[A+R]`  | Agent does it, then explicit human review-gate.                 |
| `[H]`    | Human only — data, compute, accounts, clinical/regulatory.     |

## Test inventory at FIRST POC VIEW

- Backend: **100 pytest** (contract / db / inference / pipeline / ingest / explanation / gating).
- Frontend: **42 vitest + Testing Library** (schemas, home, upload, quality, result, feedback, history).
- Frontend e2e: **3 Playwright** (home health, upload → result → feedback, history).
