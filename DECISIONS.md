# Implantic — Frozen Decisions

> Append-only record of locked product/architecture decisions.
> Each entry has an ID, owner, and date. Do not edit prior entries; add a superseding entry instead.

---

## D0 — Engagement scope (locked by user prompt 2026-05-16)

- Deliver Phase 0 → T2.7 (FIRST MVP VIEW): clickable end-to-end web app on **stub model + synthetic fixtures**.
- No real data, no real model, no cloud vision/inference API.
- Per-task focused commits; pause for review on `[A+R]` gates.

## D0.1 — Pivot to **Local POC** (locked by user prompt 2026-05-16)

Active spec from this point onward: `Implant-ID-Local-POC.md`. Scope reduces to a
local-only proof of concept that runs on `localhost` with two commands. The
architecture, the frozen API contract, and the safety invariants stay the
same — the cloud, auth, and compliance scaffolding switch off.

Locked deltas:

1. **DB:** SQLite single-file `poc.db`. No PostgreSQL, no pgvector, no
   Alembic-on-Postgres. SQLAlchemy models stay cross-dialect so a future
   MVP can swap the URL.
2. **Auth:** none. The access-list + JWT code from T1.1 is removed; routes
   are unauthenticated. `T0.5` stays DEFERRED.
3. **Banner:** contract banner strings change to the POC wording —
   `warning_banner: "POC — not for clinical use, synthetic data only."` and
   per-implant `warning: "POC — not for clinical use, synthetic data only."`.
   Contract version bumps to `0.2.0`. The T0.3 schema tripwire updates to
   match.
4. **POC boundary:** synthetic / public data only; localhost only; not a
   medical device. Any breach (real radiographs, network deployment,
   clinician decision use) ends the POC and triggers the full MVP track.
5. **Stretch (T3.1–T3.7) stays optional**, still on synthetic fixtures only.
   Manual-Tasks track (`Implant-ID-Manual-Tasks.md`) is the explicit
   off-ramp for any work the POC defers.

Commits already shipped under the MVP framing (T0.1–T0.4, T1.1–T1.3) are
kept verbatim; subsequent commits land **amendments** where wording/scope
differs and reference this decision (D0.1).

## D1 — Tech stack (locked, no substitution)

- **Frontend:** React + TypeScript + Vite + Tailwind + TanStack Query + zod
- **Backend:** FastAPI + PostgreSQL (with migrations)
- **ML:** Ultralytics YOLO11, timm (EfficientNetV2), MONAI, MLflow
- Self-hosted only.

## D2 — Safety invariants (product requirements, not preferences)

1. Explanation layer = deterministic template engine. No LLM, no generative text.
2. Every user-facing screen carries the POC banner: **"POC — not for clinical use, synthetic data only."** (see D0.1).
3. Output is always top-3 + calibrated confidence with an explicit `unknown / low-confidence` path. Never present a single definitive answer; never show a low-confidence guess as if it were an answer.
4. Anonymise at ingest: strip metadata, no PII persisted, content-hash only.
5. No patient/research data leaves the app's own backend. *POC corollary:* nothing leaves `localhost`.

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
| D0.1| 2026-05-16 | Pivot to Local POC (SQLite, no auth, POC banner)  | user  |
