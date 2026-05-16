"""T1.2 acceptance — fixture generator is deterministic and emits a
schema-stable manifest.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from fixtures import CLASSES, FixtureClass, FixtureManifest
from fixtures.generate import generate
from fixtures.manifest import load_manifest


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.fixture
def generated(tmp_path: Path) -> tuple[Path, FixtureManifest]:
    out = tmp_path / "out_a"
    manifest = generate(out_dir=out, count=20, seed=42)
    return out, manifest


def test_make_fixtures_outputs_images_and_labels(generated) -> None:
    out, manifest = generated
    assert (out / "labels.json").is_file()
    pngs = sorted(out.glob("img_*.png"))
    assert len(pngs) == len(manifest.items) == 20
    for png in pngs:
        assert png.stat().st_size > 0, f"empty file: {png}"


def test_manifest_has_five_classes(generated) -> None:
    _out, manifest = generated
    assert len(manifest.classes) == 5
    assert {c.id for c in manifest.classes} == {f"stub_{x}" for x in "abcde"}


def test_every_item_has_boxes_and_at_least_one_class(generated) -> None:
    _out, manifest = generated
    for item in manifest.items:
        assert 1 <= len(item.class_ids) <= 2
        assert len(item.boxes) == len(item.class_ids)
        for box in item.boxes:
            x1, y1, x2, y2 = box
            assert x1 < x2 and y1 < y2, "boxes must have positive width/height"
            assert 0 <= x1 and 0 <= y1
            assert x2 <= manifest.image_width and y2 <= manifest.image_height
        assert item.size == [manifest.image_width, manifest.image_height]


def test_multi_implant_items_exist(generated) -> None:
    _out, manifest = generated
    multi = [i for i in manifest.items if len(i.class_ids) > 1]
    assert multi, "expected at least one multi-implant fixture for end-to-end tests"


def test_deterministic_across_runs(tmp_path: Path) -> None:
    out_a = tmp_path / "out_a"
    out_b = tmp_path / "out_b"
    generate(out_dir=out_a, count=10, seed=42)
    generate(out_dir=out_b, count=10, seed=42)

    pngs_a = sorted(out_a.glob("img_*.png"))
    pngs_b = sorted(out_b.glob("img_*.png"))
    assert [p.name for p in pngs_a] == [p.name for p in pngs_b]
    for a, b in zip(pngs_a, pngs_b, strict=True):
        assert _sha256(a) == _sha256(b), f"{a.name} differs between runs"

    labels_a = json.loads((out_a / "labels.json").read_text())
    labels_b = json.loads((out_b / "labels.json").read_text())
    assert labels_a == labels_b


def test_seed_changes_output(tmp_path: Path) -> None:
    out_a = tmp_path / "out_seed_42"
    out_b = tmp_path / "out_seed_99"
    generate(out_dir=out_a, count=10, seed=42)
    generate(out_dir=out_b, count=10, seed=99)

    a_hashes = {p.name: _sha256(p) for p in out_a.glob("img_*.png")}
    b_hashes = {p.name: _sha256(p) for p in out_b.glob("img_*.png")}
    # At least one image should differ — otherwise the seed isn't doing
    # anything.
    assert any(a_hashes[k] != b_hashes[k] for k in a_hashes), "seed had no effect on output"


def test_count_under_class_count_rejected(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        generate(out_dir=tmp_path / "tiny", count=2, seed=42)


def test_manifest_roundtrips_through_json(generated) -> None:
    out, manifest = generated
    loaded = load_manifest(out / "labels.json")
    assert loaded.seed == manifest.seed
    assert [c.id for c in loaded.classes] == [c.id for c in manifest.classes]
    assert len(loaded.items) == len(manifest.items)


def test_classes_are_opaque_strings() -> None:
    """Documentation invariant — stub class names MUST stay opaque so the
    [H] T0.1 manufacturer pick can swap them without code change."""

    for cls in CLASSES:
        assert isinstance(cls, FixtureClass)
        assert cls.id.startswith("stub_"), "class IDs must remain placeholders"
