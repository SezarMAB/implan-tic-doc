"""Synthetic fixture generator (T1.2).

Produces radiograph-like grayscale images + a deterministic ground-truth
manifest across 5 placeholder classes. Stub-first: nothing in this engagement
ever runs against real data.

Classes use opaque `stub_*` IDs because the real 5-system / 3-manufacturer
pick is the [H] T0.1 decision and we must not pre-commit to specific
manufacturers. The stub `InferenceSource` (T1.3) reads `labels.json` directly,
so the labels do not need to be visually learnable — they just need to be
schema-valid and deterministic.
"""

from .manifest import (
    CLASSES,
    DEFAULT_COUNT,
    DEFAULT_OUT_DIR,
    DEFAULT_SEED,
    FixtureClass,
    FixtureItem,
    FixtureManifest,
)

__all__ = [
    "CLASSES",
    "DEFAULT_COUNT",
    "DEFAULT_OUT_DIR",
    "DEFAULT_SEED",
    "FixtureClass",
    "FixtureItem",
    "FixtureManifest",
]
