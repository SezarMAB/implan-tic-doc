"""T1.8 — Ingest hygiene: strip metadata, hash only.

Acceptance:
  * EXIF tags on a JPEG upload are absent from the anonymised output.
  * PNG textual / iTXt / tEXt chunks are absent.
  * The content hash is sha256 of the anonymised bytes.
  * Empty / undecodable input is rejected.
  * No image bytes appear in log capture.
"""

from __future__ import annotations

import io
import logging

import pytest
from PIL import Image

from app.ingest import IngestedImage, anonymise


def _jpeg_with_exif() -> bytes:
    img = Image.new("RGB", (32, 32), color=(180, 20, 20))
    exif = img.getexif()
    # tag 0x010F = Make, 0x0110 = Model, 0x9286 = UserComment
    exif[0x010F] = "TestMaker"
    exif[0x0110] = "TestModel"
    exif[0x9286] = "secret user note"
    buf = io.BytesIO()
    img.save(buf, format="JPEG", exif=exif.tobytes(), quality=92)
    return buf.getvalue()


def _png_with_text_chunk() -> bytes:
    from PIL.PngImagePlugin import PngInfo

    img = Image.new("L", (32, 32), color=80)
    meta = PngInfo()
    meta.add_text("Author", "Jane Doe")
    meta.add_text("Comment", "patient X 2026-01-01")
    buf = io.BytesIO()
    img.save(buf, format="PNG", pnginfo=meta)
    return buf.getvalue()


def test_exif_stripped_from_jpeg() -> None:
    raw = _jpeg_with_exif()
    # Sanity-check the input actually had EXIF.
    src = Image.open(io.BytesIO(raw))
    assert src.getexif().get(0x010F) == "TestMaker"

    out = anonymise(raw)
    assert isinstance(out, IngestedImage)
    assert out.bytes != raw  # re-encoded
    cleaned = Image.open(io.BytesIO(out.bytes))
    exif = cleaned.getexif()
    assert exif.get(0x010F) is None
    assert exif.get(0x0110) is None
    assert "secret user note" not in out.bytes.decode("latin-1", errors="replace")


def test_png_text_chunks_stripped() -> None:
    raw = _png_with_text_chunk()
    # Sanity: the input has the text chunks.
    src = Image.open(io.BytesIO(raw))
    assert src.text.get("Author") == "Jane Doe"

    out = anonymise(raw)
    cleaned = Image.open(io.BytesIO(out.bytes))
    assert getattr(cleaned, "text", {}) == {}
    # And the smuggled PII string is not anywhere in the new container.
    assert b"Jane Doe" not in out.bytes
    assert b"patient X" not in out.bytes


def test_content_hash_is_of_anonymised_bytes() -> None:
    import hashlib

    out = anonymise(_jpeg_with_exif())
    assert out.content_hash == hashlib.sha256(out.bytes).hexdigest()


def test_anonymise_is_deterministic_per_input() -> None:
    raw = _jpeg_with_exif()
    a = anonymise(raw)
    b = anonymise(raw)
    assert a.bytes == b.bytes
    assert a.content_hash == b.content_hash


def test_anonymise_idempotent_on_anonymised_input() -> None:
    raw = _jpeg_with_exif()
    first = anonymise(raw)
    second = anonymise(first.bytes)
    # Re-anonymising clean bytes must be a fixed point.
    assert first.bytes == second.bytes
    assert first.content_hash == second.content_hash


def test_empty_input_rejected() -> None:
    with pytest.raises(ValueError):
        anonymise(b"")


def test_garbage_input_rejected() -> None:
    with pytest.raises(ValueError):
        anonymise(b"not an image, at all")


def test_dimensions_and_mode_surfaced() -> None:
    out = anonymise(_jpeg_with_exif())
    assert (out.width, out.height) == (32, 32)
    assert out.mode in {"RGB", "L"}


def test_no_image_bytes_in_pipeline_logs(client, caplog: pytest.LogCaptureFixture) -> None:
    """Run /analyze through the full pipeline and verify the captured
    log records carry only metadata (hash prefix, byte count) — never
    raw image bytes."""

    caplog.set_level(logging.INFO)
    raw = _jpeg_with_exif()
    resp = client.post(
        "/api/analyze",
        files={"image": ("x.jpg", io.BytesIO(raw), "image/jpeg")},
    )
    assert resp.status_code == 200

    # No log record should embed the raw image bytes nor any EXIF strings.
    rendered = " ".join(rec.getMessage() for rec in caplog.records)
    assert b"\xff\xd8\xff" not in rendered.encode("latin-1", errors="replace")
    assert "TestMaker" not in rendered
    assert "secret user note" not in rendered


def test_pipeline_persists_hash_of_anonymised_bytes(client) -> None:
    """Round-trip: /analyze receives a JPEG with EXIF; the case_id's
    Case.content_hash must equal sha256 of the anonymised PNG bytes."""

    from uuid import UUID

    from app.db.models import Case

    raw = _jpeg_with_exif()
    expected = anonymise(raw).content_hash

    resp = client.post(
        "/api/analyze",
        files={"image": ("x.jpg", io.BytesIO(raw), "image/jpeg")},
    )
    assert resp.status_code == 200
    case_id = UUID(resp.json()["case_id"])

    with client.app.state.session_factory() as s:
        case = s.get(Case, case_id)
        assert case is not None
        assert case.content_hash == expected
