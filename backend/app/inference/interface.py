"""`InferenceSource` interface.

Both the T1.3 stub and the eventual T3.6 real implementation conform to this
shape. The interface is intentionally narrow — it returns raw detections
plus per-class ranked confidences, leaving the contract-shaped
`AnalyzeResponse` construction to the route (T1.7) so the inference layer
never owns case_ids, timestamps, or banner strings.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True)
class StubPrediction:
    """One ranked candidate for one detected implant."""

    class_id: str
    manufacturer: str
    system: str
    connection: str
    confidence: float  # calibrated probability in [0, 1]


@dataclass(frozen=True)
class StubDetection:
    """One implant detected in the image."""

    box: tuple[int, int, int, int]  # [x1, y1, x2, y2] pixel-space.
    predictions: list[StubPrediction]  # ranked descending, exactly 3 entries.
    look_alikes: list[str] = field(default_factory=list)
    component_refs: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class StubAnalysis:
    """Full inference result before contract decoration."""

    image_quality: str  # 'acceptable' | 'warn' | 'reject'
    detections: list[StubDetection]
    detector_version: str
    classifier_version: str
    source: str  # 'stub' | 'real'


class InferenceSource(Protocol):
    """Anything that can map raw image bytes → ranked detections."""

    def infer(self, image_bytes: bytes, *, image_mime: str | None = None) -> StubAnalysis: ...
