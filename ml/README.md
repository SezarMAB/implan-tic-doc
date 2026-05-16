# `ml/` — synthetic fixtures + (later) real training

Stub-first: the entire engagement runs on **synthetic fixtures** generated
deterministically here (T1.2). Real training scripts (T3.1–T3.7) live here
*as runnable code on those fixtures only* — never on real data in this
engagement.

## Quickstart

```bash
make install
make fixtures     # T1.2: regenerate fixtures with a deterministic seed
make lint
make test
```

## Layout

```
ml/
├── fixtures/                  # T1.2 synthetic radiograph-like images + labels.json
│   ├── generate.py
│   └── out/                   # gitignored: PNGs + labels.json
├── training/                  # T3.x scripts (YOLO11, timm, calibration, eval)
└── inference/                 # T3.6 real InferenceSource (loads YOLO + classifier)
```

## Safety

No real data, ever, in this engagement. The training scripts must refuse to
run if pointed at anything other than `ml/fixtures/out/`.
