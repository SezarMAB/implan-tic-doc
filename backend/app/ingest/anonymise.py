"""EXIF / metadata stripping at the very edge of the system.

The implementation re-decodes the image into a fresh PIL `Image` (so the
`.info` dict, EXIF block, XMP, IPTC, ICC profile, and PNG ancillary text
chunks are all dropped), then re-encodes to PNG.

PNG is chosen as the on-the-wire format because it is lossless and has
no native EXIF block — any future caller that decides to write the
anonymised bytes to disk inherits a known-clean container.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from io import BytesIO

from PIL import Image


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


@dataclass(frozen=True)
class IngestedImage:
    """Anonymised image + provenance hash.

    `bytes` is the clean PNG re-encoding the rest of the pipeline sees.
    `content_hash` is sha256 of `bytes` (NOT of the original upload).
    """

    bytes: bytes
    content_hash: str
    width: int
    height: int
    mode: str


def _open_normalised(raw: bytes) -> Image.Image:
    """Open and force-decode the image so any lazy metadata is dropped."""

    img = Image.open(BytesIO(raw))
    img.load()  # forces decode; otherwise PIL keeps the parser around.
    return img


def _strip(img: Image.Image) -> Image.Image:
    """Return a fresh image with no `.info` and no metadata chunks."""

    # A fresh image copies only the pixel buffer; .info / .text are not
    # transferred, and PIL does not back-fill them on save.
    clean = Image.new(img.mode, img.size)
    clean.paste(img)
    return clean


def anonymise(image_bytes: bytes) -> IngestedImage:
    """Strip metadata and return an `IngestedImage`.

    Raises `ValueError` on empty input or undecodable bytes.
    """

    if not image_bytes:
        raise ValueError("image_bytes must not be empty")

    try:
        img = _open_normalised(image_bytes)
    except Exception as exc:
        raise ValueError(f"could not decode image: {exc}") from exc

    clean = _strip(img)
    buf = BytesIO()
    # PNG, no pnginfo, no extra parameters — any ancillary text chunks
    # would have to be passed explicitly, so omitting them strips them.
    clean.save(buf, format="PNG", optimize=False, compress_level=6)
    out = buf.getvalue()

    return IngestedImage(
        bytes=out,
        content_hash=_sha256(out),
        width=clean.size[0],
        height=clean.size[1],
        mode=clean.mode,
    )
