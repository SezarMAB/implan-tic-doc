"""T1.7 — /analyze end-to-end on stub: ingest → infer → gate → templates →
persist (Case + ImplantPrediction + AuditLog)."""

from __future__ import annotations

import io
from pathlib import Path

from sqlalchemy.orm import Session

from app import contract
from app.db.models import AuditLog, Case, ImplantPrediction


def _png_bytes() -> bytes:
    return (
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
        b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\rIDATx\x9cc\xfc\xff"
        b"\xff?\x03\x18\x00\x00\xa6\x01\x01\x0eW\xf8\xb6\x00\x00\x00\x00IEND\xaeB`\x82"
    )


def _session(client) -> Session:
    factory = client.app.state.session_factory
    return factory()


def test_analyze_returns_schema_valid_response(client) -> None:
    resp = client.post(
        "/api/analyze",
        files={"image": ("x.png", io.BytesIO(_png_bytes()), "image/png")},
    )
    assert resp.status_code == 200, resp.text
    body = contract.AnalyzeResponse.model_validate(resp.json())

    poc_banner = "POC — not for clinical use, synthetic data only."
    assert body.research_only is True
    assert body.warning_banner == poc_banner
    assert len(body.implants) >= 1
    for implant in body.implants:
        assert len(implant.predictions) == 3
        assert implant.warning == poc_banner
        assert implant.decision in {
            contract.Decision.confident,
            contract.Decision.review_required,
            contract.Decision.unknown,
        }
        assert implant.explanation
        # explanation must use one of the deterministic templates — the
        # unknown wording surfaces no prediction names.
        if implant.decision == contract.Decision.unknown:
            assert "too low to suggest" in implant.explanation


def test_analyze_persists_case_predictions_and_audit(client) -> None:
    resp = client.post(
        "/api/analyze",
        files={"image": ("x.png", io.BytesIO(_png_bytes()), "image/png")},
    )
    assert resp.status_code == 200
    case_id = resp.json()["case_id"]

    with _session(client) as s:
        case = s.get(Case, __import__("uuid").UUID(case_id))
        assert case is not None
        assert case.content_hash and len(case.content_hash) == 64
        assert case.image_quality in {"acceptable", "warn", "reject"}

        preds = (
            s.query(ImplantPrediction)
            .filter(ImplantPrediction.case_id == case.id)
            .order_by(ImplantPrediction.implant_index)
            .all()
        )
        assert preds, "at least one implant should be persisted"
        for p in preds:
            assert p.decision in {"confident", "review_required", "unknown"}
            assert isinstance(p.predictions, list) and len(p.predictions) == 3

        audits = (
            s.query(AuditLog)
            .filter(AuditLog.entity == "cases")
            .filter(AuditLog.entity_id == str(case.id))
            .all()
        )
        assert len(audits) == 1
        assert audits[0].action == "case.created"
        assert audits[0].details is not None
        assert audits[0].details["implant_count"] == len(preds)


def test_analyze_matched_fixture_lands_confident(client, tmp_path: Path) -> None:
    """Uploading one of the synthetic fixtures verbatim should hit the
    high-confidence stub path and clear the gate."""

    # Lazily generate a small fixture set into a tmp dir and feed the first
    # image back to /analyze. The stub source already loaded from the
    # configured fixtures_dir at startup — but for this test we use the
    # default config which points at the repo fixtures (may not exist on
    # this machine), so we re-init the source against tmp fixtures.
    import sys

    ml_root = Path(__file__).resolve().parents[2] / "ml"
    if str(ml_root) not in sys.path:
        sys.path.insert(0, str(ml_root))
    from fixtures.generate import generate as gen_fixtures

    from app.inference.stub import StubInferenceSource

    out = tmp_path / "fix"
    manifest = gen_fixtures(out_dir=out, count=10, seed=42)
    source = StubInferenceSource(manifest=manifest, fixtures_dir=out)
    # Hot-swap the running app's inference source.
    client.app.state.inference_source = source

    first = manifest.items[0]
    bytes_ = (out / first.filename).read_bytes()
    resp = client.post(
        "/api/analyze",
        files={"image": (first.filename, io.BytesIO(bytes_), "image/png")},
    )
    assert resp.status_code == 200
    body = contract.AnalyzeResponse.model_validate(resp.json())
    assert body.image_quality == "acceptable"
    assert body.implants
    # High-confidence stub puts the true class on top with prob > the
    # configured threshold; gate should NOT report 'unknown'.
    for implant in body.implants:
        assert implant.decision != contract.Decision.unknown


def test_analyze_rejects_bad_mime(client) -> None:
    resp = client.post(
        "/api/analyze",
        files={"image": ("x.gif", io.BytesIO(_png_bytes()), "image/gif")},
    )
    assert resp.status_code == 415


def test_analyze_rejects_empty(client) -> None:
    resp = client.post(
        "/api/analyze",
        files={"image": ("x.png", io.BytesIO(b""), "image/png")},
    )
    assert resp.status_code == 400


def test_analyze_rejects_oversized(client, settings) -> None:
    too_big = b"\x00" * (settings.max_image_bytes + 1)
    resp = client.post(
        "/api/analyze",
        files={"image": ("big.png", io.BytesIO(too_big), "image/png")},
    )
    assert resp.status_code == 413


def test_analyze_returns_unique_case_ids_across_repeat_uploads(client) -> None:
    ids = set()
    for _ in range(3):
        resp = client.post(
            "/api/analyze",
            files={"image": ("x.png", io.BytesIO(_png_bytes()), "image/png")},
        )
        assert resp.status_code == 200
        ids.add(resp.json()["case_id"])
    assert len(ids) == 3
