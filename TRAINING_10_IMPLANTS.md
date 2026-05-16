# Training the pipeline on **10 real implant systems**

> Concrete "what does it take" for scaling from the POC's 5 stub classes
> to **10 real, system-labelled** implant classes. Companion to
> `NEXT_STEPS.md` (manual playbook) and `DATASETS_AND_TRAINING.md`
> (full how-to). All figures are estimates from the literature
> (Sukegawa 2020, Lee 2022, Park 2023) and from current GPU rental
> prices; treat them as planning numbers, not commitments.

---

## 1. Data — the long pole

### 1.1 Image volume

| Need | Target volume | Source |
|---|---|---|
| Minimum per class (early-stage internal model) | ~ 200–300 images | Real clinic radiographs, system-labelled |
| Publishable per class | ~ 500–1 000 images | Same, multi-clinic for distribution diversity |
| Robust top-3 + calibrated per class | ~ 1 000–1 500 images | Same |
| **Total (10 classes, publishable)** | **~ 5 000–10 000 labelled images** | — |
| Held-out test set (untouched) | ~ 10 % of total = ~ 500–1 000 images | Same |

### 1.2 Why 200-1500 per class

- Literature: Sukegawa 2020 (5 systems, ~ 500 imgs/class, top-1 ≈ 0.90).
- 10 classes → more inter-class look-alikes (multiple "internal hex"
  systems blur together) → you need more samples per class than the
  5-class case to keep top-1 stable.
- Class imbalance is the silent killer — at least 200 / class is a
  hard floor for any class you ship.

### 1.3 Image characteristics that matter

- Modality consistency: pick *one* of intraoral periapical, panoramic,
  CBCT axial — don't mix without a domain adapter.
- Manufacturer mix: all 10 systems present in **every** train / val /
  test split.
- Acquisition diversity: at least 3 different clinics / scanner models
  to avoid device bias.
- Time spread: at least 12 months across the cohort to avoid
  temporal-drift overfitting.

### 1.4 Where the data comes from (UK)

- **NHS partner clinics** (teaching hospitals or large private
  groups) under an HRA-approved retrospective study. See
  `NEXT_STEPS.md` §3.1.
- **Public datasets** (Tufts, DENTEX) are useless for *system*
  classification — they have no system labels. They are still useful
  for **detector** pre-training.
- **No** scraping of manufacturer literature (licensing + bias).

### 1.5 Wall-clock for data sourcing

| Step | UK NHS realistic wall-clock |
|---|---|
| Identify clinic partner + initial conversation | 2–4 weeks |
| Sign DPA + sketch protocol | 2–4 weeks |
| REC / HRA / CAG approval | 8–16 weeks |
| ICO DPIA | parallel, 2–3 weeks |
| Receive de-identified images | 2–4 weeks after approvals |
| **Total wall-clock to first image** | **4–7 months** |

This is the long pole. Start day one.

---

## 2. Annotation

### 2.1 Volume of work

- 10 000 images × ~ 25 sec per image (experienced annotator drawing
  one bounding box + selecting one of 10 classes) ≈ **70 hours** of
  pure annotation.
- 20 % two-reader QA: + 14 hours of the second annotator.
- Adjudication on ~ 5–10 % disagreements: + ~ 8 hours of a senior
  clinician.
- **Total: ~ 90–100 person-hours.**

### 2.2 Who does it

- Two annotators with dental clinical training. They must agree on a
  written annotation protocol *before* any labelling starts.
- One senior clinician (consultant prosthodontist or
  oral-and-maxillofacial radiologist) for adjudication.
- Track inter-rater Cohen κ per batch.

### 2.3 Tooling

- Self-host CVAT — free, audit-trail-capable. `docker compose up -d`
  out of `https://github.com/cvat-ai/cvat`.
- Avoid Roboflow / cloud SaaS that uploads PHI to a third party
  unless their DPA + UK-region commitment is in writing.

### 2.4 Cost ballpark

- In-house (clinician time): 100 h × £40–80 / h = **£4 k – £8 k**.
- Paid marketplace (V7 Darwin / RedBrick / Encord) with
  dental-specialist tier: ~ £0.20–0.40 per bbox + class →
  10 000 images × £0.30 = **~ £3 k** (cheaper, slower turnaround,
  needs your protocol).

---

## 3. Compute

### 3.1 Single training run

| Stage | Model | Approx config | GPU | Wall-clock |
|---|---|---|---|---|
| Detector | YOLO11s | 10 k imgs, 640 px, 100 epochs, batch 16 | 1× A10 / RTX 4090 | 6–10 h |
| Classifier | EfficientNetV2-S | ~ 50 k crops (5 per implant×10 augments), 40 epochs, batch 64 | 1× A10 / T4 | 4–8 h |
| Calibration | Temperature scaling | val NLL via LBFGS | CPU | < 1 min |
| Eval pass | both | top-1 / top-3 / confusion / ECE | 1× T4 | 5–10 min |
| **One full pass** | | | | **~ 10–18 GPU-h** |

### 3.2 Iteration budget

You will retrain ~ 5–10 times before you have a model worth showing:
hyperparameter sweep (lr / weight decay / image size), augmentation
tuning, label-noise cleanup, class-imbalance handling.

**Plan for 60–180 GPU-h** end-to-end for 10 classes.

### 3.3 Money

Spot / on-demand rates (mid-2026):

| Provider | Instance | $/h (spot/on-demand) | 100 h cost |
|---|---|---|---|
| AWS eu-west-2 | g5.xlarge (A10G, 24 GB) | ~ $0.40 / $1.00 | $40 / $100 |
| GCP europe-west2 | n1 + T4 | ~ $0.30 / $0.65 | $30 / $65 |
| Lambda Labs (London / Frankfurt) | A10 (24 GB) | ~ $0.75 (on-demand) | ~ $75 |
| Paperspace gradient (EU) | A4000 | ~ $0.51 | ~ $51 |
| Local consumer GPU (RTX 4090, owned) | — | electricity + amortise | — |

**Realistic GPU bill for 10 classes: £50 – £200 (rented) or zero
recurring cost on a single owned RTX 4090.**

### 3.4 RAM / storage

- ~ 50 GB for the dataset + crops + intermediate artifacts.
- 32 GB system RAM is comfortable; 16 GB is workable.

---

## 4. Code & config changes (minutes, not days)

The POC was deliberately written so the 5→10 jump is *configuration*,
not refactor. The agent already verified this matrix:

| Where | What changes |
|---|---|
| `ml/fixtures/manifest.py::CLASSES` | Replace the 5 stub tuples with 10 real `(id, manufacturer, system, connection)` tuples. **No contract change.** |
| `make seed` | Re-run — the seed iterates `CLASSES` automatically; catalog tables get 10 systems + 10 × 2 = 20 component refs + auto-grouped look-alike clusters by `connection`. |
| `ml/fixtures/render.py::_CLASS_VISUALS` | Add 5 new visual parameter entries (cosmetic, only used for synthetic fixtures). |
| Training code: `train_classifier.py` | Change `NUM_CLASSES = 5` → `10`. |
| `backend/app/inference/real.py` | `len(self.classes)` already drives both `num_classes` for the classifier and the prediction ranking. No change. |
| `shared/contract/openapi.yaml` | **No change.** Manufacturer / system are opaque strings on the wire; top-3 cardinality stays exactly 3 regardless of total class count. |
| Backend test fixtures | Two assertions (`len(classes)==5`, `stub_a..e` literal) need to be relaxed to `len(CLASSES)`. ~ 5 lines. |
| Frontend | Nothing. The UI renders whatever the contract sends. |

**Estimated edit time once you have the 10 class names: under 30 min.**
The agent can do this on request.

---

## 5. Threshold tuning (10 classes ≠ 5 classes)

- **Confidence threshold** (currently 0.60) — at 10 classes the prior
  is 0.10 vs 0.20, so a confident top-1 needs to clear a smaller
  baseline. **Likely drop to 0.50** after calibration; tune on the
  reliability diagram from §3 eval.
- **Margin threshold** (currently 0.10) — the look-alike risk grows
  with class count. **Likely raise to 0.12–0.15** so more borderline
  cases land in `review_required` rather than `confident`.
- These are clinical-judgement calls (T3.10). Both live in
  `backend/app/config.py::confidence_threshold` /
  `margin_threshold` — change via env, no code edit needed.

---

## 6. Clinical / regulatory deltas at 10 classes

(All inherited from `NEXT_STEPS.md` §4 — listing the ones that *grow*
with class count.)

- Two-reader clinical evaluation of model output on the held-out set
  scales linearly: 10 classes × 100 confusable cases = 1 000 review
  events; budget ~ 25 h of consultant time.
- Failure-mode taxonomy must enumerate all 10 × 9 / 2 = 45 confusion
  pairs; expect ~ 8 hours of analysis after eval.
- Look-alike cluster definitions in `lookalike_clusters` need a
  clinician walk-through — auto-grouping by `connection` is a
  starting point, not the final word.

---

## 7. Realistic timeline (10 real classes, from today)

| Month | Work |
|---|---|
| 1 | Pick 10 systems, write intended-use, start clinic outreach, prepare REC/HRA/DPIA forms |
| 2 | Submit forms, set up CVAT, start annotating any public images you have for detector pre-training |
| 3 | Approval received, first DICOM batch arrives, de-id pipeline running |
| 4 | Annotation in progress, two-reader QA, Cohen κ logged |
| 5 | Annotation complete; first end-to-end real training run; eval is rough |
| 6 | Iterate: augmentation tuning, class imbalance handling, calibration |
| 7 | Held-out test pass, clinical sign-off, threshold finalisation |
| 8 | Production-ready model + audit pack |

**Total: ~ 8 months wall-clock**, dominated by months 1–3 (regulatory)
and months 4–5 (annotation).

---

## 8. Cost & effort summary

| Bucket | Estimate (10 classes) |
|---|---|
| Regulatory + clinic onboarding | 80–120 person-hours of you / consultant |
| Annotation | 90–100 clinician-hours (~ £3–8 k in-house, ~ £3 k paid) |
| Compute (rented) | £50 – £200 over the iteration cycle |
| Compute (owned RTX 4090) | one-time hardware + electricity |
| Code changes | ~ 30 min once class names are picked |
| Training iteration | 2–3 weeks elapsed |
| Clinical evaluation + sign-off | 25–40 consultant-hours |
| **Cash budget for the model** | **~ £6 k – £15 k** (excluding your time) |
| **Wall-clock** | **~ 8 months** |

The thing that doesn't fit in any cost line: trust. The model is only
as useful as the regulatory + clinical evidence pack you build around
it (`NEXT_STEPS.md` §4.6, MHRA SaMD guidance).

---

## 9. What the agent can do for you right now

- Edit `ml/fixtures/manifest.py::CLASSES` to your 10 systems.
- Re-seed the catalog DB.
- Relax the test fixtures' "5-class" assumption.
- Add `_CLASS_VISUALS` entries so the synthetic fixtures render 10
  visually-distinct shapes (useful for the synthetic-only smoke test).
- Write `ml/training/train_detector.py`, `train_classifier.py`,
  `calibrate.py`, `eval_report.py`, `export_yolo.py` + a `make
  train` target.
- Write `backend/app/inference/real.py` + the flag wiring.

Say the word with the 10 class names and the agent will land the
config changes in one commit.

---

## 10. What the agent cannot do

- Pick the 10 systems.
- Sign the DPA.
- Stand on the HRA / REC committee.
- Annotate radiographs.
- Validate clinical accuracy.
- Take the regulatory risk.

These are exactly the items in `Implant-ID-Manual-Tasks.md` Tracks
1, 3, and 4 — the human-only spine of the project.
