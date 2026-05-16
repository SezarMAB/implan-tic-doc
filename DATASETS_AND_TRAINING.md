# Implantic — Datasets & Training (post-POC, manual track)

> Companion to `NEXT_STEPS.md`. This file is the **concrete how-to** for
> tasks **T3.8** (data) and **T3.9** (training) — what to download from
> where, how to annotate it, and the exact commands to train YOLO11 +
> EfficientNetV2 + calibration on top of the POC code.

---

## 0. The honest framing

There is **no public dataset labelled by implant *system*** (manufacturer
× model × connection family). Every paper in the literature uses
private clinic data they collected themselves (Sukegawa 2020, Lee 2022,
Park 2023). What public datasets exist are useful for **detector
pre-training only** — i.e. "find any implant in a radiograph" — and you
still have to source system-labelled data yourself for the classifier.

So the data path splits in two:

1. **Public radiograph datasets** → pre-train / sanity-check the
   YOLO11 detector. No clinical commitments, no DPA, free.
2. **Real clinic data with system labels** → only way to train the
   *classifier* meaningfully. Requires a DPA, DPIA, REC, CAG (for NHS
   data), annotation by clinicians, money, and months.

The POC stub already proves the *pipeline*. T3.x is about plugging
real weights into it.

---

## 1. Public radiograph datasets (free, no DPA)

### 1.1 Tufts Dental Database (TDD)

- Type: panoramic radiographs, ~ 1 000 images, masks for teeth.
- Use: implant-presence pre-training (detector recall warmup).
- URL: <https://tdd.ece.tufts.edu/>
- How to download:
  1. Fill the request form on the site with your institutional email.
  2. Sign the data-use agreement (research-only, non-commercial, no
     redistribution).
  3. Receive download links by email (usually < 24 h).
- License: research / non-commercial only.

### 1.2 DENTEX (MICCAI 2023 / TMI 2024 challenge)

- Type: panoramic radiographs, ~ 1 005 images, hierarchical annotations
  for quadrant / enumeration / disease. Some implants annotated.
- Use: detector pre-training; vocabulary alignment.
- URL: <https://dentex.grand-challenge.org/>
- How to download:
  1. Create an account on Grand Challenge.
  2. Join the DENTEX challenge page; accept the terms.
  3. Use the "Download data" link on the challenge page.
- Mirror / paper: <https://arxiv.org/abs/2305.19112>
- License: CC BY-NC 4.0 (non-commercial).

### 1.3 Children's Dental Panoramic Radiographs (Kaggle)

- Type: panoramic radiographs, paediatric. Useful as out-of-distribution
  augmentation only (paediatric mouths rarely have implants).
- URL: <https://www.kaggle.com/datasets/sotinder/children-dental-panoramic-radiographs>
- How to download:
  ```bash
  pip install kaggle              # one-off
  # put kaggle.json from https://www.kaggle.com/settings/account
  # into ~/.config/kaggle/kaggle.json (chmod 600)
  kaggle datasets download -d sotinder/children-dental-panoramic-radiographs
  ```
- License: CC0 per the Kaggle page (verify).

### 1.4 Periapical Radiographs — UFBA-UESC / others

- Type: periapical, smaller (~ 400 images).
- Use: classifier domain match (closer to dental-implant work than
  panoramics).
- Sources to search:
  - PhysioNet — <https://physionet.org/about/database/> (filter for
    dental imaging)
  - Zenodo — search `dental periapical radiograph dataset`:
    <https://zenodo.org/search?q=dental+radiograph>
  - GitHub — search `panoramic-radiograph-dataset`, license-filtered.
- Registration: most require ORCID + a brief use statement.

### 1.5 The Cancer Imaging Archive (TCIA) — head-and-neck CT

- Type: HN-CT volumes, some show implants. **Different modality** from
  intraoral / panoramic; do **not** mix into training without a domain
  adapter — useful only as negatives.
- URL: <https://www.cancerimagingarchive.net/collections/>
- Registration: free, NIH login.

### 1.6 ImageNet / Pre-trained backbones (no dental data, transfer source)

- timm carries ImageNet-pre-trained EfficientNetV2-S weights you fetch
  on first call.
- Ultralytics ships COCO-pre-trained YOLO11n / s / m weights on first
  call.
- Nothing to download manually — `timm.create_model(..., pretrained=True)`
  and `YOLO("yolo11s.pt")` pull them.

### 1.7 What to do with public datasets

For the **detector** (find an implant in a radiograph):

1. Pull TDD + DENTEX.
2. Re-label any image that contains an implant with a single bounding
   box `class=implant`. This is annotation T3.8.A — it's quick, one
   class, one rater.
3. Fine-tune YOLO11n on the unified label set (T3.9 recipe in §4).

For the **classifier** (which system): public datasets are useless —
they don't carry system labels. You need real clinic data (§2).

---

## 2. Real clinic data with system labels

The classifier needs ~ **200–500 images per class minimum** for early
work, **≥ 1 000 / class** to publish.

### 2.1 NHS / UK route

1. **Find clinics willing to share** — typically a teaching hospital
   restorative-dentistry department or one of the larger private chains.
2. **NHS HRA approval** — <https://www.hra.nhs.uk/approvals-amendments/>
   - For retrospective de-identified imaging research, you usually
     need:
     - REC favourable opinion (Research Ethics Committee).
     - HRA approval letter.
     - CAG support if section 251 applies (typically yes for PHI).
3. **Section 251** (Health Service Regulations 2002, Reg 5) —
   <https://www.hra.nhs.uk/about-us/committees-and-services/confidentiality-advisory-group/>
4. **ICO DPIA** — UK GDPR Art. 35.
   - Template: <https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/accountability-and-governance/guide-to-accountability-and-governance/data-protection-impact-assessments/>
5. **Data-sharing agreement** between you and each clinic.
6. **DICOM de-identification** — use one of:
   - DICOM PS3.15 Confidentiality Profile (the canonical spec).
   - `dicom-anonymizer` (Python): <https://github.com/KitwareMedical/dicom-anonymizer>
   - `pydicom` + Aryanto et al. 2015 tag list.
   - The `gdcm` toolkit: <http://gdcm.sourceforge.net/>

### 2.2 EU / other-jurisdiction route

- France: CNIL methodology MR-004 / MR-005.
- Germany: state-level Landesdatenschutzgesetze + §27 BDSG-neu.
- All require a DPIA equivalent + (often) ethics committee approval.

### 2.3 Paid annotation marketplaces (if you have data but no annotators)

- V7 Darwin — <https://www.v7labs.com/>
- RedBrick AI — <https://redbrickai.com/>
- Encord — <https://encord.com/>
- iMerit — <https://imerit.net/>
- Each charges per image or per bounding box; dental specialists are a
  premium tier. Ask for a sample annotation contract that locks the
  reviewer's clinical credentials.

### 2.4 Manufacturer literature is NOT a dataset

Manufacturer brochures / their AI-product training images are
copyrighted and almost always licensed to the manufacturer's AI partner
only. Scraping them is a non-starter — both legally and because the
distribution is biased (idealised radiographs).

---

## 3. Annotation pipeline

### 3.1 Tooling

| Tool | URL | Best for | Note |
|---|---|---|---|
| CVAT | <https://www.cvat.ai/> | Self-host, bounding box + keypoints + segmentation | Free open source; deploys via Docker |
| Label Studio | <https://labelstud.io/> | Self-host, classification + bbox + custom forms | Free open source; better for hierarchical labels |
| Roboflow | <https://roboflow.com/> | Cloud, fast iteration | Free tier; uploads stay on their cloud — DPA-incompatible for NHS data |
| MD.ai | <https://md.ai/> | DICOM-native, medical-imaging UX | Paid; HIPAA / GDPR clauses available |

### 3.2 Local CVAT in one command

```bash
git clone https://github.com/cvat-ai/cvat.git
cd cvat
docker compose up -d           # http://localhost:8080
# Create superuser, then upload the de-identified images and start labelling.
```

### 3.3 Annotation protocol (mandatory parts)

1. **Two-reader independent annotation** for ≥ 20 % of the set.
2. **Adjudication** by a third reader on disagreements.
3. **Inter-rater Cohen κ** logged with each batch.
4. **Provenance**: annotator ID + timestamp + tool version on every box
   (CVAT stores this natively).
5. **Hierarchical labels**: `manufacturer` → `system` → `connection`
   (matches the contract). Store as a JSON sidecar.

### 3.4 Export format

For the POC training scripts, export as YOLO format:

```
dataset_root/
├── images/
│   ├── train/  *.png|*.jpg
│   ├── val/
│   └── test/
└── labels/
    ├── train/  *.txt   (one box per line: "<class_idx> cx cy w h" normalised)
    ├── val/
    └── test/
data.yaml          # ultralytics dataset descriptor
classes.json       # human-readable mapping {id -> {manufacturer, system, connection}}
```

CVAT exports YOLO 1.1 format directly. Label Studio has a YOLO exporter
plugin.

---

## 4. Training recipes (T3.1 – T3.5)

> The POC ships the *interface* (`InferenceSource` in
> `backend/app/inference/`) and the stub. The scripts below are the
> manual T3.x track; you can put them under `ml/training/` once you
> have data.

### 4.1 Install the training extras

```bash
cd ml
source .venv/bin/activate
pip install -e ".[training]"
# pulls ultralytics, timm, monai, mlflow, torch, torchvision,
# scikit-learn, matplotlib, onnx (already declared in ml/pyproject.toml)
```

### 4.2 Start MLflow locally

```bash
mlflow server --backend-store-uri sqlite:///mlruns.db \
              --default-artifact-root ./mlartifacts \
              --port 5000
# UI: http://localhost:5000
export MLFLOW_TRACKING_URI=http://localhost:5000
```

### 4.3 Detector — YOLO11 (T3.1 + T3.2)

Dataset descriptor `ml/training/datasets/implants_det.yaml`:

```yaml
path: /home/.../dataset_root
train: images/train
val:   images/val
test:  images/test
names: { 0: implant }
```

Train via the CLI:

```bash
cd ml
yolo task=detect mode=train \
  model=yolo11s.pt \
  data=training/datasets/implants_det.yaml \
  imgsz=640 epochs=100 batch=16 patience=20 \
  device=0 \
  project=runs/detect name=yolo11s_implants \
  exist_ok=True
```

Track in MLflow:

```python
# ml/training/train_detector.py
import mlflow
from ultralytics import YOLO

with mlflow.start_run(run_name="yolo11s_implants"):
    mlflow.log_params({"model":"yolo11s","imgsz":640,"epochs":100,"batch":16})
    model = YOLO("yolo11s.pt")
    results = model.train(
        data="training/datasets/implants_det.yaml",
        imgsz=640, epochs=100, batch=16, patience=20, device=0,
        project="runs/detect", name="yolo11s_implants", exist_ok=True,
    )
    mlflow.log_metric("mAP50", results.results_dict["metrics/mAP50(B)"])
    mlflow.log_metric("mAP50-95", results.results_dict["metrics/mAP50-95(B)"])
    mlflow.log_metric("recall", results.results_dict["metrics/recall(B)"])
    mlflow.log_artifact("runs/detect/yolo11s_implants/weights/best.pt")
```

Export ONNX:

```bash
yolo export model=runs/detect/yolo11s_implants/weights/best.pt \
            format=onnx opset=17 dynamic=True simplify=True
```

### 4.4 Classifier — timm EfficientNetV2-S (T3.3)

Crop each detection at training time so the classifier sees implant-only
patches. Dataset layout:

```
crops_root/
├── train/<class_id>/*.png
├── val/<class_id>/*.png
└── test/<class_id>/*.png
```

`ml/training/train_classifier.py`:

```python
import mlflow, timm, torch
from timm.data import resolve_data_config, create_transform
from torch.utils.data import DataLoader
from torchvision.datasets import ImageFolder

NUM_CLASSES = 5  # five implant systems

with mlflow.start_run(run_name="effnetv2s_implants"):
    model = timm.create_model("tf_efficientnetv2_s",
                              pretrained=True, num_classes=NUM_CLASSES)
    cfg = resolve_data_config({}, model=model)
    tfm = create_transform(**cfg, is_training=True, color_jitter=0.15,
                           auto_augment="rand-m9-mstd0.5-inc1")
    tfm_val = create_transform(**cfg, is_training=False)

    train = ImageFolder("crops_root/train", transform=tfm)
    val_set = ImageFolder("crops_root/val", transform=tfm_val)
    dl_tr = DataLoader(train, batch_size=64, shuffle=True,  num_workers=4)
    dl_va = DataLoader(val_set, batch_size=64, shuffle=False, num_workers=4)

    dev = "cuda"
    model.to(dev)
    opt = torch.optim.AdamW(model.parameters(), lr=1e-4, weight_decay=1e-2)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=40)
    crit = torch.nn.CrossEntropyLoss(label_smoothing=0.05)

    mlflow.log_params({"model":"tf_efficientnetv2_s","epochs":40,
                       "batch":64,"lr":1e-4,"label_smoothing":0.05})

    for epoch in range(40):
        model.train()
        for x, y in dl_tr:
            x, y = x.to(dev), y.to(dev)
            opt.zero_grad()
            loss = crit(model(x), y)
            loss.backward(); opt.step()
        sched.step()

        # Validation pass — switch off training mode.
        model.train(False)
        correct = total = 0
        with torch.no_grad():
            for x, y in dl_va:
                x, y = x.to(dev), y.to(dev)
                pred = model(x).argmax(1)
                correct += (pred == y).sum().item(); total += y.numel()
        acc = correct/total
        mlflow.log_metric("val_top1", acc, step=epoch)

    torch.save(model.state_dict(), "effnetv2s_implants.pt")
    mlflow.log_artifact("effnetv2s_implants.pt")
```

### 4.5 Calibration — temperature scaling (T3.4)

```python
# ml/training/calibrate.py — Guo et al. 2017
import torch
import mlflow

def temperature_scale(model, val_loader, device):
    model.train(False)                       # inference mode
    logits_all, labels_all = [], []
    with torch.no_grad():
        for x, y in val_loader:
            logits_all.append(model(x.to(device)))
            labels_all.append(y.to(device))
    logits = torch.cat(logits_all); labels = torch.cat(labels_all)
    T = torch.nn.Parameter(torch.ones(1, device=device))
    opt = torch.optim.LBFGS([T], lr=0.01, max_iter=50)
    nll = torch.nn.CrossEntropyLoss()
    def closure():
        opt.zero_grad()
        loss = nll(logits / T, labels)
        loss.backward(); return loss
    opt.step(closure)
    return T.item()

T = temperature_scale(model, dl_va, "cuda")
mlflow.log_metric("temperature", T)
# Save T alongside the model — apply at inference.
```

Reliability diagram (sanity check):

```python
# bin softmax(top-1) confidence into 10 equal-width bins,
# plot bin mean confidence vs bin accuracy. Use sklearn calibration_curve.
```

### 4.6 Evaluation harness (T3.5)

```python
# top-1 + top-3 + confusion matrix + ECE
from sklearn.metrics import confusion_matrix
import numpy as np

# logits, labels collected on test set
soft = torch.softmax(logits / T, dim=1).cpu().numpy()
top1 = (soft.argmax(1) == labels).mean()
top3 = (np.argsort(-soft, axis=1)[:,:3] == labels.reshape(-1,1)).any(1).mean()
cm = confusion_matrix(labels, soft.argmax(1))
ece = compute_ece(soft, labels, n_bins=15)   # standard binned ECE

mlflow.log_metrics({"test_top1": top1, "test_top3": top3, "test_ece": ece})
```

### 4.7 Wire the real model into the POC backend (T3.6)

You don't need to change the contract or any route — only swap the
`InferenceSource`:

`backend/app/inference/real.py` (skeleton):

```python
from __future__ import annotations
import torch, timm
from ultralytics import YOLO
from PIL import Image
from io import BytesIO
from .interface import StubAnalysis, StubDetection, StubPrediction

class RealInferenceSource:
    def __init__(self, detector_pt: str, classifier_pt: str, temperature: float, classes: list):
        self.det = YOLO(detector_pt)
        self.cls = timm.create_model("tf_efficientnetv2_s",
                                     pretrained=False, num_classes=len(classes))
        self.cls.load_state_dict(torch.load(classifier_pt, map_location="cpu"))
        self.cls.train(False)                # inference mode
        self.T = temperature
        self.classes = classes  # [(class_id, manufacturer, system, connection), ...]

    def infer(self, image_bytes, *, image_mime=None) -> StubAnalysis:
        img = Image.open(BytesIO(image_bytes)).convert("RGB")
        det = self.det.predict(img, imgsz=640, conf=0.25, verbose=False)[0]

        detections = []
        for i, box in enumerate(det.boxes.xyxy.cpu().numpy().astype(int)):
            x1, y1, x2, y2 = box
            crop = img.crop((x1, y1, x2, y2))
            # ... apply the same val transform from training
            with torch.no_grad():
                logits = self.cls(transform(crop).unsqueeze(0))
                probs = torch.softmax(logits / self.T, dim=1)[0].cpu().tolist()
            ranked = sorted(enumerate(probs), key=lambda kv: kv[1], reverse=True)[:3]
            preds = [StubPrediction(
                class_id=self.classes[i][0],
                manufacturer=self.classes[i][1],
                system=self.classes[i][2],
                connection=self.classes[i][3],
                confidence=float(p),
            ) for i, p in ranked]
            detections.append(StubDetection(box=(x1, y1, x2, y2),
                                            predictions=preds,
                                            look_alikes=[], component_refs=[]))

        return StubAnalysis(
            image_quality="acceptable",
            detections=detections,
            detector_version="yolo11s-real-vYYYYMMDD",
            classifier_version="effnetv2s-real-vYYYYMMDD",
            source="real",
        )
```

Selection wiring in `app/main.py` (sketch):

```python
if settings.inference_source == "real":
    src = RealInferenceSource(detector_pt=..., classifier_pt=..., temperature=...)
else:
    src = load_stub_inference_source(...)
app.state.inference_source = src
```

Flip the flag:

```bash
IMPLANTIC_INFERENCE_SOURCE=real make up
```

Everything downstream — the gate, the explanation engine, the catalog,
the UI, the contract, the tests — already works.

---

## 5. The minimum viable training run (smallest path to "it works")

If you want to prove the loop end-to-end **today** on synthetic
fixtures only (no clinic data needed):

```bash
cd ml
source .venv/bin/activate
pip install -e ".[training]"            # ~ 3 GB; needs torch + ultralytics + timm + monai + mlflow

# 1. Generate more synthetic data (the POC ships 60; ramp up).
python -m fixtures.generate --count 1200 --seed 42

# 2. Build a YOLO-format dataset from the manifest.
python -m fixtures.export_yolo --out training/datasets/synthetic

# 3. Train the detector on synthetic.
yolo task=detect mode=train model=yolo11n.pt \
     data=training/datasets/synthetic/data.yaml \
     imgsz=512 epochs=20 batch=32 device=cpu

# 4. Train the classifier on synthetic crops.
python ml/training/train_classifier.py --data training/datasets/synthetic_crops --epochs 10

# 5. Run evaluation + temperature scale.
python ml/training/calibrate.py
python ml/training/eval_report.py

# 6. Flip the backend.
IMPLANTIC_INFERENCE_SOURCE=real make up
```

The report will look **terrible** because the synthetic patterns
do not carry the real visual signal — that is *expected*. The point of
this run is to validate the loop, not to validate medical accuracy.

To get medical accuracy you go back to §2 (real data, real clinicians,
real time).

---

## 6. Compute checklist

| Step | Minimum hardware | Typical wall-clock |
|---|---|---|
| Detector training (5 k images, YOLO11n) | 1× T4 16 GB | 1–3 h |
| Detector training (50 k images, YOLO11s) | 1× A10 24 GB | 8–12 h |
| Classifier (5 k crops, EfficientNetV2-S) | 1× T4 | 30 min – 2 h |
| Calibration | CPU | < 1 min |
| Test pass | 1× T4 (batch 64) | 1–5 min per 1 k images |

Spot / preemptible instances are fine for everything except the
**final** test run (you do not want to lose the random seed mid-batch).

## 7. Storage checklist

| Asset | Volume | Where it lives |
|---|---|---|
| Raw radiographs (deidentified) | ~ 5–20 GB | Encrypted volume in the T0.5 region; never on the laptop |
| YOLO label files | < 50 MB | Same volume, alongside images |
| Crops dataset (200 k crops) | ~ 5 GB | Same volume |
| Detector weights `best.pt` | ~ 20–80 MB | MLflow artifact store |
| Classifier weights `effnetv2s_implants.pt` | ~ 80 MB | MLflow artifact store |
| ONNX exports | ~ 90 MB | MLflow + the backend's model directory |
| MLflow DB + artifacts | grows ~ 200 MB / month | Region-local Postgres + S3-compatible bucket |

## 8. Where to actually click first (today, in order)

1. `make up` → click through the POC, confirm UX (T2.7).
2. Read `NEXT_STEPS.md` end-to-end.
3. Tufts Dental Database — fill the form: <https://tdd.ece.tufts.edu/>.
4. DENTEX challenge — make an account: <https://dentex.grand-challenge.org/>.
5. Reach out to one teaching-hospital restorative-dentistry contact
   about retrospective de-identified data (this is the long pole — start
   day one).
6. Stand up local CVAT for annotation while you wait.
7. While you wait for clinic data, run §5 ("minimum viable training
   run") on synthetic fixtures so all the wiring is debugged before
   real data lands.
