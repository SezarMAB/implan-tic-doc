# Implant Recognition — Sample MVP Plan (Web App + Self-Hosted Vision AI, UK-aware)

*Companion to the Architecture & Delivery Plan. Scope here = the smallest buildable prototype that proves the vision pipeline end-to-end while staying on a UK-compliant trajectory.*

> **MVP client decision:** the MVP uses a **web app**, not native/Flutter. Rationale: zero distribution friction for SME/clinician review, instant access revocation (a research-governance benefit), a tighter UK/EU data-residency story (browser → your server only), and the fact that the MVP's primary input is an uploaded exported X-ray file rather than a live camera capture. Native (Flutter) remains a valid **production** option — see Part D of the main architecture doc — and this decision does not preclude it.

---

## 1. Posture during the MVP (read first)

The MVP is built and tested as a **non-diagnostic research / internal evaluation tool**. It must not be marketed or used for real clinical decisions until conformity assessment is done. This is what keeps the prototype legal to build in the UK while the medical-device work runs in parallel.

Concretely, for the whole MVP:

- Every screen carries a visible "Research use only — not for clinical decisions" banner (this is a different, stronger statement than the production "decision support" notice).
- No identifiable patient data. Use public datasets and/or fully anonymised, consented research images. Strip DICOM PHI at ingest.
- Data stays in a UK/EU region you control. No third-party cloud vision API.
- Keep a lab notebook from day one: dataset versions, model versions, eval results. This *is* the start of your GMLP/PCCP evidence — cheap now, expensive to reconstruct later.

---

## 2. MVP scope (deliberately tiny)

| In | Out |
|---|---|
| 5 implant systems, 3 manufacturers | Full market coverage |
| Panoramic + periapical, PNG/JPG | DICOM upload, CBCT, intraoral photos |
| Self-hosted backend inference | Client-side / in-browser inference |
| Detect → crop → classify → catalog lookup → templated explanation | Diameter/length measurement, generative text |
| Top-3 + calibrated confidence + explicit "unknown" | Single definitive answer |
| Clinician/SME marks correct/wrong (research labelling) | Multi-tenant clinic admin, billing |

Pick the 5 systems by what you can get clean, ground-truthed images for — not by market share.

---

## 3. Vision AI stack for the MVP

- **Detector:** Ultralytics YOLO11n/s — finds and crops implant fixtures.
- **Classifier:** a `timm` EfficientNetV2-S (ConvNeXt-Tiny as the alternative) trained on the cropped fixtures.
- **Calibration:** temperature scaling fitted on a held-out set; the calibrated probability drives the unknown gate.
- **Pipeline glue / preprocessing:** MONAI transforms for reproducible, documented image handling.
- **Serving:** FastAPI in a container on a UK/EU VM/cluster you control.
- **Lineage:** MLflow — every model run records its dataset version and metrics. Non-negotiable, even for the MVP.

All weights are yours, frozen per release, and reproducible. That property is the entire point.

---

## 4. Lean MVP architecture

```mermaid
flowchart LR
    subgraph App["Web App (research build, browser)"]
        CAP["Capture / Upload (file or webcam)"] --> QG["In-browser quality gate"]
        QG --> RES["Result screen + research banner"]
    end
    QG -->|"HTTPS"| API["FastAPI (self-hosted, UK/EU)"]
    API --> YOLO["YOLO11 detector"]
    YOLO --> CLS["EfficientNetV2 classifier"]
    CLS --> CAL["Calibration + unknown gate"]
    CAL --> CAT["Catalog lookup (Postgres)"]
    CAT --> TPL["Deterministic explanation template"]
    TPL --> API
    API --> LOG[("Audit + research-label log")]
    API --> RES
```

No model registry UI, no active-learning service yet — those are post-MVP. But the **audit/label log exists from line one**, because it is both the research evidence and the future training data.

---

## 5. Build plan (indicative, ~10–12 weeks, small team)

| Week | Workstream | Output |
|---|---|---|
| 1 | Setup + governance | Repo, CI, dataset-governance note, intended-use draft, "research only" decision recorded |
| 2–3 | Data | Collect/clean public + consented images for 5 systems; split train/val/test; version in MLflow |
| 3–5 | Detector | Train YOLO11 to find fixtures; eval recall; export ONNX; freeze v0 |
| 4–6 | Classifier | Train EfficientNetV2 on crops; temperature-scale; record **top-1 and top-3** + confusion matrix |
| 6–8 | Backend | FastAPI `/analyze` + `/feedback`; unknown gate; Postgres catalog (5 systems); template engine; audit log |
| 7–10 | Web app | Upload/webcam capture, in-browser quality gate, API client, result screen, research banner, feedback control, history |
| 10–11 | Integration + eval | End-to-end run on the held-out test set; latency check; SME review session |
| 11–12 | Wrap | Eval report, model/dataset lineage frozen, gap list against MHRA expectations |

Detector, classifier, backend and app overlap once the API contract (§7) is frozen in week 3.

---

## 6. Web app implementation specifics

- **Stack:** React + TypeScript, Vite, Tailwind for speed; **TanStack Query** for server state (handles the async `/analyze` call, retries, caching); a thin typed API client generated from the §7 contract. Keep it a single-page app served from your UK/EU infra (ideally the same origin as the API to keep the data flow and CORS story trivial).
- **Capture / upload:** primary path is a file input — `<input type="file" accept="image/png,image/jpeg">` (drag-and-drop too) for exported X-rays. Optional live capture via `navigator.mediaDevices.getUserMedia` for the fallback photo-of-screen case, with a hard quality warning. A simple crop/confirm step (e.g. a canvas cropper) so the user confirms the region.
- **In-browser quality gate (the highest-value client work):** runs before any upload, off the main thread in a **Web Worker** —
  - resolution / dimension minimum (read off the decoded image / canvas);
  - blur via variance-of-Laplacian computed on a `<canvas>` (or WASM/OpenCV.js);
  - a tiny "is this plausibly a radiograph?" classifier via **`onnxruntime-web`** (WASM) to reject selfies, documents, intraoral photos;
  - photo-of-a-screen / glare heuristic → hard warning.
- **Inference behind an interface:** a single `InferenceSource` abstraction with only `RemoteInferenceSource` for the MVP; an in-browser WASM/ONNX `OnDeviceInferenceSource` is a future drop-in (no UI rewrite). Same separation principle as the native plan, just a TS interface instead of a Dart one.
- **Auth & access control:** session or short-lived JWT; the app is access-listed (research participants only) so access can be revoked instantly — log this centrally.
- **Result screen rules:** show the actual crop; ranked top-3 with confidence bars; matched catalog refs; the **research-only banner**; a prominent Correct / Wrong / Correct-it control. If "unknown," say so plainly and tell the user how to get a better image — never show a low-confidence guess as an answer.
- **Resilience:** typed failures (network, server, quality-rejected, no-implant, low-confidence) each map to a specific UI state; if a submission fails, keep the result/correction in local state and retry — never silently drop a correction.
- **Optional later:** wrap as a PWA if an installable/offline-ish experience is wanted, without changing the architecture.

Key libraries: `react`, `typescript`, `vite`, `@tanstack/react-query`, `tailwindcss`, `onnxruntime-web` (quality model), a canvas cropper (e.g. `react-easy-crop`), `zod` (validate API responses against the §7 schema).

---

## 7. API contract (freeze this in week 3)

**`POST /analyze`** — multipart image + auth → JSON:

```json
{
  "status": "ok",
  "image_quality": "acceptable",
  "research_only": true,
  "implants": [
    {
      "box": [120, 340, 210, 520],
      "crop_url": "…",
      "predictions": [
        {"manufacturer": "Osstem",   "system": "TSIII",      "connection": "internal hex", "confidence": 0.72},
        {"manufacturer": "Dentium",  "system": "Implantium", "connection": "internal hex", "confidence": 0.18},
        {"manufacturer": "Straumann","system": "BLT",        "connection": "conical",      "confidence": 0.06}
      ],
      "decision": "review_required",
      "catalog": {"look_alikes": ["Dentium Implantium"], "component_refs": ["…"], "catalog_url": "…"},
      "explanation": "Closest match: Osstem TSIII (moderate confidence). Connection family: internal hex. Research use only — verify against records.",
      "warning": "Research use only. Not for clinical decisions."
    }
  ],
  "model_versions": {"detector": "yolo11-v0", "classifier": "effnetv2-v0"}
}
```

**`POST /feedback`** — `{ case_id, implant_index, verdict: "correct|wrong|corrected", corrected_label? }` → append-only log, becomes future training data with provenance.

---

## 8. Evaluation gates (the MVP only "passes" if these are met)

- Detector recall on held-out test set ≥ agreed threshold (missing a fixture is worse than a spare box).
- Classifier **top-3 accuracy** reported as the headline metric, with top-1 and a confusion matrix.
- Calibration check: confidence is meaningful (reliability diagram), and the unknown gate fires on genuinely ambiguous crops.
- Every reported number is tied to a frozen dataset version and model version in MLflow.
- An SME (you) reviews a sample of outputs and signs off that behaviour is sane and the "unknown" path is honest.

State results as "narrows to a top-3 shortlist with X% top-3 on N systems," never as "identifies implants."

---

## 9. UK compliance-readiness checklist (start now, even though MVP is research-only)

These are cheap during the MVP and become the backbone of the medical-device file later:

- [ ] **Intended purpose statement** drafted (what it does, for whom, on what images, what it does *not* do).
- [ ] Provisional **classification** assessment (likely SaMD/AIaMD; expect medium risk — confirm against current MHRA software flowchart, which is changing in 2026).
- [ ] **ISO 14971 risk file** opened (top risks: wrong system → wrong component; false confidence; non-radiograph input).
- [ ] **ISO 13485 QMS** skeleton (document control, design history, change control) — even a lightweight version.
- [ ] **GMLP** practices followed and recorded (data quality, train/test independence, performance monitoring).
- [ ] **PCCP** outline: how models will be retrained, validated, and version-controlled before any change ships.
- [ ] **UK GDPR / Data Protection Act 2018**: lawful basis, DPIA, special-category-data handling, UK/EU residency, anonymisation at ingest.
- [ ] **Post-market surveillance** plan stub (UK PMS requirements apply to devices; design the feedback log to support it).
- [ ] Decision recorded to consider the **MHRA AI Airlock** sandbox for the regulated phase.
- [ ] Clear written line in all materials: prototype performance ≠ clinical validation.

---

## 10. What the MVP explicitly does not do

It does not diagnose, does not claim clinical validity, does not measure dimensions, does not use any generative model, does not ship patient data off your infrastructure, and does not run inference in the browser (all inference is server-side on your controlled infra). Each of those is a deliberate, recorded scope decision — and each is a later phase, not a gap.
