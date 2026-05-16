# Implantic — Dental Implant Recognition (research-only MVP)

> **Research use only — not for clinical decisions.**
> This repository ships a **stub-first** MVP: end-to-end web app on a stub
> inference model and self-generated synthetic fixture images. No real patient
> data, no real model, no cloud vision/inference API.

---

## Layout

```
implantic/
├── frontend/                      # React + TS + Vite + Tailwind + TanStack Query + zod
├── backend/                       # FastAPI + PostgreSQL
├── ml/                            # YOLO11 + timm + MONAI + MLflow + fixtures/
│   └── fixtures/                  # Synthetic radiograph-like images + labels.json
├── infra/                         # docker-compose, Postgres init, env templates
├── shared/                        # Frozen API contract (single source of truth)
│   └── contract/openapi.yaml      # T0.3 frozen contract — DO NOT EDIT without halt-and-ask
├── DECISIONS.md                   # Append-only product / architecture decisions
└── Implant-ID-*.md                # Source design docs
```

## Operating rules (locked)

1. **Contract-first.** `shared/contract/openapi.yaml` is the single source of
   truth. Pydantic models (backend) and TS types + zod schemas (frontend) are
   *generated* from it. If a task seems to need a contract change, **halt and
   ask** — do not modify the contract.
2. **Stub-first.** The full pipeline is proved against the stub
   (`backend/.../inference/stub.py`) and synthetic fixtures
   (`ml/fixtures/`). No real data, ever, in this engagement.
3. **One task = one focused commit**, titled with the task ID
   (e.g. `T1.5: deterministic explanation template engine`).
4. **Safety invariants** (see `DECISIONS.md` D2):
   - Deterministic explanation template engine. No LLM. No generative text.
   - Every user-facing screen carries the research-only banner.
   - Always top-3 + calibrated confidence with explicit `unknown` path.
   - Anonymise at ingest: strip metadata, content-hash only, no PII.
   - No patient/research data leaves the app's own backend.

## How to run (after Phase 1+2 land)

> Filled in at T2.7. Until then this section is a TODO.

```bash
# Phase 0 sanity check
make lint
make typecheck
make test
```

## Glossary of task tags

| Tag      | Meaning                                                 |
|----------|---------------------------------------------------------|
| `[A]`    | Agent owns end-to-end; human reviews PR.                |
| `[A+R]`  | Agent does it, then explicit human review-gate.         |
| `[H]`    | Human only — data, compute, accounts, clinical/regulatory judgement. |

See `Implant-ID-MVP-Task-Plan-AgentReady.md` for the full backlog.
