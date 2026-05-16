"""Deterministic stub `InferenceSource`.

Maps image bytes → fixture manifest entry → ranked predictions.

* If the uploaded image's sha256 matches a known fixture (i.e. the client
  uploaded one of the synthetic PNGs verbatim) we return the manifest's
  ground-truth class IDs and boxes, with image_quality='acceptable' and a
  high top-1 confidence so the gating path can reach 'confident'.
* Otherwise we hash-bucket into a fixture entry. We mark image_quality as
  'warn' (the real T2.3/T3.7 quality classifier will do the actual call)
  and produce a deliberately ambiguous distribution that the T1.6 gate will
  mostly classify as 'unknown'.

Determinism: identical bytes ⇒ identical analysis. There is no time-, RNG-,
or filesystem-walk-derived state in the output.
"""

from __future__ import annotations

import hashlib
from io import BytesIO
from pathlib import Path

from fixtures.manifest import (
    CLASSES,
    FixtureClass,
    FixtureItem,
    FixtureManifest,
    load_manifest,
)
from PIL import Image

from .interface import InferenceSource, StubAnalysis, StubDetection, StubPrediction

# Default stub model identifiers — surfaced in the response so the UI can be
# transparent about what produced the prediction.
STUB_DETECTOR_VERSION = "yolo11-stub-v0"
STUB_CLASSIFIER_VERSION = "effnetv2-stub-v0"


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _file_sha256(path: Path) -> str:
    return _sha256(path.read_bytes())


def _stable_uniform(seed_hex: str, salt: str) -> float:
    """Deterministic uniform-in-[0,1) from a seed string + salt."""

    h = hashlib.sha256(f"{salt}|{seed_hex}".encode()).hexdigest()
    return int(h[:12], 16) / float(1 << 48)


def _confidence_distribution(
    *,
    true_index: int,
    classes: list[FixtureClass],
    seed_hex: str,
    high_confidence: bool,
) -> list[StubPrediction]:
    """Build top-3 ranked predictions for one detection.

    `high_confidence=True` puts ~0.78-0.88 on the true class so the gate
    lands on 'confident'. `False` flattens the distribution into the
    'unknown / review_required' band.
    """

    n = len(classes)
    raw = [_stable_uniform(seed_hex, f"score-{i}") for i in range(n)]

    # Boost the true class. In low-confidence mode the boost must still be
    # large enough that the true class reliably ranks first (uniform-in-[0,1)
    # noise on competing classes can otherwise dominate a small boost) — but
    # the final probability needs to land below the 'confident' threshold so
    # the T1.6 gate trips into 'review_required' or 'unknown'.
    if high_confidence:
        raw[true_index] += 4.0
        margin_boost = 0.5
    else:
        raw[true_index] += 1.2
        margin_boost = 0.05

    total = sum(raw)
    probs = [v / total for v in raw]

    # Tilt the top probability further if margin_boost > 0 — keeps numbers
    # plausible. Then renormalise.
    probs[true_index] += margin_boost
    norm = sum(probs)
    probs = [p / norm for p in probs]

    # Sort descending and take top-3 (contract: exactly top-3 per detection).
    ranked = sorted(enumerate(probs), key=lambda kv: kv[1], reverse=True)[:3]

    return [
        StubPrediction(
            class_id=classes[i].id,
            manufacturer=classes[i].manufacturer,
            system=classes[i].system,
            connection=classes[i].connection,
            confidence=round(float(p), 4),
        )
        for (i, p) in ranked
    ]


def _scale_box(
    box: list[int],
    *,
    src_w: int,
    src_h: int,
    dst_w: int,
    dst_h: int,
) -> tuple[int, int, int, int]:
    sx = dst_w / max(1, src_w)
    sy = dst_h / max(1, src_h)
    x1, y1, x2, y2 = box
    return (
        max(0, round(x1 * sx)),
        max(0, round(y1 * sy)),
        min(dst_w, round(x2 * sx)),
        min(dst_h, round(y2 * sy)),
    )


def _peek_dimensions(image_bytes: bytes) -> tuple[int, int]:
    """Read image width and height without loading the full pixel buffer."""

    with Image.open(BytesIO(image_bytes)) as img:
        return int(img.size[0]), int(img.size[1])


class StubInferenceSource:
    """Deterministic InferenceSource backed by the synthetic fixture manifest."""

    def __init__(
        self,
        *,
        manifest: FixtureManifest,
        fixtures_dir: Path | None = None,
        detector_version: str = STUB_DETECTOR_VERSION,
        classifier_version: str = STUB_CLASSIFIER_VERSION,
    ) -> None:
        self._manifest = manifest
        self._classes: list[FixtureClass] = list(manifest.classes)
        self._detector_version = detector_version
        self._classifier_version = classifier_version

        self._by_hash: dict[str, FixtureItem] = {}
        if fixtures_dir is not None:
            for item in manifest.items:
                path = fixtures_dir / item.filename
                if path.is_file():
                    self._by_hash[_file_sha256(path)] = item

    @property
    def manifest(self) -> FixtureManifest:
        return self._manifest

    def infer(self, image_bytes: bytes, *, image_mime: str | None = None) -> StubAnalysis:
        del image_mime  # the stub never needs it.
        if not image_bytes:
            raise ValueError("image_bytes is empty")

        content_hash = _sha256(image_bytes)
        matched = self._by_hash.get(content_hash)
        if matched is not None:
            item = matched
            high_confidence = True
            image_quality = "acceptable"
        else:
            if not self._manifest.items:
                raise RuntimeError("stub inference manifest has no items")
            idx = int(content_hash[:8], 16) % len(self._manifest.items)
            item = self._manifest.items[idx]
            high_confidence = False
            image_quality = "warn"

        # Detect the image dimensions so we can scale fixture-space boxes
        # into the actual upload's coordinate system.
        try:
            dst_w, dst_h = _peek_dimensions(image_bytes)
        except Exception:
            dst_w, dst_h = self._manifest.image_width, self._manifest.image_height

        class_by_id = {c.id: c for c in self._classes}
        detections: list[StubDetection] = []
        for det_index, (class_id, box) in enumerate(zip(item.class_ids, item.boxes, strict=False)):
            true_class = class_by_id.get(class_id)
            if true_class is None:
                raise RuntimeError(f"manifest references unknown class {class_id!r}")
            true_index = self._classes.index(true_class)

            preds = _confidence_distribution(
                true_index=true_index,
                classes=self._classes,
                seed_hex=f"{content_hash}-{det_index}",
                high_confidence=high_confidence,
            )

            scaled = _scale_box(
                box,
                src_w=self._manifest.image_width,
                src_h=self._manifest.image_height,
                dst_w=dst_w,
                dst_h=dst_h,
            )

            # Look-alike clusters: pick the 2nd and 3rd ranked classes as
            # cluster siblings whenever the gate is going to land on
            # 'review_required' or 'unknown'.
            look_alikes: list[str] = []
            if not high_confidence and len(preds) >= 2:
                look_alikes = [f"{p.manufacturer} {p.system}" for p in preds[1:3]]

            detections.append(
                StubDetection(
                    box=scaled,
                    predictions=preds,
                    look_alikes=look_alikes,
                    component_refs=[],
                )
            )

        return StubAnalysis(
            image_quality=image_quality,
            detections=detections,
            detector_version=self._detector_version,
            classifier_version=self._classifier_version,
            source="stub",
        )


def _empty_manifest() -> FixtureManifest:
    """Fallback manifest with a single dummy fixture entry.

    Used in environments where `make fixtures` has not been run yet (CI,
    early-Phase-1 dev). Lets `/analyze` keep returning schema-valid stub
    responses without exploding.
    """

    width, height = 512, 768
    item = FixtureItem(
        filename="placeholder.png",
        class_ids=[CLASSES[0].id],
        boxes=[[40, 200, 160, 600]],
        size=[width, height],
    )
    return FixtureManifest(
        seed=0,
        image_width=width,
        image_height=height,
        classes=list(CLASSES),
        items=[item],
    )


def load_stub_inference_source(
    manifest_path: Path | None = None,
    fixtures_dir: Path | None = None,
) -> StubInferenceSource:
    """Build a StubInferenceSource from the on-disk fixtures, falling back to
    a synthetic placeholder manifest if the file is missing."""

    if manifest_path is not None and manifest_path.is_file():
        manifest = load_manifest(manifest_path)
        directory = fixtures_dir if fixtures_dir is not None else manifest_path.parent
        return StubInferenceSource(manifest=manifest, fixtures_dir=directory)
    return StubInferenceSource(manifest=_empty_manifest(), fixtures_dir=None)


# Re-exported so tests / wiring can verify the interface conformance.
_TYPECHECK: InferenceSource = StubInferenceSource(manifest=_empty_manifest(), fixtures_dir=None)
