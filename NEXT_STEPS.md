# Implantic — Next Steps (manual, post-POC)

> Companion to `Implant-ID-Manual-Tasks.md`. The agent shipped the POC
> (Phase 0 → T2.7) on synthetic data and `localhost`. Everything below
> is **outside agent scope** — it needs human judgement, money, data,
> compute, or regulatory sign-off. Each item lists the task ID, *what*
> you need to do, *how* to do it, and the references / vendors you'll
> actually want.

The POC stays valid as long as **all three boundary conditions hold**
(see `Implant-ID-Local-POC.md` §"POC boundary"):

1. Synthetic / public data only — no real patient radiographs.
2. Local only — `localhost`, not exposed.
3. Not a medical device — every screen still carries the POC banner.

The instant any of those breaks, the POC is over and **all** the
items in this doc become non-optional.

---

## 1. Bookkeeping — quick wins (under a day)

### T0.1 — Pick the 5 systems / 3 manufacturers · `[H]`

**Why now:** the synthetic catalog uses `stub_*` placeholders. As soon
as you decide which systems to recognise, replace the labels — no
contract change is required because manufacturer/system are opaque
strings on the wire.

**How:**

1. Pick by **data availability**, not market share. Shortlist
   candidates that you can plausibly source ≥ 100 radiographs per
   class for in T3.8 (real-world cohort sizes for tooth-implant
   datasets sit at 100–500 / class for early models; e.g. Sukegawa et
   al. 2020).
2. Edit `ml/fixtures/manifest.py::CLASSES` to replace the five
   placeholder tuples — keep the IDs short, kebab/snake-style strings.
3. Re-run `make fixtures` and `make seed` so the catalog DB matches.
4. Write the **one-paragraph intended-use statement** into
   `DECISIONS.md` (e.g. *"research-use software that suggests up to
   three candidate implant systems from an intraoral periapical
   radiograph; not a medical device; for review by qualified
   clinicians on de-identified images"*).

**References to anchor the pick:**

- Sukegawa S. et al. — *Deep neural networks for dental implant system
  classification.* Biomolecules 2020. <https://doi.org/10.3390/biom10070984>
- Lee D-W. et al. — *Performance of a deep-learning algorithm for
  identifying implant systems.* J Periodontal Implant Sci. 2022.
  <https://doi.org/10.5051/jpis.2105980299>
- Manufacturer catalogues (for the visual reference):
  - Straumann <https://www.straumann.com/en/dental-professionals/products-and-solutions/implants.html>
  - Nobel Biocare <https://www.nobelbiocare.com/en-uk/implants>
  - Dentsply Sirona <https://www.dentsplysirona.com/en/discover/implants.html>
  - Osstem <https://www.osstem.com/products/implants>

### T0.3 — Sign off on the frozen contract · `[A+R]`

Already drafted at `shared/contract/openapi.yaml` (v0.2.0). Re-read the
file and either accept the POC banner wording or open one ticket per
change you want. Any later modification will need a contract bump and
re-generation of bindings on both sides.

### T2.7 — Click-through review · `[A+R]`

Run `make up` and walk:
`http://127.0.0.1:8093/` → New analysis → drag in
`ml/fixtures/out/img_0000.png` → Analyze → check the unknown / confident
copy → submit feedback → /history.

Confirm:
- POC banner visible on every screen.
- Unknown state never prints a prediction name.
- Decision badges are colour-coded sensibly for your audience.

---

## 2. Infrastructure & accounts — needed before any deploy or training run

### T0.5 — Provision UK/EU hosting · `[H]`

Even a non-clinical research deploy must stay in the UK/EU because
research participants live there.

**How:**

1. **Pick a region under a UK/EU jurisdiction** and sign the
   provider's DPA. Concrete options:
   - AWS London `eu-west-2` — DPA: <https://aws.amazon.com/compliance/eu-data-protection/>
   - Microsoft Azure UK South — DPA via the Online Services Terms.
   - GCP London `europe-west2` — DPA: <https://cloud.google.com/terms/data-processing-addendum>
   - UK-sovereign: UKCloud, Civo (London), Hetzner Helsinki
     `fsn1` (EU, GDPR-aligned).
2. **GPU environment** for T3.9. A single T4 / A10 / L4 is enough for
   a 5-class MVP — order on-demand:
   - AWS `g4dn.xlarge` / `g5.xlarge` (eu-west-2)
   - GCP `n1-standard-4` + 1×T4 (europe-west2)
   - Lambda Labs (London/Frankfurt)  <https://lambdalabs.com/>
   - Paperspace gradient (eu-central)
3. **Managed Postgres** in the same region, *private* subnet:
   - AWS RDS for PostgreSQL (eu-west-2)
   - Azure Database for PostgreSQL Flexible Server (UK South)
   - Crunchy Bridge (eu-west-2)
   - Supabase (eu-west-2) — only if you accept their sub-processors.
4. **Secrets manager** — no secrets in the repo:
   - AWS Secrets Manager / Parameter Store
   - Azure Key Vault
   - GCP Secret Manager
   - HashiCorp Vault (self-hosted) <https://developer.hashicorp.com/vault>
5. **Access list** — small, revocable:
   - SSO via Auth0 / Cognito / Azure AD / Google Workspace.
   - Or a VPN/Tailscale exit-node in front of the app.
6. **Network**: app + API + DB on one private network; only the web
   tier is public.

**Evidence pack to keep on file** (T4.6 will ask for it):
- Region attestation (provider console screenshot).
- Signed DPA (PDF).
- One-page network diagram (draw.io / Lucidchart export).
- Access-list file + its owner.

When you bring the stack up on real infrastructure: revisit the
`DECISIONS.md` D0.1 list — auth (T1.1 code still in git history,
removed in T1.1.1) needs to come back, the SQLite URL swaps for
`postgresql+psycopg://...`, and the banner wording should drop "POC"
in favour of "Research use only — not for clinical decisions".

---

## 3. Data — the critical path (months)

### T3.8 — Source, clean, ground-truth, license the real dataset · `[H]`

**This is the long pole.** Start on day 1, in parallel with everything
else.

**Sub-tasks:**

1. **Define inclusion / exclusion criteria** for the radiographs you
   will accept (modality = periapical / panoramic, encounter year,
   adult dentition, exclude orthodontic appliances, etc.).
2. **Negotiate data-sharing agreements** with one or more clinics.
   For NHS data in the UK:
   - NHS HRA Approvals  <https://www.hra.nhs.uk/approvals-amendments/what-approvals-do-i-need/>
   - NHS HRA Confidentiality Advisory Group (CAG)  <https://www.hra.nhs.uk/about-us/committees-and-services/confidentiality-advisory-group/>
   - REC ethics review (proportionate / full)  <https://www.hra.nhs.uk/approvals-amendments/types-research-approval/>
   - ICO guidance on health-research GDPR lawful bases:
     <https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/scientific-research/>
3. **DPIA** (Data Protection Impact Assessment) — required for any
   processing of medical-imaging PHI.
   - ICO template: <https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/accountability-and-governance/guide-to-accountability-and-governance/data-protection-impact-assessments/>
4. **Anonymisation** — strip DICOM tags, hash patient IDs. The POC
   already strips EXIF (`backend/app/ingest/anonymise.py`); add a
   DICOM-aware path before ingest. References:
   - DICOM Standard PS3.15 Confidentiality Profile.
   - Aryanto K. et al. *Free DICOM de-identification tools in
     clinical research.* Eur Radiol 2015.
5. **Annotation pipeline:**
   - Tooling: CVAT (open source) <https://www.cvat.ai/>, Label
     Studio <https://labelstud.io/>, RedBrick AI, V7 Darwin.
   - Two-reader + consensus protocol. Log every annotator's ID +
     timestamp (provenance is what T4.6 will ask for).
   - Plan for **≥ 200 images per class** before serious training;
     **≥ 500** for a robust top-3 metric.
6. **Splits**: train / val / **untouched** held-out test set frozen
   at the start of T3.9. Tag every split in MLflow.
7. **Licence the dataset** — record who owns the rights, the
   purpose-of-use clause, and the destruction date.

**Public datasets you can use as preliminary baseline / pre-train
material** (none ground-truth implant-system labelled, but useful for
detector pre-training):

- Tufts Dental Database (panoramic): <https://tdd.ece.tufts.edu/>
- Children's Dental Panoramic Radiographs dataset (Kaggle): <https://www.kaggle.com/datasets/sotinder/children-dental-panoramic-radiographs>
- DENTEX (TMI 2024): <https://dentex.grand-challenge.org/>

### T3.9 — Run real training on real GPU compute · `[H]`

Uses the agent-written code (T3.1–T3.5) — *the running and iteration
are yours*.

**Concrete workflow:**

1. Freeze a dataset version in MLflow (`mlflow.log_param("dataset",
   v1)`).
2. Train the YOLO11 detector first; check **recall**, not just mAP.
3. Crop detections at training time → produce the classifier dataset.
4. Train the EfficientNetV2-S classifier (timm). Augment with:
   rotation ±10°, brightness/contrast ±15 %, gaussian noise σ ≤ 4,
   tiny perspective warp. **Match training preprocessing exactly to
   serving preprocessing** (`backend/app/inference/`).
5. **Temperature-scale** the logits on a held-out split (Guo et al.
   2017, *On Calibration of Modern Neural Networks*). Verify the
   reliability diagram.
6. Produce the eval report with top-1, **top-3**, confusion matrix,
   per-class reliability.

**Hyperparameter starting points** for 5-class periapical/panoramic
implants (from the literature in §1):

- YOLO11n / YOLO11s, image size 640, 100 epochs, batch 16.
- EfficientNetV2-S, image size 224 (crops), batch 64, AdamW lr 1e-4,
  cosine schedule, weight decay 1e-2.
- Temperature scaling: a single scalar T fit on validation NLL.

**Pitfalls:** tuning against the test set (don't — touch it once at the
end), over-augmentation that destroys threading patterns, train/serve
preprocessing mismatch, unlogged runs (every run in MLflow with its
git-sha and dataset-id).

---

## 4. Clinical / regulatory judgement — after a real model exists

### T3.10 — Clinical / SME evaluation · `[H]`

Run the calibrated model on the held-out set. Then:

1. **Two-clinician review** of the model's top-3 against the
   ground-truth. Independently. Record disagreements.
2. **Define the unknown-rate threshold** that's acceptable for your
   intended use (the POC defaults `0.60 / 0.10` — see
   `app/gating/decision.py`). The threshold is a clinical choice, not
   an ML choice.
3. **Failure-mode taxonomy** — write down which classes the model
   confuses (look-alike clusters) and which radiograph artefacts it
   fails on. Feeds back into the catalog's `look_alikes`.

References:

- IDEAL-D framework for ML in surgery: <https://www.idealcollaboration.net/wp-content/uploads/2019/02/IDEAL-Statement_-Recommendations-for-Reporting-Surgical-Innovation.pdf>
- DECIDE-AI reporting guideline: <https://www.decide-ai.org/>
- CONSORT-AI / SPIRIT-AI extensions if you intend prospective study
  publication: <https://www.consort-statement.org/extensions/>

### T4.5 — Deploy + run on the real held-out test set · `[H]`

Stand up the stack in the T0.5 region. Re-enable auth. Re-point the
backend at the real-trained `InferenceSource` (`INFERENCE=REAL`).
Run the held-out set once.

### T4.6 — Evaluation gate + UK compliance checklist · `[H]`

**Evaluation gate (research):**

- Top-3 accuracy meets the threshold you picked in T3.10.
- Calibration (ECE) below your threshold.
- Demographic / device fairness analysis (per clinic / per scanner).
- Per-class confusion is documented and tolerable.

**UK regulatory landscape if you ever move past research:**

- **UK MDR 2002 (post-Brexit Medical Devices Regulations)** — MHRA's
  guide: <https://www.gov.uk/government/publications/in-vitro-diagnostic-medical-devices-guidance-on-legislation>
- **MHRA software guidance** — *Software and Artificial Intelligence
  (AI) as a Medical Device*: <https://www.gov.uk/government/publications/software-and-artificial-intelligence-ai-as-a-medical-device>
- **MDCG 2019-11** classification of software MD (still informative).
- **EU MDR 2017/745** if you want to sell into the EU.
- **ISO 14971** Risk management for medical devices.
- **ISO 13485** Quality management system.
- **IEC 62304** Medical device software lifecycle.
- **IEC 82304-1** Health software safety.
- **DCB0129 + DCB0160** — NHS Digital clinical risk standards if
  deploying in the NHS: <https://digital.nhs.uk/services/clinical-safety>
- **NICE Evidence Standards Framework for digital health
  technologies**: <https://www.nice.org.uk/about/what-we-do/our-programmes/evidence-standards-framework-for-digital-health-technologies>

**Privacy:**

- UK GDPR + DPA 2018.
- ICO accountability framework.
- DCB0129/0160 sit alongside a DPIA.

You will need a regulatory consultant. Names that show up in dental
device work: BSI, TÜV Süd, DEKRA, SGS, MDC Medical Device Certification.

---

## 5. POC boundary-crossing checklist

When **any** of these flips, stop and re-open this list:

- [ ] You decide to take a real patient radiograph through the system.
- [ ] You want a clinician to use the output for a decision.
- [ ] You deploy past `localhost`.
- [ ] You share the URL with anyone outside the research participant list.

Each of those triggers the full Track 1–4 of `Implant-ID-Manual-Tasks.md`.

---

## 6. Status snapshot — what the code already does

For your reference when planning the items above:

- Frozen API contract (v0.2.0) at `shared/contract/openapi.yaml`.
- 100 backend pytest, 42 frontend vitest, 3 Playwright e2e — all green.
- Deterministic explanation template engine (no LLM, slot whitelist) —
  `backend/app/explanation/`.
- Confidence + unknown gate (pure function with thresholds 0.60 /
  0.10) — `backend/app/gating/`.
- Anonymise-at-ingest (EXIF/IPTC/XMP/ICC/PNG text chunks stripped,
  content hash of cleaned bytes only) — `backend/app/ingest/`.
- SQLite schema with FK enforcement + append-only `feedback_events` +
  `audit_log` — `backend/app/db/`.
- Stub `InferenceSource` with hash-matched fixture path — swap
  behind the same interface for the real model in T3.6.
- Web Worker quality gate (variance of Laplacian) on the frontend.
- POC banner const in the wire format itself, not just UI copy.

When you reach a milestone above, the code path it plugs into is
already there — you only need to fill in data, weights, decisions,
or compliance artefacts.
