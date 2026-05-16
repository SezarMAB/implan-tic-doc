"""Procedural rendering of fake radiograph-like images.

Each image is grayscale (mode 'L'). One or two implant "shapes" are drawn into
a dim noisy background. Shapes differ per class so a human reviewer can tell
them apart, but the stub InferenceSource (T1.3) only reads `labels.json` —
the visual content does NOT need to be learnable for our pipeline-proof goal.

Implementation: numpy + PIL only (no torch / cv2). Determinism comes from a
single numpy Generator seeded once per run.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from PIL import Image

from .manifest import IMAGE_HEIGHT, IMAGE_WIDTH, FixtureClass

# Per-class visual parameters. None of these are real implant dimensions —
# they're just enough to make the classes visually distinguishable for humans.
_CLASS_VISUALS: dict[str, dict[str, float]] = {
    "stub_a": {"width": 60.0, "platform": 22.0, "thread_period": 14.0, "taper": 0.05},
    "stub_b": {"width": 48.0, "platform": 14.0, "thread_period": 9.0, "taper": 0.05},
    "stub_c": {"width": 56.0, "platform": 8.0, "thread_period": 12.0, "taper": 0.18},
    "stub_d": {"width": 72.0, "platform": 26.0, "thread_period": 18.0, "taper": 0.02},
    "stub_e": {"width": 44.0, "platform": 10.0, "thread_period": 11.0, "taper": 0.22},
}


@dataclass
class RenderedImplant:
    """Result of drawing one implant. Box is [x1, y1, x2, y2] in pixel space."""

    box: tuple[int, int, int, int]


def _add_noise(canvas: np.ndarray, rng: np.random.Generator) -> None:
    noise = rng.normal(loc=0.0, scale=6.0, size=canvas.shape)
    np.add(canvas, noise, out=canvas, casting="unsafe")


def _radiograph_background(rng: np.random.Generator) -> np.ndarray:
    """Slightly mottled dark canvas."""

    base = np.full((IMAGE_HEIGHT, IMAGE_WIDTH), 30.0, dtype=np.float32)
    yy, xx = np.mgrid[0:IMAGE_HEIGHT, 0:IMAGE_WIDTH]
    # Mild radial brightening near the centre — looks vaguely radiographic.
    cx, cy = IMAGE_WIDTH / 2.0, IMAGE_HEIGHT / 2.0
    r2 = (xx - cx) ** 2 + (yy - cy) ** 2
    base += np.exp(-r2 / (2.0 * (IMAGE_WIDTH * 0.6) ** 2)) * 20.0
    _add_noise(base, rng)
    return base


def _draw_implant(
    canvas: np.ndarray,
    *,
    cls: FixtureClass,
    cx: int,
    cy: int,
    height: int,
    rng: np.random.Generator,
) -> RenderedImplant:
    params = _CLASS_VISUALS[cls.id]
    width = int(params["width"])
    platform = int(params["platform"])
    thread_period = float(params["thread_period"])
    taper = float(params["taper"])

    y1 = max(0, cy - height // 2)
    y2 = min(IMAGE_HEIGHT, cy + height // 2)

    rows = np.arange(y1, y2)
    # Body width tapers toward the apex (bottom).
    relative = (rows - y1) / max(1, y2 - y1)
    body_widths = width * (1.0 - taper * relative)

    for row, w in zip(rows, body_widths, strict=False):
        half = int(w // 2)
        x1 = max(0, cx - half)
        x2 = min(IMAGE_WIDTH, cx + half)
        canvas[row, x1:x2] += 110.0

        # Thread stripe — every `thread_period` rows we deepen a band.
        if int(thread_period) > 0 and (row % int(thread_period)) < 2:
            canvas[row, x1:x2] += 35.0

    # Platform — brighter wider rectangle near the top.
    pt1 = max(0, cx - width // 2 - platform // 2)
    pt2 = min(IMAGE_WIDTH, cx + width // 2 + platform // 2)
    canvas[max(0, y1 - 6) : y1 + 4, pt1:pt2] += 90.0

    # Mild jitter so identical class images aren't byte-identical when
    # placed at different x/y — comes from the rng caller already.
    jitter = rng.normal(loc=0.0, scale=2.0, size=canvas[y1:y2, max(0, cx - 40) : cx + 40].shape)
    canvas[y1:y2, max(0, cx - 40) : cx + 40] += jitter

    box = (
        int(max(0, cx - width // 2 - 2)),
        int(max(0, y1 - 8)),
        int(min(IMAGE_WIDTH, cx + width // 2 + 2)),
        int(min(IMAGE_HEIGHT, y2 + 4)),
    )
    return RenderedImplant(box=box)


def render_image(
    *,
    classes: list[FixtureClass],
    rng: np.random.Generator,
) -> tuple[Image.Image, list[tuple[int, int, int, int]]]:
    """Render an image containing `len(classes)` implants. Returns the PIL
    image plus the per-implant pixel boxes.
    """

    canvas = _radiograph_background(rng)
    boxes: list[tuple[int, int, int, int]] = []

    margin_x = 80
    columns = max(1, len(classes))
    column_width = (IMAGE_WIDTH - 2 * margin_x) // columns

    for col, cls in enumerate(classes):
        cx = margin_x + column_width * col + column_width // 2
        cy = IMAGE_HEIGHT // 2 + int(rng.integers(low=-60, high=60))
        height = int(rng.integers(low=240, high=340))
        rendered = _draw_implant(canvas, cls=cls, cx=cx, cy=cy, height=height, rng=rng)
        boxes.append(rendered.box)

    canvas = np.clip(canvas, 0.0, 255.0).astype(np.uint8)
    return Image.fromarray(canvas, mode="L"), boxes
