"""T1.3 — StubInferenceSource is deterministic, schema-valid, and conforms
to the InferenceSource interface.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

# Import the ml.fixtures package from the sibling project.
REPO_ROOT = Path(__file__).resolve().parents[2]
ML_ROOT = REPO_ROOT / "ml"
if str(ML_ROOT) not in sys.path:
    sys.path.insert(0, str(ML_ROOT))

from fixtures.generate import generate  # noqa: E402
from fixtures.manifest import FixtureManifest  # noqa: E402

from app.inference import (  # noqa: E402
    InferenceSource,
    StubAnalysis,
    StubInferenceSource,
    load_stub_inference_source,
)


@pytest.fixture
def fixture_set(tmp_path: Path) -> tuple[Path, FixtureManifest]:
    manifest = generate(out_dir=tmp_path / "fix", count=14, seed=42)
    return (tmp_path / "fix"), manifest


@pytest.fixture
def source(fixture_set: tuple[Path, FixtureManifest]) -> StubInferenceSource:
    fixtures_dir, manifest = fixture_set
    return StubInferenceSource(manifest=manifest, fixtures_dir=fixtures_dir)


def _matched_fixture_bytes(fixture_set: tuple[Path, FixtureManifest]) -> bytes:
    fixtures_dir, manifest = fixture_set
    return (fixtures_dir / manifest.items[0].filename).read_bytes()


def test_implements_inference_source_protocol(source: StubInferenceSource) -> None:
    # Static structural check — `source` must be usable as InferenceSource.
    _: InferenceSource = source
    assert callable(source.infer)


def test_matched_fixture_returns_acceptable_quality(
    source: StubInferenceSource, fixture_set: tuple[Path, FixtureManifest]
) -> None:
    image = _matched_fixture_bytes(fixture_set)
    out = source.infer(image)
    assert isinstance(out, StubAnalysis)
    assert out.source == "stub"
    assert out.image_quality == "acceptable"


def test_matched_fixture_top_prediction_is_ground_truth(
    source: StubInferenceSource, fixture_set: tuple[Path, FixtureManifest]
) -> None:
    fixtures_dir, manifest = fixture_set
    for item in manifest.items:
        image = (fixtures_dir / item.filename).read_bytes()
        out = source.infer(image)
        assert len(out.detections) == len(item.class_ids)
        for detection, class_id in zip(out.detections, item.class_ids, strict=True):
            assert detection.predictions[0].class_id == class_id, (
                f"top-1 prediction for {item.filename} should be {class_id}, "
                f"got {detection.predictions[0].class_id}"
            )


def test_predictions_are_top_three_descending(
    source: StubInferenceSource, fixture_set: tuple[Path, FixtureManifest]
) -> None:
    image = _matched_fixture_bytes(fixture_set)
    out = source.infer(image)
    for detection in out.detections:
        assert len(detection.predictions) == 3  # contract invariant.
        confidences = [p.confidence for p in detection.predictions]
        assert confidences == sorted(confidences, reverse=True)
        for c in confidences:
            assert 0.0 <= c <= 1.0


def test_unmatched_image_is_warn_and_ambiguous(source: StubInferenceSource) -> None:
    # Build a plausible PNG that is NOT one of the fixtures.
    from io import BytesIO

    from PIL import Image

    buf = BytesIO()
    Image.new("L", (256, 256), color=200).save(buf, format="PNG")
    bytes_in = buf.getvalue()
    out = source.infer(bytes_in)
    assert out.image_quality == "warn"
    # Ambiguous: top-1 confidence should be below the 'confident' threshold.
    for det in out.detections:
        assert det.predictions[0].confidence < 0.6
        assert det.look_alikes  # populated when not high-confidence.


def test_deterministic_same_bytes_same_output(source: StubInferenceSource) -> None:
    from io import BytesIO

    from PIL import Image

    buf = BytesIO()
    Image.new("L", (200, 200), color=180).save(buf, format="PNG")
    b = buf.getvalue()
    a1 = source.infer(b)
    a2 = source.infer(b)
    assert a1 == a2


def test_different_bytes_can_differ(source: StubInferenceSource) -> None:
    from io import BytesIO

    from PIL import Image

    seen = set()
    for grey in (50, 120, 200):
        buf = BytesIO()
        Image.new("L", (200, 200), color=grey).save(buf, format="PNG")
        a = source.infer(buf.getvalue())
        seen.add(tuple((p.class_id, p.confidence) for p in a.detections[0].predictions))
    assert len(seen) > 1, "stub should produce different outputs for different bytes"


def test_empty_bytes_rejected(source: StubInferenceSource) -> None:
    with pytest.raises(ValueError):
        source.infer(b"")


def test_load_falls_back_when_manifest_missing(tmp_path: Path) -> None:
    src = load_stub_inference_source(manifest_path=tmp_path / "nope.json")
    from io import BytesIO

    from PIL import Image

    buf = BytesIO()
    Image.new("L", (300, 300), color=120).save(buf, format="PNG")
    out = src.infer(buf.getvalue())
    assert len(out.detections) == 1
    assert out.detections[0].predictions[0].class_id == "stub_a"


def test_box_scaling_clamps_to_input_dims(
    source: StubInferenceSource,
) -> None:
    from io import BytesIO

    from PIL import Image

    buf = BytesIO()
    Image.new("L", (64, 96), color=0).save(buf, format="PNG")
    out = source.infer(buf.getvalue())
    for det in out.detections:
        x1, y1, x2, y2 = det.box
        assert 0 <= x1 < x2 <= 64
        assert 0 <= y1 < y2 <= 96


def test_multi_implant_fixture_yields_multiple_detections(
    fixture_set: tuple[Path, FixtureManifest], source: StubInferenceSource
) -> None:
    fixtures_dir, manifest = fixture_set
    multi = [i for i in manifest.items if len(i.class_ids) > 1]
    assert multi, "manifest must contain a multi-implant item"
    for item in multi:
        b = (fixtures_dir / item.filename).read_bytes()
        out = source.infer(b)
        assert len(out.detections) == len(item.class_ids)
