# Implantic — Local Manual Tasks Checklist

> Two things only: **(A)** make the POC run on this machine, **(B)** train
> the vision pipeline on this same machine. Everything below is what
> *you* have to do; the agent has already shipped the code.
>
> Deep refs: `NEXT_STEPS.md` (post-POC playbook), `DATASETS_AND_TRAINING.md`
> (full data + training how-to). This file is the **tight local-only
> checklist**.

---

## A. Local run — get the POC working

### A.1 System prerequisites

- [ ] **Linux / macOS / WSL2.** Windows native untested.
- [ ] **Python 3.11+** — `python3 --version`. If missing:
  - Ubuntu/Debian: `sudo apt install python3.11 python3.11-venv`.
  - macOS: `brew install python@3.11`.
- [ ] **Node 20+** — `node --version`. If missing:
  - <https://nodejs.org/en/download> (LTS) or
  - `nvm install 20 && nvm use 20` (<https://github.com/nvm-sh/nvm>).
- [ ] **Git** — `git --version`.
- [ ] **make** — usually preinstalled on Linux; macOS install with Xcode CLT (`xcode-select --install`).
- [ ] **~ 1 GB free disk** for backend + frontend + fixtures.
- [ ] **(optional) Docker** if you want the docker-compose alternative.

### A.2 First-time install (run once)

```bash
git clone <repo-url> implantic && cd implantic     # or you have it already

# backend venv + deps
( cd backend  && python3 -m venv .venv && \
                  source .venv/bin/activate && \
                  pip install -e ".[dev]" )

# ml venv + deps (needed by the stub InferenceSource and fixture generator)
( cd ml       && python3 -m venv .venv && \
                  source .venv/bin/activate && \
                  pip install -e ".[dev]" )

# frontend deps
( cd frontend && npm install )
```

Optional, if you intend to run e2e:

```bash
( cd frontend && npx playwright install chromium )
```

### A.3 Bring the stack up

```bash
make up         # backend on :8092, frontend on :8093, fixtures auto-generated
make logs       # tail backend + frontend logs (optional)
make down       # stop everything when done
```

Override ports if 8092/8093 are taken on your box:

```bash
IMPLANTIC_API_PORT=8094 IMPLANTIC_WEB_PORT=8095 make up
```

### A.4 Smoke test by hand

- [ ] Open <http://127.0.0.1:8093>. POC banner visible at the top.
- [ ] Backend status block shows `ok / 0.2.0 / stub / yolo11-stub-v0 / effnetv2-stub-v0`.
- [ ] Click **New analysis** → drop or pick `ml/fixtures/out/img_0000.png`.
- [ ] Quality gate shows **"Image quality passed local checks."**
- [ ] Click **Analyze** → result page renders, decision badge appears
  (`confident` if the fixture matches by content hash, otherwise
  `unknown`), top-3 / unknown state visible, deterministic
  explanation present.
- [ ] Click **Correct** → "Submitted (correct). Thanks."
- [ ] Visit `/history` → row for the case you just ran.

### A.5 Run the automated tests (optional, sanity)

```bash
make test       # 100 backend + 42 frontend
make e2e        # 3 Playwright specs
```

### A.6 Reset between runs (optional)

```bash
make down
rm -f backend/poc.db                        # wipe history
make up                                     # fresh seed + fixtures
```

### A.7 Troubleshooting

| Symptom | Fix |
|---|---|
| `make up` says venv missing | re-run the A.2 install for that package |
| Frontend can't reach backend | check `make logs`, confirm `:8092` is listening (`ss -tln \| grep 8092`) |
| Port already in use | pick a different `IMPLANTIC_API_PORT` / `IMPLANTIC_WEB_PORT` |
| Quality gate stuck on "Running…" | jsdom-free path; reload — the worker singleton may have crashed |
| Result page shows "preview unavailable" | expected — POC does not serve `crop_url` from disk yet |

---

## B. Training locally on this machine

> **Reality:** without real clinic data the trained model will not be
> clinically useful. The only honest local-only training path is on
> the **synthetic fixtures** the POC ships — and the goal of that run
> is *to prove the loop works end-to-end*, not to get a usable model.
> Public datasets help with the **detector** ("is there an implant?"),
> not with the **classifier** ("which system?"). Detail:
> `DATASETS_AND_TRAINING.md`.

### B.1 Hardware reality

| You have | What you can do |
|---|---|
| CPU only (laptop) | YOLO11n + EfficientNetV2-S on synthetic fixtures (1–3 h). Real training: forget it. |
| 1× consumer GPU (RTX 3060/3070/4060 8–12 GB) | Real detector training on a few k images (overnight). Classifier OK. |
| 1× A10 / L4 / 4090 (24 GB) | Real training at decent batch sizes; the real use-case starts here. |
| No GPU | CPU loop only. |

Detect what you have:

```bash
python3 -c "import torch; print('cuda:', torch.cuda.is_available(), torch.cuda.get_device_name() if torch.cuda.is_available() else '-')"
```

### B.2 Install the training extras (heavy)

```bash
cd ml && source .venv/bin/activate
pip install -e ".[training]"
# ~ 3 GB. Pulls torch, ultralytics, timm, monai, mlflow, scikit-learn,
# matplotlib, onnx. CUDA wheels come automatically on Linux if your
# system has a working NVIDIA driver.
```

Verify:

```bash
python3 -c "import torch, ultralytics, timm, monai, mlflow; print('ok')"
```

### B.3 Path 1 — Synthetic-only end-to-end (no internet, no clinic, no DPA)

This is the **only fully local path** you can run today.

#### B.3.1 Ramp up the synthetic dataset

```bash
cd ml && source .venv/bin/activate
python -m fixtures.generate --count 1200 --seed 42 --out fixtures/out
```

#### B.3.2 Export to YOLO format

> The repo ships the manifest generator but **does not yet ship**
> `fixtures.export_yolo`. Either write a small adapter (~ 30 lines —
> read `fixtures/out/labels.json`, copy PNGs into `images/{train,val,test}/`,
> normalise boxes into `labels/{train,val,test}/*.txt`) or do an 80/10/10
> split by hand. Reference snippet in
> `DATASETS_AND_TRAINING.md` §3.4.

#### B.3.3 Train the detector on synthetic

```bash
yolo task=detect mode=train \
     model=yolo11n.pt \
     data=training/datasets/synthetic/data.yaml \
     imgsz=512 epochs=20 batch=16 device=cpu        # device=0 if you have CUDA
```

Wall-clock: 30–90 min CPU, 5–15 min on a consumer GPU.

#### B.3.4 Build crops for the classifier

Crop each detection at its ground-truth box, save under
`crops_root/{train,val,test}/<class_id>/*.png`. ~ 20 lines of Pillow
glue against `labels.json`.

#### B.3.5 Train the classifier

Recipe is in `DATASETS_AND_TRAINING.md` §4.4 — copy into
`ml/training/train_classifier.py` and run:

```bash
python ml/training/train_classifier.py --data crops_root --epochs 10
```

#### B.3.6 Temperature scale + eval

Snippets in `DATASETS_AND_TRAINING.md` §4.5 + §4.6.

```bash
python ml/training/calibrate.py
python ml/training/eval_report.py
```

#### B.3.7 Flip the backend to the real path

```bash
# Write backend/app/inference/real.py from the skeleton in
# DATASETS_AND_TRAINING.md §4.7, then:
IMPLANTIC_INFERENCE_SOURCE=real make up
```

Expected outcome: the loop works, the metrics are awful. **That is
the point** — the loop is what the local run proves; medical accuracy
needs real data.

### B.4 Path 2 — Detector-only with public data (still local)

If you want a detector that finds real implants in real radiographs
(no system classification), you can do this locally with public
datasets — no DPA needed.

#### B.4.1 Download datasets (all manual)

- [ ] **Tufts Dental Database** — fill the form at
  <https://tdd.ece.tufts.edu/>. Wait for the email. Untar into
  `~/datasets/tufts/`.
- [ ] **DENTEX challenge** — register at
  <https://dentex.grand-challenge.org/>, join the challenge, accept the
  terms, click "Download data". Untar into `~/datasets/dentex/`.
- [ ] **(optional) Kaggle paediatric panoramic**:
  ```bash
  pip install kaggle
  # save kaggle.json from https://www.kaggle.com/settings/account
  mkdir -p ~/.config/kaggle && mv kaggle.json ~/.config/kaggle/ && chmod 600 ~/.config/kaggle/kaggle.json
  kaggle datasets download -d sotinder/children-dental-panoramic-radiographs \
     -p ~/datasets/kaggle-paed-panoramic --unzip
  ```

#### B.4.2 Annotate implants in those images (manual, the slow part)

You only need to draw a single bounding box `class=implant` on each
image that contains one. Skip images without implants — they become
"negatives" implicitly.

Self-host CVAT in one command:

```bash
git clone https://github.com/cvat-ai/cvat.git ~/tools/cvat
cd ~/tools/cvat && docker compose up -d        # http://localhost:8080
```

Create a CVAT project with a single class `implant`, upload your images,
draw boxes. Export YOLO 1.1.

Expect ~ 5 sec per image for an experienced annotator; ~ 15 sec
when you're learning the tool. Annotating 200 images is enough to
fine-tune a detector.

#### B.4.3 Train the detector (same recipe as B.3.3)

```bash
yolo task=detect mode=train model=yolo11s.pt \
     data=~/datasets/public_implants.yaml \
     imgsz=640 epochs=80 batch=16 device=0
```

### B.5 Path 3 — Classifier with real system labels (NOT possible locally)

Requires real clinic data. This is **outside the local-only scope**
and is covered in `NEXT_STEPS.md` §3 (NHS HRA / REC / CAG / DPIA route).

### B.6 What you cannot do locally — quick gates

| Want to | Need (off-machine) |
|---|---|
| Real system-labelled training data | Clinic DPA + REC + DPIA |
| Train at production scale | Multi-GPU rental (Lambda Labs / AWS / Paperspace) |
| Validate clinical accuracy | Two-reader clinical evaluation; CONSORT-AI |
| Deploy past localhost | UK/EU hosting + auth + Postgres + secrets manager |
| Ship as medical device | UK MDR / EU MDR / ISO 14971 / 13485 / IEC 62304 |

### B.7 Cheat-sheet of commands you'll actually use

```bash
# A. Run the POC
make up && make logs                          # http://127.0.0.1:8093
make down

# B. Train on synthetic locally
cd ml && source .venv/bin/activate
pip install -e ".[training]"
python -m fixtures.generate --count 1200 --seed 42
# (write export_yolo + train_classifier + calibrate + eval per DATASETS_AND_TRAINING.md)
mlflow server --backend-store-uri sqlite:///mlruns.db --port 5000 &
yolo task=detect mode=train model=yolo11n.pt data=... imgsz=512 epochs=20 device=cpu
python ml/training/train_classifier.py --data crops_root --epochs 10
python ml/training/calibrate.py
python ml/training/eval_report.py
IMPLANTIC_INFERENCE_SOURCE=real make up

# C. Train detector on public data locally
# 1. download Tufts + DENTEX (manual, see B.4.1)
# 2. annotate in CVAT (manual)
# 3. yolo train (same as above with public data.yaml)
```

---

## C. What's mine to do vs what's the agent's

| Job | Owner |
|---|---|
| Install Python / Node / Git on your machine | **You** |
| Run `make up`, click through the UI | **You** |
| Decide the 5 implant systems to recognise | **You** (T0.1) |
| Edit `ml/fixtures/manifest.py::CLASSES` to match the decision | Agent if you say so |
| Sign DPAs / fill HRA / DPIA / CAG forms | **You** |
| Download Tufts / DENTEX / Kaggle | **You** (each has a registration step that needs your identity) |
| Annotate radiographs in CVAT | **You** (clinical judgement) |
| Write `ml/training/{train_detector,train_classifier,calibrate,eval_report,export_yolo}.py` | Agent if you say so |
| Write `backend/app/inference/real.py` | Agent if you say so |
| Run the actual training jobs on your machine | **You** (it's your CPU/GPU) |
| Pick the production thresholds / decision criteria | **You** (clinical) |
| Pass the regulator-readiness gate | **You** + a regulatory consultant |

Anything in the "Agent if you say so" row, just say the word.
