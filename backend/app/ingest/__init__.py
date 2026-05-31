"""Ingest hygiene (T1.8).

`anonymise(image_bytes)` strips EXIF / IPTC / XMP / ICC / PNG-text-chunk
metadata before any other code touches the image. The output is the only
form of the image the rest of the pipeline ever sees, and the content
hash is computed from the **anonymised** bytes (not the raw upload), so
no original-bytes copy lingers anywhere.

Safety invariants enforced here, not by caller discipline:
  * No PII ever persists — the anonymised image is hashed and never
    written to disk.
  * No image bytes ever land in logs (log lines carry only the hash
    prefix).
"""

from .anonymise import IngestedImage, anonymise

__all__ = ["IngestedImage", "anonymise"]
