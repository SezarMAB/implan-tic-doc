"""Entrypoint: regenerate the synthetic fixture set.

Usage::

    cd ml && make fixtures
    # or
    python -m fixtures.generate --count 60 --seed 42 --out ml/fixtures/out

Deterministic: same `--seed` + `--count` produces byte-identical PNGs and
labels.json. The stub InferenceSource (T1.3) consumes labels.json directly,
so determinism is a hard requirement.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

from .manifest import (
    CLASSES,
    DEFAULT_COUNT,
    DEFAULT_OUT_DIR,
    DEFAULT_SEED,
    FixtureItem,
    FixtureManifest,
)
from .render import render_image


def _pick_classes_for_item(index: int, total: int, rng: np.random.Generator) -> list[str]:
    """Round-robin across the 5 classes, occasionally inserting a second
    implant for multi-implant fixtures (every 7th image)."""

    primary = CLASSES[index % len(CLASSES)]
    out = [primary.id]
    if index > 0 and index % 7 == 0:
        # Pick a different secondary class deterministically from rng.
        others = [c.id for c in CLASSES if c.id != primary.id]
        out.append(others[int(rng.integers(low=0, high=len(others)))])
    del total
    return out


def generate(
    *, out_dir: Path = DEFAULT_OUT_DIR, count: int = DEFAULT_COUNT, seed: int = DEFAULT_SEED
) -> FixtureManifest:
    """Regenerate the fixture set. Returns the in-memory manifest as well as
    writing it to disk."""

    if count < len(CLASSES):
        raise ValueError(f"count must be >= number of classes ({len(CLASSES)})")
    out_dir.mkdir(parents=True, exist_ok=True)

    rng = np.random.default_rng(seed)
    by_id = {c.id: c for c in CLASSES}
    manifest = FixtureManifest(seed=seed)

    for i in range(count):
        class_ids = _pick_classes_for_item(i, count, rng)
        classes = [by_id[cid] for cid in class_ids]
        image, boxes = render_image(classes=classes, rng=rng)
        filename = f"img_{i:04d}.png"
        image.save(out_dir / filename, format="PNG", optimize=False, compress_level=6)
        manifest.items.append(
            FixtureItem(
                filename=filename,
                class_ids=class_ids,
                boxes=[list(b) for b in boxes],
                size=[image.size[0], image.size[1]],
            )
        )

    manifest.write_json(out_dir / "labels.json")
    return manifest


def _main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Regenerate Implantic synthetic fixtures.")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--count", type=int, default=DEFAULT_COUNT)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    args = parser.parse_args(argv)
    manifest = generate(out_dir=args.out, count=args.count, seed=args.seed)
    print(
        f"[fixtures] wrote {len(manifest.items)} images + labels.json to {args.out}",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv[1:]))
