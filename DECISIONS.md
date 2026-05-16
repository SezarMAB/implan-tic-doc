# Implantic — Frozen Decisions

> Append-only record of locked product/architecture decisions.
> Each entry has an ID, owner, and date. Do not edit prior entries; add a superseding entry instead.

---

## D0 — Engagement scope (locked by user prompt 2026-05-16)

- Deliver Phase 0 → T2.7 (FIRST MVP VIEW): clickable end-to-end web app on **stub model + synthetic fixtures**.
- No real data, no real model, no cloud vision/inference API.
- Per-task focused commits; pause for review on `[A+R]` gates.

## D1 — Tech stack (locked, no substitution)

- **Frontend:** React + TypeScript + Vite + Tailwind + TanStack Query + zod
- **Backend:** FastAPI + PostgreSQL (with migrations)
- **ML:** Ultralytics YOLO11, timm (EfficientNetV2), MONAI, MLflow
- Self-hosted only.

## D2 — Safety invariants (product requirements, not preferences)

1. Explanation layer = deterministic template engine. No LLM, no generative text.
2. Every user-facing screen carries the **"Research use only — not for clinical decisions"** banner.
3. Output is always top-3 + calibrated confidence with an explicit `unknown / low-confidence` path. Never present a single definitive answer; never show a low-confidence guess as if it were an answer.
4. Anonymise at ingest: strip metadata, no PII persisted, content-hash only.
5. No patient/research data leaves the app's own backend.

---

## T0.1 — Intended-use statement & 5 implant systems / 3 manufacturers — **[H] TODO**

> Owner: **Human (product/clinical lead)**. Agent placeholder only — do not author content.

**TODO (human):**
- [ ] Write the one-paragraph intended-use statement (research-only).
- [ ] Pick the **5 implant systems / 3 manufacturers** by *data availability*, not market share.
- [ ] Record both here, signed and dated.
- [ ] Until this is filled in, downstream code treats manufacturer / system / connection as opaque strings (no enums).

## T0.5 — Hosting, GPU, Postgres, secrets, access-list — **[H] TODO**

> Owner: **Human (infra owner)**. Agent placeholder only.

**TODO (human):**
- [ ] Choose UK/EU hosting target and residency policy.
- [ ] Provision GPU environment for training (Phase 3+).
- [ ] Provision managed Postgres (UK/EU region).
- [ ] Provision secrets store; rotate keys.
- [ ] Build access-list of research participants (email or SSO subject IDs).
- [ ] Record the chosen provider(s) and region(s) here.

## T3.8 / T3.9 / T3.10 — **[H] TODO** (Phase 3 human gates, not yet reached)

> Owner: **Human (data / compute / clinical)**.

**TODO (human, deferred):**
- [ ] T3.8: Source real labelled data (data-sharing agreements, DPIA).
- [ ] T3.9: Run real training on GPU and freeze a model artifact.
- [ ] T3.10: Clinical evaluation + sign-off on top-3 + calibration thresholds.

## T4.x — **[H] TODO** (regulatory / clinical, deferred)

> Owner: **Human (regulatory / QMS)**.

---

## Decision log

| ID  | Date       | Decision                                          | Owner |
|-----|------------|---------------------------------------------------|-------|
| D0  | 2026-05-16 | Engagement scope locked                           | user  |
| D1  | 2026-05-16 | Tech stack locked                                 | user  |
| D2  | 2026-05-16 | Safety invariants locked                          | user  |
