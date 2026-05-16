# Implant Recognition MVP — Agent-Ready To-Do Task Plan

*Companion to the Architecture doc and the Web-App MVP plan. This is the execution backlog, structured for Claude Code.*

---

## How to use this with Claude Code

- **One task = one session = one PR.** Paste the task's *Goal* + *Acceptance criteria* + the named contract file. Don't hand it the whole document.
- **The API contract file (T0.3) is frozen and sacred.** Every other task builds against it. If a task seems to need a contract change, stop and decide it as a human first.
- **Contract-first, stub-first.** The agent builds and proves the *entire* pipeline against a stub model + synthetic fixture images before any real data exists. This is what lets agent work (code) and human work (data, compute, clinical eval) run in parallel.
- **Tag legend:**

| Tag | Meaning |
|---|---|
| **[A]** | Agent can own end-to-end; you review the PR |
| **[A+R]** | Agent does it, but needs your judgement / a review gate to be "done" |
| **[H]** | Human only — agent cannot do this (data, compute, accounts, clinical/regulatory judgement) |

- **Milestone to watch:** the **FIRST MVP VIEW** marker below — a clickable, end-to-end-working app on stub model + fixtures, reachable almost entirely by the agent. The *clinically meaningful* MVP needs the [H] gates after it.

---

## Phase 0 — Foundations & governance

- [ ] **T0.1 [H]** Write the one-paragraph **intended-use statement** and record the **research-only** decision. Pick the **5 implant systems / 3 manufacturers** by data availability, not market share. *Done when: a short `DECISIONS.md` exists with these recorded.*
- [ ] **T0.2 [A]** Scaffold the monorepo: `frontend/`, `backend/`, `ml/`, `infra/`, `shared/`, root `README`, license, `.editorconfig`, pre-commit hooks. *Done when: repo builds empty, lint/format runs, README explains layout.*
- [ ] **T0.3 [A]** Define the **frozen API contract** as the single source of truth: OpenAPI/JSON schema + generated Pydantic models (backend) + generated TS types & `zod` schemas (frontend) for `/analyze` and `/feedback`, exactly matching §7 of the MVP plan (including `research_only: true`). *Done when: types generate on both sides from one schema file; a schema test asserts the example payload validates.*
- [ ] **T0.4 [A]** CI skeleton: lint, typecheck, unit tests for all three packages; PR template referencing task IDs. *Done when: CI is green on an empty scaffold.*
- [ ] **T0.5 [H]** Provision: UK/EU hosting target, a GPU environment for training, Postgres instance, secrets store, access list of research participants. *Agent cannot do this — accounts, money, residency choices.*

## Phase 1 — Backend & ML, contract-first against stubs

- [ ] **T1.1 [A]** FastAPI app skeleton: `/analyze`, `/feedback`, `/health`; auth middleware (access-list + short-lived token); structured logging; CORS for same-origin SPA. *Done when: endpoints return schema-valid stub responses; auth rejects non-listed users; tests pass.*
- [ ] **T1.2 [A]** **Synthetic fixture generator** in `ml/fixtures/`: programmatically produce N radiograph-like grayscale images with fake "fixture" shapes + a manifest of ground-truth labels across the 5 classes. *Done when: `make fixtures` outputs images + labels.json; deterministic with a seed.*
- [ ] **T1.3 [A]** **Stub inference module** behind an `InferenceSource` interface: given an image, returns deterministic schema-valid detections + ranked predictions derived from the fixture manifest. *Done when: stub plugs into `/analyze`; same interface the real model will implement later.*
- [ ] **T1.4 [A]** Postgres schema + migrations: `cases`, `implant_predictions`, `catalog_systems`, `catalog_components`, `lookalike_clusters`, `feedback_events`, `model_versions`, `audit_log` (append-only). Seed `catalog_*` for the 5 systems. *Done when: migrations apply clean; seed loads; FK from predictions → model_versions enforced.*
- [ ] **T1.5 [A]** **Deterministic explanation template engine** (pure function: structured prediction + catalog row → fixed sentence templates, research-only wording). *Done when: unit tests cover top-match, unknown, and look-alike cases; no free text path exists.*
- [ ] **T1.6 [A]** **Confidence + unknown gate** as a pure, tested function (threshold + top-1/top-2 margin → `predictions` or `unknown`). *Done when: unit tests cover confident, ambiguous, and below-threshold inputs.*
- [ ] **T1.7 [A]** Wire `/analyze` end to end on the **stub**: ingest → (stub) detect → classify → gate → catalog join → template → persist case + audit row → schema-valid response. `/feedback` appends to log. *Done when: integration test drives a fixture image through the real HTTP path and asserts the full response + DB rows.*
- [ ] **T1.8 [A]** Ingest **anonymisation**: strip EXIF/metadata, never persist filename/PII, content-hash the image. *Done when: test asserts no metadata survives and only the hash + anonymised blob are stored.*

## Phase 2 — Web app against the stub backend

- [ ] **T2.1 [A]** React + TS + Vite scaffold: routing, Tailwind, TanStack Query, typed API client generated from T0.3, `zod` response validation, error boundary. *Done when: app builds, calls stub `/health`, typecheck clean.*
- [ ] **T2.2 [A]** **Upload/capture** screen: file input + drag-and-drop (PNG/JPG); optional `getUserMedia` capture with a hard photo-of-screen warning; canvas crop/confirm step. *Done when: user can select/crop an image and see it staged; rejects non-image files.*
- [ ] **T2.3 [A]** **In-browser quality gate** in a Web Worker: resolution/dimension minimum + variance-of-Laplacian blur on canvas; returns pass/warn/reject with reasons. (Radiograph-classifier slot stubbed — see T3.7.) *Done when: worker runs off main thread; unit tests on known sharp/blurry fixtures; UI blocks upload on reject.*
- [ ] **T2.4 [A]** **Result screen**: shows the returned crop, ranked top-3 with confidence bars, matched catalog refs, the **research-only banner**, and an explicit **unknown** state that tells the user how to get a better image (never a low-confidence guess as an answer). *Done when: renders correctly for confident, unknown, and multi-implant stub responses.*
- [ ] **T2.5 [A]** **Feedback control** (Correct / Wrong / Correct-it) posting to `/feedback`; optimistic UI; never silently drops a correction (local retain + retry on failure). *Done when: test asserts a failed post is retried and not lost.*
- [ ] **T2.6 [A]** Auth/access-list login + simple **history** view (past cases for the user). *Done when: non-listed user is blocked; history lists prior stub cases.*
- [ ] **T2.7 [A+R]** **End-to-end happy-path test** (Playwright) against the stub backend: login → upload fixture → see top-3 → submit feedback. *Done when: E2E green in CI.* **Review gate: you click through it once and confirm the UX/safety wording is acceptable.**

> ### ⭐ FIRST MVP VIEW reached here
> After T2.7 you have a **clickable, end-to-end-working web app on stub model + synthetic fixtures**, almost entirely agent-built. It demos the whole flow and safety behaviour. It does **not** yet recognise real implants — that needs Phase 3 + the human gates.

## Phase 3 — Real ML pipeline (agent writes & runs on fixtures; human supplies data/compute/judgement)

- [ ] **T3.1 [A]** Data loader + preprocessing using **MONAI** transforms; dataset-versioning hooks to **MLflow**; runs on the T1.2 synthetic set to prove correctness. *Done when: a tiny "train" run completes on fixtures and logs a dataset version.*
- [ ] **T3.2 [A]** **YOLO11 detector** training script + config (Ultralytics); trains on the fixture set to prove the loop runs; ONNX export; weights versioned in MLflow. *Done when: `make train-detector` runs on fixtures and produces a frozen, exported artifact.*
- [ ] **T3.3 [A]** **timm classifier** (EfficientNetV2-S) training script on cropped fixtures; checkpoint versioned. *Done when: `make train-classifier` runs on fixtures and logs metrics.*
- [ ] **T3.4 [A]** **Temperature-scaling** calibration script on a held-out split. *Done when: produces a calibrated model + a reliability-diagram artifact.*
- [ ] **T3.5 [A]** **Evaluation harness**: top-1 **and top-3**, confusion matrix, reliability diagram, all tied to a frozen dataset+model version in MLflow; emits a one-page eval report. *Done when: `make eval` produces the report on the fixture run.*
- [ ] **T3.6 [A]** **Real `InferenceSource`**: load YOLO + calibrated classifier, implement the exact T1.3 interface; behind a feature flag (`STUB` vs `REAL`). *Done when: backend integration test passes with `REAL` using the fixture-trained models.*
- [ ] **T3.7 [A]** Train the tiny **"is this a radiograph?"** gate model; export to ONNX-web; slot into the T2.3 worker. *Done when: worker rejects non-radiograph fixtures client-side.*
- [ ] **T3.8 [H]** Supply the **real labelled dataset** for the 5 systems (sourced, cleaned, ground-truthed, licence/consent cleared). *Hard bottleneck. Not a coding task.*
- [ ] **T3.9 [H]** Run **real training** on real GPU compute using T3.2–T3.5 scripts; iterate.
- [ ] **T3.10 [H]** **Clinical/SME evaluation**: review a sample of real outputs; confirm behaviour and the unknown path are sane.

## Phase 4 — Integration, hardening, real MVP

- [ ] **T4.1 [A]** Flip backend to `REAL` inference behind the flag; full E2E on fixtures still green; latency instrumentation added. *Done when: E2E + latency check pass with real-model code path on fixtures.*
- [ ] **T4.2 [A]** Audit + research-label logging verified end to end (every prediction + model version + clinician action; append-only). *Done when: a test asserts a full lineage row per request.*
- [ ] **T4.3 [A]** Error-state coverage: network, server, quality-rejected, no-implant, low-confidence each map to a specific, tested UI state. *Done when: each path has an E2E or component test.*
- [ ] **T4.4 [A+R]** Deployment manifests/Docker for the UK/EU target; runbook. **Review gate: you confirm the deployment topology and data-residency before anything is provisioned.**
- [ ] **T4.5 [H]** Deploy to UK/EU infra; run on the **real held-out test set**; capture the eval report.
- [ ] **T4.6 [H]** Pass the **§8 evaluation gate** (sign-off that top-3 on 5 systems + calibration + unknown behaviour are acceptable) and tick the **§9 UK compliance-readiness checklist**.

---

## Definition of done

- **First MVP *view* (demoable):** through **T2.7** — agent-built, runs end-to-end on stubs/fixtures. Reachable in days-to-weeks of agent sessions + your reviews.
- **First *meaningful* MVP (recognises real implants):** through **T4.6** — gated by T3.8 (data), T3.9 (compute), T3.10/T4.5/T4.6 (clinical & compliance judgement). These do not move faster because the code is done.

## Parallelisation

Phase 0 → then Phases 1 & 2 run together (both build on the frozen contract). Phase 3 ML code (T3.1–T3.7) can run alongside Phase 2. The human track (T0.5, T3.8, T3.9) should start at T0.1 and run continuously — **dataset sourcing is the critical path, not the code.**

## What to hand the agent, verbatim, per task

> "Implement {task ID + Goal}. Acceptance criteria: {paste}. Build against `shared/contract/openapi.yaml` (do not modify it). Use the stub model unless the task says otherwise. Open a PR; include tests proving each acceptance criterion."
