"""Manifest schema for synthetic fixtures.

The manifest is the contract between the fixture generator (T1.2) and the
stub InferenceSource (T1.3). It MUST stay JSON-serialisable and schema-stable
across regenerations so the stub can be deterministic.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT_DIR = REPO_ROOT / "ml" / "fixtures" / "out"
DEFAULT_SEED = 42
DEFAULT_COUNT = 60  # 12 per class on average.

# Image geometry — radiograph-portrait, single channel.
IMAGE_WIDTH = 512
IMAGE_HEIGHT = 768


@dataclass(frozen=True)
class FixtureClass:
    """One of the five synthetic implant classes."""

    id: str
    manufacturer: str
    system: str
    connection: str


# Placeholder classes. Names are opaque — [H] T0.1 will eventually pick the
# real 5 systems / 3 manufacturers, at which point this list can be replaced
# WITHOUT a contract change (manufacturer/system are opaque strings on the
# wire).
CLASSES: tuple[FixtureClass, ...] = (
    FixtureClass("stub_a", "Stub Manufacturer A", "Stub System A", "internal hex"),
    FixtureClass("stub_b", "Stub Manufacturer A", "Stub System B", "internal hex"),
    FixtureClass("stub_c", "Stub Manufacturer B", "Stub System C", "conical"),
    FixtureClass("stub_d", "Stub Manufacturer B", "Stub System D", "external hex"),
    FixtureClass("stub_e", "Stub Manufacturer C", "Stub System E", "conical"),
)


@dataclass
class FixtureItem:
    """One generated image with 1..2 implants."""

    filename: str
    class_ids: list[str]
    boxes: list[list[int]]  # [[x1, y1, x2, y2], ...]
    size: list[int]  # [width, height]


@dataclass
class FixtureManifest:
    version: int = 1
    seed: int = DEFAULT_SEED
    image_width: int = IMAGE_WIDTH
    image_height: int = IMAGE_HEIGHT
    classes: list[FixtureClass] = field(default_factory=lambda: list(CLASSES))
    items: list[FixtureItem] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        return {
            "version": self.version,
            "seed": self.seed,
            "image_width": self.image_width,
            "image_height": self.image_height,
            "classes": [asdict(c) for c in self.classes],
            "items": [asdict(i) for i in self.items],
        }

    def write_json(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_dict(), indent=2, sort_keys=False) + "\n")


def load_manifest(path: Path) -> FixtureManifest:
    raw = json.loads(path.read_text())
    classes = [FixtureClass(**c) for c in raw["classes"]]
    items = [FixtureItem(**i) for i in raw["items"]]
    return FixtureManifest(
        version=raw["version"],
        seed=raw["seed"],
        image_width=raw["image_width"],
        image_height=raw["image_height"],
        classes=classes,
        items=items,
    )
