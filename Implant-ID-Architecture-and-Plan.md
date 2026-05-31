# Dental Implant Recognition System — Architecture & Delivery Plan

*Prepared from three perspectives: Senior Dental Clinician · Systems Requirements Analyst & Architect · Senior Flutter/AI Developer*

---

## 0. Executive Summary

We are building a clinical **decision-support** tool that helps a clinician identify the manufacturer and system of a dental implant from a radiograph, then surfaces matching catalog/component data so the right prosthetic and retrieval parts can be ordered.

The single most important design decision, which everything else follows from: **this is a computer-vision system.** Identification is performed entirely by vision models (detection + classification) calibrated against a curated implant catalog. The clinician-facing explanation is produced by a **deterministic, template-driven generator** that only renders the structured vision + catalog output into readable text — it never infers, never names a brand on its own, and has no generative free text. There is no language-model component in the identification or explanation path, which removes the entire class of hallucination risk at the source.

The product is realistic as a **scoped prototype** (5–10 implant systems, backend inference, top-3 + "unknown"). It is a multi-year, regulated effort to become a **clinically trusted** product, and the bottleneck is data and validation, not code.

---

## Part A — Clinical Foundation (Clinician's View)

### A.1 Why this problem exists

A patient presents with a failing or failed implant restoration — a fractured abutment, loose screw, peri-implantitis needing component replacement, or a prosthetic that must be remade. To order the correct screw, abutment, or healing component you must know the **exact implant system and connection geometry**. In practice this information is frequently unavailable: the patient changed dentists, the original clinic closed, records were lost, treatment was done abroad, or the patient simply does not know. Today the clinician guesses from radiographs, consults colleagues, or uses paid identification services. This is the gap.

### A.2 What "identifying an implant" actually means clinically

There is a hierarchy, and the product must respect it because each level carries different risk:

1. **Manufacturer** (e.g., Straumann, Nobel Biocare, Osstem, Dentsply Sirona/Astra, Dentium) — easiest, highest achievable accuracy.
2. **Implant system / line** (e.g., Straumann BLT, Osstem TSIII, Astra OsseoSpeed) — harder; many systems look alike radiographically.
3. **Connection type / platform** (internal hex, conical/Morse, external hex; platform diameter) — this is what actually determines which prosthetic part fits.
4. **Diameter and length** — generally **not** reliably recoverable from a 2D radiograph without calibration; should be presented as a *range from the catalog*, never as a measured fact.

The clinically useful target is **manufacturer + system + connection family**, expressed as a ranked shortlist, not a single answer.

### A.3 Radiographic features the model is really learning

The discriminative signal lives in: thread pitch and profile, apex geometry (flat, rounded, tapered, cutting flutes), collar/neck design, the radiopaque shape of the internal connection chamber, and presence of platform switching. Periapical films show these best; panoramic (OPG) films are lower resolution and geometrically distorted; CBCT is rich but rarely the upload format. **Clinical implication for requirements:** the system must treat periapical and panoramic differently, and must reject ordinary intraoral photographs outright — the fixture is submerged in bone and invisible on a clinical photo.

### A.4 Realistic accuracy expectations (set stakeholder expectations now)

The strongest published benchmark trained on ~156,965 radiographs across ~10 manufacturers / 27 systems and reported roughly **88% accuracy, ~86% precision, ~82% recall, ~84% F1** — and the authors still flagged that clinical feasibility needs further validation. A prototype trained on ~1,700 public images will perform far below this and only on a handful of classes. State this explicitly in every stakeholder conversation: *near-100% is not on the table; the value is narrowing the field plus catalog linkage plus a mandatory human check.*

### A.5 Non-negotiable clinical safety rules

These become hard system requirements, not nice-to-haves:

- The output is **decision support**. A licensed clinician must confirm before any component is ordered or any clinical action taken. Every result screen carries this and it is logged.
- An **"insufficient confidence / unknown"** path is mandatory. A system that always guesses is clinically dangerous.
- Never present a single definitive brand. Always top-3 with calibrated confidence.
- Never infer or state diameter/length as measured truth from an uncalibrated 2D image.
- The clinician's correction is captured as an authoritative label and feeds retraining (closed loop with provenance).

### A.6 Regulatory reality (EU/Germany)

If the software is intended to inform a clinical decision (which implant component to use), it is very likely **medical device software under EU MDR**, plausibly **Class IIa**. MDCG 2019-11 (rev. 1, June 2025) governs qualification/classification. Dental radiographs are **health data** — special-category personal data under GDPR. The compliant path therefore requires: defined intended use, clinical evaluation, risk management (ISO 14971), quality system (ISO 13485), GDPR legal basis + DPIA, EU-region data residency, and a Notified Body conformity route before any diagnostic marketing claim. The prototype can be built and tested as a **non-diagnostic research/internal tool**; the marketed product cannot.

---

## Part B — System Requirements (Analyst's View)

### B.1 MVP scope boundary (explicit in/out)

| In scope (MVP) | Out of scope (MVP) |
|---|---|
| 5–10 implant systems, ~3–5 manufacturers | Full market coverage (hundreds of systems) |
| Panoramic + periapical X-ray upload (PNG/JPG, DICOM later) | CBCT volumes, intraoral photos as primary input |
| Backend (cloud) inference | On-device inference |
| Detection → crop → classify → catalog match → explain | Automatic diameter/length measurement |
| Top-3 + confidence + "unknown" | Single definitive diagnosis |
| Clinician feedback capture | Multi-tenant clinic admin, billing |

### B.2 Functional requirements

- **FR-1** Capture or upload a radiograph (camera, gallery, file).
- **FR-2** On-device image-quality gate (blur, resolution, is-this-an-X-ray, glare/photo-of-screen detection) before upload.
- **FR-3** Detect and bound implant fixtures in the image; crop each.
- **FR-4** Classify each cropped fixture → ranked manufacturer/system list with calibrated confidence.
- **FR-5** Apply an "unknown / low-confidence" threshold and surface it honestly.
- **FR-6** Match top predictions to the reference catalog (system, connection family, component references, look-alike warnings).
- **FR-7** Generate a plain-language explanation by a deterministic template/rule engine bound strictly to FR-4 + FR-6 structured outputs (no generative text).
- **FR-8** Present result: crop, ranked candidates, confidence, catalog links, mandatory safety notice.
- **FR-9** Clinician marks each result correct / wrong / corrected; this is stored as a labeled training signal with audit metadata.
- **FR-10** Case history per user with anonymized images.

### B.3 Non-functional requirements

| Attribute | Target (MVP) | Notes |
|---|---|---|
| End-to-end latency | < 5 s typical, < 10 s p95 | Detection + classification + catalog + explanation render |
| Detection recall | High (miss-a-fixture is worse than a false box) | Tunable threshold |
| Classification | Track top-1 and **top-3** accuracy separately | Top-3 is the product metric |
| Availability | 99% MVP / 99.9% production | Stateless API behind load balancer |
| Data residency | EU region only | GDPR / health data |
| Security | Encryption in transit + at rest, RBAC, audit log | Health data baseline |
| Auditability | Every prediction + clinician action logged immutably | Needed for MDR + model improvement |
| Explainability | Confidence + which features/catalog drove the result | Clinician trust |

### B.4 Data strategy (the actual hard problem)

Public datasets (e.g., the ~1,736-image King Saud Roboflow set; the ~116-patient Kaggle panoramic set) are sufficient for **demo and prototype only**. Clinical grade requires scale comparable to the academic benchmarks (the ~156,965-image Korean multi-center corpus; the ~9,767 cropped-implant Kagawa set for system classification). Therefore the data plan is itself a workstream:

1. **Bootstrap** on public/Roboflow data for the detector and a few-class classifier.
2. **Curate** a private, labeled corpus: partner clinics, ground-truthed by known patient records (the only reliable label source), multi-device, multi-clinic, including imperfect images (overexposure, cut-off apex, foreign bodies, misalignment).
3. **Closed loop:** clinician corrections (FR-9) become labeled data with provenance.
4. **Governance:** anonymization at ingest, consent/legal basis, label QA by clinicians, versioned datasets tied to model versions.

### B.5 Compliance requirements (carry from day one)

GDPR legal basis + consent flow; DPIA; Data Processing Agreement with cloud provider; EU-region storage; image anonymization (strip DICOM PHI, no faces); RBAC; immutable audit logs; documented intended use and a not-for-diagnosis disclaimer until MDR conformity; ISO 14971 risk file and ISO 13485 QMS opened before any clinical claim.

---

## Part C — System Architecture (Architect's View)

### C.1 High-level architecture

```mermaid
flowchart TB
    subgraph Client["Flutter Mobile App"]
        A["Capture / Upload"] --> B["On-device Quality Gate"]
        B --> C["Auth"]
        C --> D["Result / History UI"]
    end

    C -->|"HTTPS + JWT"| GW["API Gateway<br/>TLS · rate-limit · auth"]
    GW --> API["FastAPI Inference API<br/>/analyze · /feedback<br/>orchestration + unknown gate"]

    API --> DET["Detector<br/>YOLO11 / RT-DETR<br/>find + crop fixtures"]
    DET --> CLS["Classifier<br/>EfficientNet / ConvNeXt / ViT<br/>calibrated top-k"]
    CLS --> CAT["Catalog / RAG<br/>PostgreSQL + pgvector<br/>systems · parts · look-alikes"]
    CAT --> EXP["Explanation Generator<br/>deterministic template engine<br/>renders vision + catalog output only"]
    EXP --> API
    API -->|"response"| D

    API --> PG[("PostgreSQL<br/>cases · metadata · audit")]
    API --> OBJ[("S3 / MinIO<br/>anonymized images")]
    API -.-> FB["Feedback / Active-Learning"]
    API -.-> REG["Model Registry"]
    FB -.->|"retrain"| CLS

    classDef store fill:#eef,stroke:#557,color:#223;
    class PG,OBJ store;
```

### C.2 Component responsibilities

- **API Gateway** — TLS termination, JWT auth, rate limiting, request size limits.
- **Inference API (FastAPI)** — orchestrates the pipeline, enforces the confidence/unknown policy, assembles the response, writes the audit record. Stateless and horizontally scalable.
- **Detector** — object detection (YOLO11 / RT-DETR / RF-DETR) returning fixture bounding boxes; crops are passed downstream. "Where is the implant?"
- **Classifier** — image classifier (EfficientNetV2 / ConvNeXt / Swin / ViT; ResNet50 baseline) on each crop → logits → **temperature-scaled calibrated probabilities** → top-k. "Which system?"
- **Confidence/Unknown gate** — if top-1 below threshold or margin between top-1/top-2 too small → return "unknown / get clearer image". This is a first-class architectural component, not an `if` buried in code.
- **Catalog / RAG store** — PostgreSQL + pgvector. Holds curated system attributes, connection families, component reference numbers, catalog page links, and explicit look-alike clusters. Predictions are joined to this for actionable output.
- **Explanation generator** — a deterministic template/rule engine. It receives *only* the structured classifier output and retrieved catalog rows and renders them into fixed, reviewed sentence templates (e.g., "Closest match: {system} ({confidence}). Connection family: {family}. Verify before ordering."). No generative model, no free text, nothing it can invent — every word is traceable to a structured field.
- **Storage** — Postgres for cases/metadata/audit; S3/MinIO for anonymized image blobs (EU region).
- **Model Registry** — versioned detector/classifier artifacts (e.g., MLflow), each tied to its training dataset version for traceability (MDR-relevant).
- **Feedback / Active-Learning** — ingests FR-9 corrections, queues hard/low-confidence cases for clinician labeling, builds the next dataset version.

### C.3 ML pipeline (request path)

```mermaid
sequenceDiagram
    participant U as Clinician (App)
    participant Q as On-device Quality Gate
    participant API as FastAPI
    participant D as Detector
    participant C as Classifier
    participant G as Unknown Gate
    participant DB as Catalog (pgvector)
    participant L as Explanation Engine
    participant AL as Audit Log

    U->>Q: capture / upload radiograph
    Q-->>U: reject if blurry / not an X-ray
    Q->>API: upload accepted image
    API->>API: server re-check + anonymize
    API->>D: detect fixtures
    D-->>API: bounding boxes + crops
    loop each crop
        API->>C: classify crop
        C-->>API: calibrated top-k
        API->>G: confidence + margin policy
        G-->>API: predictions OR "unknown"
        API->>DB: join top predictions
        DB-->>API: catalog refs + look-alikes
    end
    API->>L: model output + catalog rows only
    L-->>API: rendered explanation + caveats (templated)
    API->>AL: write prediction + model versions (append-only)
    API-->>U: ranked top-3 + confidence + catalog + safety notice
```

Two-stage (detect-then-classify) beats a single end-to-end model here: it isolates the easier "where" problem from the hard "which", lets each crop be judged independently when multiple implants are present, and makes failures interpretable.

### C.4 Security & compliance architecture

Anonymization runs at ingest (DICOM tag stripping, no identifiers persisted with the image). All data EU-region. Encryption in transit (TLS) and at rest. RBAC (clinician vs admin vs ML-ops). Append-only audit log capturing input hash, model versions, predictions, confidence, the displayed safety notice, and clinician action — this log is both a regulatory artifact and the spine of the improvement loop.

### C.5 Deployment

Containerized services (Docker) on an EU-region cloud; inference services autoscaled; GPU nodes for model serving, separated from the stateless API tier; managed Postgres; object storage with lifecycle + access policies; CI/CD with model-registry promotion gates (a model is promoted only with eval metrics + dataset lineage recorded).

---

## Part D — Flutter App Architecture (Senior Flutter/AI Developer's View)

### D.1 Pattern

Clean Architecture + feature-first folders, **Riverpod** for state (testable, compile-safe DI; BLoC is an acceptable alternative if the team prefers it), `dio` for networking with interceptors (auth, retry, logging), `freezed` + `json_serializable` for immutable models and safe parsing of the API contract.

### D.2 Project structure

```mermaid
mindmap
  root((lib))
    core
      env and theme
      network client
      errors and result type
    features
      auth
      capture
      quality gate
      analysis
      result
      history
      feedback
    shared
      widgets
      formatters
      constants
```

Each feature folder follows: `data` (DTOs, repository impl) → `domain` (entities, use-cases) → `presentation` (Riverpod providers, screens, widgets).

### D.3 The on-device quality gate (highest-value client component)

Do not ship a thin uploader. A bad image wastes a round trip and produces a confidently wrong answer. Before any upload, run locally:

- Resolution / dimension minimums.
- Blur estimate (variance-of-Laplacian via an isolate; `image` package or a small TFLite model).
- "Is this plausibly a radiograph?" — a tiny on-device classifier rejecting selfies, documents, and clinical intraoral photos.
- Photo-of-a-screen / glare heuristic → warn hard, allow only as explicit fallback.

This runs in a background isolate to keep the UI responsive.

### D.4 On-device vs cloud (sequencing)

Start **cloud-only**. Rationale: models change weekly early on; server-side updates need no app release; debugging and metrics are centralized; device fragmentation is deferred. **Later**, export the trained models (Ultralytics → ONNX / CoreML; LiteRT/TFLite for Android-focused builds) and run detection (and optionally classification) on-device for offline/low-latency use. Architect the `analysis` feature behind an interface (`InferenceSource`) with `RemoteInferenceSource` now and `OnDeviceInferenceSource` later — no UI rewrite when the swap happens.

### D.5 Key packages

`camera`, `image_picker`, `file_picker`, `image_cropper`, `dio`, `flutter_riverpod`, `freezed` / `json_serializable`, `flutter_secure_storage` (tokens), `image` (quality math), `isolate`/`compute`, `cached_network_image`; later `onnxruntime` / `tflite_flutter`. DICOM handled server-side initially.

### D.6 Result screen contract (clinical UX rules)

Show the **crop** the model actually judged; ranked top-3 with confidence bars; matched catalog references and connection family; an explicit, visually distinct **"Decision support only — verify before ordering"** notice; and a prominent **Correct / Wrong / Correct it** control. Never render a single brand as a headline answer. If "unknown," say so plainly and tell the clinician how to get a better image rather than showing a low-confidence guess as if it were an answer.

### D.7 Error & offline handling

Typed failures (network, server, quality-rejected, no-implant-detected, low-confidence) each map to a specific, actionable UI state. Offline: queue the case, retry on reconnect. Never silently drop a clinician's correction — persist locally and sync.

---

## Part E — Delivery Plan

| Phase | Goal | Key deliverables | Rough effort |
|---|---|---|---|
| **0. Foundations** | De-risk & set rails | Intended-use statement, scope freeze (systems list), GDPR/DPIA outline, data-governance plan, repo + CI/CD skeleton | 2–3 wks |
| **1. Data & model demo** | Prove the core | Detector trained on public data; few-class classifier on cropped fixtures; confidence calibration; offline eval (top-1 **and** top-3) | 4–6 wks |
| **2. Backend API** | Productize inference | FastAPI `/analyze` + `/feedback`; unknown-gate; catalog DB + pgvector; deterministic explanation templates; audit log; anonymization | 4–6 wks |
| **3. Flutter app** | Usable prototype | Auth, capture, on-device quality gate, analysis, result screen, history, feedback loop | 5–7 wks |
| **4. Closed loop + private data** | Make it improve | Active-learning pipeline, clinician labeling workflow, partner-clinic data ingestion, dataset versioning ↔ model registry | ongoing |
| **5. On-device (optional)** | Offline/low-latency | Export to ONNX/CoreML/LiteRT, `OnDeviceInferenceSource`, parity tests | 3–5 wks |
| **6. Regulatory track** | Path to clinical use | ISO 14971 risk file, ISO 13485 QMS, clinical evaluation, Notified Body engagement | parallel, long-running |

```mermaid
gantt
    title Indicative Roadmap (parallelized where possible)
    dateFormat YYYY-MM-DD
    axisFormat %b %y
    section Foundations
    Phase 0 Foundations         :p0, 2026-06-01, 21d
    section Core
    Phase 1 Data and Model Demo :p1, after p0, 42d
    Phase 2 Backend API         :p2, after p1, 42d
    section App
    Phase 3 Flutter App         :p3, after p1, 49d
    section Continuous
    Phase 4 Closed Loop plus Data    :p4, after p2, 120d
    Phase 5 On-device (optional)     :p5, after p3, 35d
    section Regulatory
    Phase 6 Regulatory Track    :crit, p6, 2026-07-01, 240d
```

**Suggested team:** 1 ML/CV engineer, 1 backend engineer, 1 senior Flutter developer, a clinical advisor (you/dental SME) part-time, plus regulatory/QA support from Phase 4. Phases 1–3 can partly parallelize once the API contract (Appendix) is frozen early.

**Phase gate to remember:** do not let "prototype works on 8 systems" be communicated to clinicians or investors as "clinically validated." That gap is the whole regulatory and data program above.

---

## Part F — Risk Register & Key Decisions

| Risk | Impact | Mitigation |
|---|---|---|
| Insufficient / biased data | Poor real-world accuracy | Scoped MVP + private multi-clinic data program + closed loop |
| No "unknown" path | Dangerous false confidence | Calibrated confidence + margin gate as first-class component |
| Users upload intraoral photos | Impossible task, garbage output | On-device gate rejects non-radiographs |
| Diameter/length over-claim | Wrong parts ordered | Present catalog *ranges* only, never measured values |
| Regulatory non-compliance (EU MDR/GDPR) | Cannot market; legal exposure | Non-diagnostic prototype now; MDR/QMS track in parallel |
| Look-alike systems confused | Plausible but wrong system | Explicit look-alike clusters in catalog + always top-3 |
| Model drift across clinics/devices | Accuracy decays in field | Audit log + monitoring + active-learning retraining cadence |

**Decisions locked:** pure computer-vision system; two-stage detect-then-classify; cloud-first inference; calibrated top-3 + mandatory unknown; deterministic template explanations (no generative text); EU-region everything; clinician-in-the-loop is a product invariant, not a setting.

---

## Appendix — Interface Contracts

**`POST /analyze`** → request: image (multipart) + auth. Response:

```json
{
  "status": "ok",
  "image_quality": "acceptable",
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
      "catalog": { "look_alikes": ["Dentium Implantium"], "component_refs": ["…"], "catalog_url": "…" },
      "explanation": "Most closely resembles Osstem TSIII based on thread pattern and fixture shape. Confidence is moderate, not definitive. Verify against patient records before ordering components.",
      "warning": "Decision support only. Not for diagnosis. A clinician must verify."
    }
  ],
  "model_versions": {"detector": "yolo11-v3", "classifier": "convnext-v2"}
}
```

**`POST /feedback`** → `{ case_id, implant_index, verdict: "correct|wrong|corrected", corrected_label?: {...} }` → appended to audit log, queued for active learning.

**Core data model (Postgres):** `cases`, `implant_predictions`, `catalog_systems`, `catalog_components`, `lookalike_clusters`, `feedback_events`, `model_versions`, `audit_log` (append-only) — every prediction row references the `model_versions` row that produced it for full lineage.

```mermaid
erDiagram
    CASES ||--o{ IMPLANT_PREDICTIONS : contains
    MODEL_VERSIONS ||--o{ IMPLANT_PREDICTIONS : produced_by
    IMPLANT_PREDICTIONS ||--o{ FEEDBACK_EVENTS : corrected_by
    CATALOG_SYSTEMS ||--o{ CATALOG_COMPONENTS : has
    CATALOG_SYSTEMS ||--o{ LOOKALIKE_CLUSTERS : grouped_in
    CASES ||--o{ AUDIT_LOG : logged_in

    CASES {
        uuid id
        uuid user_id
        string image_ref
        string quality_status
        timestamp created_at
    }
    IMPLANT_PREDICTIONS {
        uuid id
        uuid case_id
        json box
        json ranked_predictions
        string decision
        uuid model_version_id
    }
    CATALOG_SYSTEMS {
        uuid id
        string manufacturer
        string system
        string connection_family
        string catalog_url
    }
    CATALOG_COMPONENTS {
        uuid id
        uuid system_id
        string component_ref
        string type
    }
    LOOKALIKE_CLUSTERS {
        uuid id
        uuid system_id
        string cluster_key
    }
    FEEDBACK_EVENTS {
        uuid id
        uuid prediction_id
        string verdict
        json corrected_label
        timestamp created_at
    }
    MODEL_VERSIONS {
        uuid id
        string component
        string version
        string dataset_version
    }
    AUDIT_LOG {
        uuid id
        uuid case_id
        string action
        json snapshot
        timestamp created_at
    }
```
