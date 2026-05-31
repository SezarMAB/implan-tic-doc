# Implant Recognition — Local POC (No Deployment, Runs on Your Machine)

*A local-only Proof-of-Concept variant of the MVP. Same vision pipeline and
same safety behaviour, but nothing leaves your laptop: no cloud, no deployment,
no UK/EU infra, no compliance machinery. Companion to the Architecture, MVP
Plan, Task Plan, and Manual-Tasks docs.*

---

## ⚠️ POC boundary — read first

This POC exists to **prove the pipeline works end-to-end on your machine**. To
stay a POC and stay out of regulatory scope, it must obey three hard limits:

1. **Synthetic or public data only.** No real patient radiographs. No PHI ever
   touches this build.
2. **Local only.** Runs on `localhost`. Not exposed to the internet, not shown
   to patients or clinicians as a usable tool, not deployed anywhere.
3. **Not a medical device (at this stage).** Every screen still carries a
   **"POC — not for clinical use, synthetic data only"** banner.

**The moment any of these breaks** — real patient images, a clinician using it
for a decision, any network deployment — the POC is over and you must pick up
the full MVP Plan + Manual-Tasks compliance track (UK MDR/MHRA, UK GDPR, etc.).
This file deliberately defers that work; it does not delete it.

---

## What the POC proves (and what it does not)

**Proves:** the full vision pipeline runs and is correct — detect → crop →
classify → calibrate → unknown gate → catalog lookup → deterministic
explanation → web UI; the safety behaviours work (top-3, calibrated
confidence, honest "unknown", research/POC banner, no generative text); the
architecture and the frozen API contract hold together.

**Does not prove:** clinical accuracy, real-world performance, regulatory
readiness, or anything about real radiographs. Those need the Manual-Tasks
track and are explicitly out of scope here.

---

## What changes vs the MVP Plan (local-only deltas)

| MVP Plan | Local POC |
|---|---|
| Self-hosted UK/EU cloud | `localhost` on your machine |
| Managed PostgreSQL + pgvector | **SQLite** file (identical schema; no pgvector — a 5-row catalog is a plain join) |
| Secrets manager, access list, auth | None — local, single user, not exposed |
| Cloud GPU training | **CPU on your machine** (stub model + tiny synthetic set; a real GPU only if you later try a small real dataset) |
| Deployment manifests, data residency, DPA | Deferred — not applicable to a local POC |
| Research-participant access | Just you |
| "Research use only" posture | "POC — synthetic data only" posture |

Everything else — the architecture, the API contract, the safety invariants,
the deterministic template engine — is **unchanged**. That is the point: the
POC is the same system with the cloud and compliance scaffolding switched off,
not a different system.

---

## Local architecture

```mermaid
flowchart LR
    subgraph Laptop["Your machine (localhost)"]
        subgraph Web["Web app :5173 (Vite dev)"]
            UP["Upload synthetic fixture"] --> QG["In-browser quality gate"]
            QG --> RS["Result + POC banner"]
        end
        Web -->|"http://localhost:8000"| API["FastAPI :8000 (uvicorn)"]
        API --> STUB["Stub model (or fixture-trained model)"]
        STUB --> GATE["Calibration + unknown gate"]
        GATE --> CAT["Catalog lookup (SQLite)"]
        CAT --> TPL["Deterministic template engine"]
        TPL --> API
        API --> DB[("SQLite file: poc.db<br/>cases · catalog · audit")]
        API --> RS
    end
```

No reverse proxy, no TLS, no container registry, no orchestrator. Two processes
(or one `docker compose`) and a file.

---

## How to run it locally

**Prerequisites:** Python 3.11+, Node 20+, (optional) Docker. No accounts, no
cloud, no API keys.

**Option A — native, simplest:**

```
# backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
make seed            # creates poc.db (SQLite) + seeds the 5-system catalog
make fixtures        # generates synthetic radiograph-like test images
make dev             # uvicorn on http://localhost:8000  (STUB model by default)

# frontend (second terminal)
cd frontend
npm install
npm run dev          # Vite on http://localhost:5173
```

Open `http://localhost:5173`, upload a generated fixture, see the top-3 +
confidence + POC banner, submit feedback.

**Option B — one command via Docker Compose:**

```
docker compose up        # brings up api (:8000) + web (:5173) + SQLite volume
```

`docker-compose.yml` has exactly two services and a named volume for `poc.db`.
No external services.

**Switching the stub for a fixture-trained model (optional stretch):**

```
make train-detector      # YOLO11 on synthetic fixtures (CPU ok, proves the loop)
make train-classifier    # timm classifier on cropped fixtures
make eval                # top-1/top-3 + reliability on the fixture test split
INFERENCE=REAL make dev   # same API contract, real model code path
```

---

## POC task list (subset of the Agent-Ready Task Plan)

Reuses the task IDs. Cloud/compliance tasks are **DEFERRED**, not done.

```
LOCAL POC
│
├── ☐ T0.1   Light scope note: 5 systems, "POC / synthetic only" decision (1 paragraph)
├── ☐ T0.2   Monorepo scaffold (frontend / backend / ml / shared)
├── ☐ T0.3   Frozen API contract  ⟵ still the sacred single source of truth
├── ☐ T0.4   CI: lint + typecheck + unit tests (local only, no deploy stage)
├── ⊘ T0.5   Cloud/secrets/access  → DEFERRED (local: SQLite file, no auth)
│
├── ☐ T1.1   FastAPI skeleton (/analyze /feedback /health) — no auth for POC
├── ☐ T1.2   Synthetic fixture generator
├── ☐ T1.3   Stub InferenceSource
├── ☐ T1.4   SQLite schema + migrations + 5-system catalog seed (no pgvector)
├── ☐ T1.5   Deterministic explanation template engine + tests
├── ☐ T1.6   Confidence + unknown gate + tests
├── ☐ T1.7   /analyze wired end-to-end on the stub + persistence + audit row
├── ☐ T1.8   Ingest hygiene: strip metadata, content-hash (good habit even for POC)
│
├── ☐ T2.1   React+TS+Vite scaffold, typed client from T0.3, zod validation
├── ☐ T2.2   Upload screen (file + drag-drop) for synthetic fixtures
├── ☐ T2.3   In-browser quality gate (Web Worker: resolution + blur)
├── ☐ T2.4   Result screen: crop, top-3, POC banner, explicit unknown state
├── ☐ T2.5   Feedback control (correct/wrong/correct-it) → /feedback
├── ☐ T2.6   Minimal history view (no login for POC)
├── ☐ T2.7   E2E happy-path test (Playwright) on stub  ⟵ ⭐ FIRST POC VIEW
│
└── STRETCH (optional, still local, still synthetic)
    ├── ☐ T3.1–T3.5  ML pipeline code, trained/eval'd on synthetic fixtures only
    ├── ☐ T3.6        Real InferenceSource behind the same contract (flagged)
    └── ☐ T3.7        Tiny "is-this-a-radiograph" gate model → into the Worker

DEFERRED ENTIRELY for a local POC (belongs to the full MVP / Manual-Tasks track):
   ⊘ T3.8 real dataset · ⊘ T3.9 real GPU training · ⊘ T3.10 clinical eval
   ⊘ T4.4 deploy topology · ⊘ T4.5 cloud deploy + real test set · ⊘ T4.6 compliance gate
```

---

## What's deliberately deferred (and the trigger to stop)

Deferred: cloud provisioning, auth/access control, secrets management,
deployment, data residency, DPA, real dataset sourcing, real training,
clinical evaluation, and the UK MDR/MHRA + UK GDPR compliance gates.

**Stop-the-POC triggers — if any becomes true, this file no longer applies and
you move to the MVP Plan + Manual-Tasks track:**
- a real patient radiograph is about to be used;
- a clinician will use the output to inform a real decision;
- it will be hosted anywhere other than `localhost`;
- it will be shown externally as a working product rather than an internal POC.

---

## Definition of done (POC)

The POC is complete at **T2.7**: from a clean machine, two commands bring up a
local web app that takes a synthetic fixture image and returns a schema-valid
top-3 + confidence + deterministic explanation, shows the POC banner, handles
the "unknown" path honestly, persists a case + audit row to SQLite, and the
end-to-end test is green — all offline, on `localhost`, with zero cloud and
zero real data.

Everything beyond that is a deliberate, recorded deferral — not a gap.
