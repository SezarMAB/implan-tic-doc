# Implant Recognition MVP — Manual Tasks (Human-Only Work)

*The tasks Claude Code cannot do. Everything here needs a person: a decision,
an account, data, compute you pay for, or clinical/regulatory judgement.
Companion to the Architecture, MVP Plan, and Agent-Ready Task Plan.*

---

## To-Do Tree

```
MANUAL WORK
│
├── TRACK 1 — Decisions & Governance  (start day one)
│   └── ☐ T0.1  Intended-use statement + research-only decision + pick 5 systems / 3 manufacturers
│
├── TRACK 2 — Infrastructure & Accounts  (needed before deploy/train)
│   └── ☐ T0.5  Provision UK/EU hosting · GPU env · Postgres · secrets · access list
│
├── TRACK 3 — Data  (THE CRITICAL PATH — start day one, runs for months)
│   ├── ☐ T3.8  Source, clean, ground-truth, licence the real labelled dataset
│   └── ☐ T3.9  Run real training on real GPU compute
│
├── TRACK 4 — Clinical & Regulatory Judgement  (after a real model exists)
│   ├── ☐ T3.10 Clinical/SME evaluation of real outputs
│   ├── ☐ T4.5  Deploy to UK/EU infra + run on real held-out test set
│   └── ☐ T4.6  §8 evaluation-gate sign-off + §9 UK compliance checklist
│
└── REVIEW GATES — agent builds, you must approve
    ├── ☐ T0.3  Approve the frozen API contract (before anything depends on it)
    ├── ☐ T2.7  Click through the end-to-end app; confirm UX + safety wording
    └── ☐ T4.4  Confirm deployment topology + data residency BEFORE provisioning
```

**Critical-path rule:** T0.1 and T3.8 begin on day one, in parallel with all
agent coding. Dataset sourcing — not the build — is the long pole.

---

## How to do each task

### ☐ T0.1 — Intended-use statement + scope decisions  *(Track 1)*

This is the foundational regulatory artifact; classification, risk, and
evaluation all flow from it. It is a structured writing + decision task, not
freeform.

**How:** Produce a `DECISIONS.md` with three things.
1. **Intended-use statement** — one tight paragraph covering: what the software
   does; the clinical purpose; the intended user (e.g. "a qualified dental
   clinician"); the use environment; the input (panoramic/periapical
   radiograph); the output (a *ranked shortlist* + confidence, as decision
   support); and an explicit "does NOT" line (does not diagnose, does not
   measure dimensions, does not recommend treatment, research-use-only at this
   stage).
2. **The 5 systems / 3 manufacturers**, with the reason each was chosen.
3. The recorded **research-only** decision and who owns it.

**What "good" looks like:** precise verbs. "Provides a ranked list of candidate
implant systems from a radiograph as decision support" — not "helps with
implants." Systems chosen because you can obtain clean ground-truthed images of
them, they are visually distinguishable, and they are clinically common in your
market.

**Pitfalls:** vague scope (makes classification impossible); choosing systems by
market share when you have no data for them.

**Evidence to keep:** `DECISIONS.md`, version-controlled, dated.

---

### ☐ T0.5 — Provision infrastructure & accounts  *(Track 2)*

**How:**
- Pick a **UK or EU region** (e.g. AWS London `eu-west-2`, Azure UK South, GCP
  London `europe-west2`, or a UK provider) and sign the provider **DPA**.
- A **GPU environment** for training — a single mid-tier GPU (T4/A10-class) is
  enough for a 5-class MVP; use on-demand or spot and shut it down between runs.
- **Managed PostgreSQL** in the same region; database on a private subnet.
- A **secrets manager** (cloud-native or Vault) — no secrets in the repo.
- An **access list**: an allowlist of research-participant identities behind an
  IdP, or the app behind a private network. Keep it small and revocable.
- Keep app + API + DB in one private network; only the web tier is public.

**Pitfalls:** leaving GPU instances running (cost); public database; secrets in
code; choosing a non-UK/EU region "to start" (data-residency debt).

**Evidence to keep:** region attestation, signed DPA, a one-page network
diagram, the access list and its owner.

---

### ☐ T3.8 — The real labelled dataset  *(Track 3 — the bottleneck)*

The hardest task in the whole project, and the one that actually determines
whether the MVP means anything. The agent can build the data loader; it cannot
obtain or verify the images.

**The non-negotiable principle:** the implant label must come from *records of
what was actually placed* (clinical/surgical/prosthetic notes, the implant
passport or packaging sticker) — **never** guessed from the image. Guessing the
label from the image to then train an image classifier is circular and produces
a model that learns your guesses.

**How — pick and combine sources:**
- **Partner clinics (primary, best):** retrospective pull of radiographs where
  the implant system is documented in the patient record. Requires research
  governance/ethics approval, an appropriate consent or anonymised-research
  legal basis under UK GDPR, a data-sharing agreement, and anonymisation at
  ingest.
- **Public/research datasets (bootstrap only):** useful to prove the pipeline
  and pre-train, not for brand-level truth — public dental X-ray sets generally
  lack reliable system labels. Check licences.
- **Manufacturer reference material:** limited supplementary signal.

**Labelling protocol:**
- Per image: (a) implant present? (b) a bounding box per fixture (two
  annotators + adjudication for boxes); (c) the manufacturer/system label taken
  from the record.
- Tooling: CVAT / Label Studio / Roboflow.
- **Split by patient**, never by image — the same patient must not appear in
  both train and test. Stratify by system. Deliberately include imperfect
  images (over/under-exposed, cut-off apex, foreign bodies, misaligned).
- Tag every image with: source, consent basis, label source, capture device,
  date. This provenance *is* your Good Machine Learning Practice evidence.

**Realistic volume:** the strong published benchmark used ~156k radiographs.
You will not have that. A weak-but-demonstrable 5-class MVP needs roughly
several hundred clean, correctly-labelled images per class as a floor — state
the limitation honestly in every result.

**Pitfalls:** label noise from image-guessing (fatal, circular); patient
leakage across splits (inflated, fake accuracy); all images from one
clinic/device (won't generalise); class imbalance.

**Evidence to keep:** the dataset card (sources, sizes, splits, consent basis,
known biases), the labelling protocol, annotator agreement stats.

---

### ☐ T3.9 — Run real training on real compute  *(Track 3)*

Uses the agent-written scripts (task-plan T3.2–T3.5); the running and iteration
is yours.

**How:** Freeze a dataset version in MLflow → train the detector, check recall
→ crop → train the classifier → temperature-scale for calibration → produce the
eval report. Iterate hyperparameters and augmentation; for radiographs,
augment with rotation and brightness/contrast/exposure/noise jitter so the
model survives the imperfect images real users upload. Match preprocessing
exactly between training and serving.

**Pitfalls:** tuning against the test set (touch it once, at the very end);
over-augmentation; train/serve preprocessing mismatch; unlogged runs.

**Evidence to keep:** every run in MLflow with its dataset version, config, and
metrics.

---

### ☐ T3.10 — Clinical / SME evaluation  *(Track 4 — your dental expertise)*

The accuracy number is not the evaluation. You are.

**How:** Take a stratified sample (≈50–100 cases) covering every system, some
look-alike pairs, some deliberately imperfect images, and some out-of-scope
implants the model was never trained on. For each, judge: is the top-1
plausible? Is the true system in the top-3? When wrong, is it a *reasonable*
look-alike confusion or a *dangerous* one? Does "unknown" correctly fire on poor
or out-of-scope images, or does it over-confidently guess? Write a sign-off:
acceptable / not, with the failure modes catalogued.

**Pitfalls:** signing off on aggregate metrics without inspecting failures; not
stress-testing the unknown/out-of-distribution behaviour (the most
safety-critical path).

**Evidence to keep:** the signed evaluation note + the failure-mode catalogue —
this is clinical-evaluation evidence for the regulatory file.

---

### ☐ T4.5 — Deploy + run on the real held-out test set  *(Track 4)*

**How:** Deploy the review-approved (T4.4) manifests to UK/EU infra. Run the
**frozen** model **once** on the real held-out test set — data that was never
seen in training or tuning. Capture top-1, top-3, per-class, confusion matrix,
calibration/reliability, latency, and behaviour on imperfect and out-of-scope
images. Produce the eval report tied to exact dataset + model versions.

**Pitfalls:** any test-set contamination invalidates the result; re-running and
keeping the best score is self-deception.

**Evidence to keep:** the locked eval report with version hashes.

---

### ☐ T4.6 — §8 evaluation gate + §9 UK compliance checklist  *(Track 4)*

**How — §8:** decide pass/fail against thresholds you set **before** seeing the
results. State outcomes as "narrows to a top-3 shortlist with X% top-3 on N
systems," never "identifies implants."

**How — §9:** walk the checklist: intended-use done; provisional
classification (re-check the **current** MHRA software flowchart — the UK AI
medical-device framework and statutory instruments are changing through 2026,
so do not rely on an old classification); ISO 14971 risk file opened; ISO 13485
QMS skeleton; GMLP recorded; PCCP outline; UK GDPR / DPIA / special-category
handling; post-market-surveillance plan stub; decision on whether to engage the
MHRA **AI Airlock** sandbox; and the explicit "prototype performance ≠ clinical
validation" line in all materials. Engage a UK medical-device regulatory
consultant before any clinical claim.

**Pitfalls:** setting thresholds after seeing results; treating a successful
research prototype as a validated device.

**Evidence to keep:** the gate decision record and the completed checklist with
owners and dates.

---

## Review gates (agent builds it — you decide it's done)

### ☐ T0.3 — Approve the frozen API contract
Check the `/analyze` and `/feedback` schemas match the MVP plan §7, include
`research_only`, the top-3 + confidence + `unknown` shape, and model-version
fields. Once you approve, it is immutable — every downstream task depends on
it. *Spend real time here; this is the cheapest place to catch a structural
mistake.*

### ☐ T2.7 — Click through the end-to-end app
On the stub/fixture build: confirm the research-only banner is unmissable, the
unknown state never shows a low-confidence guess as an answer, the top-3 + crop
render correctly, and a failed feedback submission is not silently dropped.

### ☐ T4.4 — Confirm deployment topology + data residency
Before anything is provisioned: confirm region is UK/EU, the database is
private, secrets are managed, and the data-flow diagram shows nothing leaving
your infrastructure.

---

## One-line summary

The agent gets you a working app on fake data. **You** supply the decisions
(T0.1), the infrastructure (T0.5), the data (T3.8 — the real bottleneck), the
training runs (T3.9), and the clinical + regulatory judgement (T3.10, T4.5,
T4.6). Start T0.1 and T3.8 today.
