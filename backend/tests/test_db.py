"""T1.4 — SQLite schema, FK enforcement, append-only guard, seed."""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import pytest
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError

from app.db import (
    AuditLog,
    Base,
    Case,
    CatalogComponent,
    CatalogSystem,
    FeedbackEvent,
    ImplantPrediction,
    LookalikeCluster,
    ModelVersion,
    create_engine_from_url,
    seed_catalog,
    session_factory,
)
from app.db.models import AppendOnlyError
from app.db.seed import STUB_MODEL_VERSION_ID


@pytest.fixture
def db(tmp_path: Path):
    url = f"sqlite:///{tmp_path / 'test.db'}"
    engine = create_engine_from_url(url)
    Base.metadata.create_all(bind=engine)
    factory = session_factory(engine)
    yield factory
    engine.dispose()


@pytest.fixture
def seeded(db):
    with db() as s:
        seed_catalog(s)
        s.commit()
    return db


def test_metadata_has_all_eight_tables(db) -> None:
    inspector = inspect(db.kw["bind"])
    tables = set(inspector.get_table_names())
    expected = {
        "audit_log",
        "cases",
        "catalog_components",
        "catalog_systems",
        "feedback_events",
        "implant_predictions",
        "lookalike_clusters",
        "model_versions",
    }
    assert expected.issubset(tables), tables


def test_sqlite_foreign_keys_pragma_on(db) -> None:
    with db() as s:
        result = s.execute(text("PRAGMA foreign_keys")).scalar_one()
        assert result == 1


def test_seed_populates_five_catalog_systems(seeded) -> None:
    with seeded() as s:
        systems = s.query(CatalogSystem).all()
        assert len(systems) == 5
        assert {sys_.id for sys_ in systems} == {f"stub_{x}" for x in "abcde"}

        clusters = s.query(LookalikeCluster).all()
        assert clusters, "expected at least one lookalike cluster"
        for cluster in clusters:
            assert len(cluster.member_system_ids) >= 2

        components = s.query(CatalogComponent).all()
        assert len(components) == 10  # 2 per system.

        mv = s.get(ModelVersion, STUB_MODEL_VERSION_ID)
        assert mv is not None and mv.source == "stub"


def test_seed_is_idempotent(db) -> None:
    with db() as s:
        seed_catalog(s)
        s.commit()
    with db() as s:
        seed_catalog(s)
        s.commit()
    with db() as s:
        assert s.query(CatalogSystem).count() == 5
        assert s.query(CatalogComponent).count() == 10
        assert s.query(LookalikeCluster).count() >= 1
        assert s.query(ModelVersion).count() == 1


def test_fk_predictions_to_model_versions_enforced(seeded) -> None:
    """The contract requires implant_predictions → model_versions to be
    enforced; this is the auditor-facing provenance chain."""

    with seeded() as s:
        # Create a Case first (needs a model_version_id).
        case = Case(
            id=uuid4(),
            content_hash="a" * 64,
            image_quality="acceptable",
            status="ok",
            model_version_id=STUB_MODEL_VERSION_ID,
            created_at=datetime.now(UTC),
        )
        s.add(case)
        s.flush()

        # Now insert a prediction with a deliberately bogus model_version_id.
        bad = ImplantPrediction(
            case_id=case.id,
            implant_index=0,
            box_x1=0,
            box_y1=0,
            box_x2=1,
            box_y2=1,
            decision="unknown",
            explanation="x",
            predictions=[],
            look_alikes=[],
            component_refs=[],
            model_version_id="does-not-exist",
        )
        s.add(bad)
        with pytest.raises(IntegrityError):
            s.flush()
        s.rollback()


def test_fk_cases_to_model_versions_enforced(seeded) -> None:
    with seeded() as s:
        case = Case(
            id=uuid4(),
            content_hash="b" * 64,
            image_quality="acceptable",
            status="ok",
            model_version_id="does-not-exist",
            created_at=datetime.now(UTC),
        )
        s.add(case)
        with pytest.raises(IntegrityError):
            s.flush()
        s.rollback()


def test_content_hash_not_unique_each_upload_is_a_fresh_case(seeded) -> None:
    """Duplicate uploads are two separate audit events (POC chose non-unique
    content_hash so the user can re-upload without surprises)."""

    with seeded() as s:
        c1 = Case(
            id=uuid4(),
            content_hash="dup" + "0" * 61,
            image_quality="acceptable",
            status="ok",
            model_version_id=STUB_MODEL_VERSION_ID,
            created_at=datetime.now(UTC),
        )
        c2 = Case(
            id=uuid4(),
            content_hash="dup" + "0" * 61,
            image_quality="acceptable",
            status="ok",
            model_version_id=STUB_MODEL_VERSION_ID,
            created_at=datetime.now(UTC),
        )
        s.add_all([c1, c2])
        s.flush()  # must NOT raise.


def test_audit_log_append_only_blocks_update(db) -> None:
    with db() as s:
        row = AuditLog(
            actor="test",
            action="case.created",
            entity="cases",
            entity_id=str(uuid4()),
            details={"k": "v"},
            ts=datetime.now(UTC),
        )
        s.add(row)
        s.commit()

        row.action = "case.tampered"
        with pytest.raises(AppendOnlyError):
            s.commit()
        s.rollback()


def test_audit_log_append_only_blocks_delete(db) -> None:
    with db() as s:
        row = AuditLog(
            actor="test",
            action="x",
            entity="y",
            entity_id="z",
            ts=datetime.now(UTC),
        )
        s.add(row)
        s.commit()
        s.delete(row)
        with pytest.raises(AppendOnlyError):
            s.commit()
        s.rollback()


def test_feedback_events_append_only(seeded) -> None:
    with seeded() as s:
        case = Case(
            id=uuid4(),
            content_hash="f" * 64,
            image_quality="acceptable",
            status="ok",
            model_version_id=STUB_MODEL_VERSION_ID,
            created_at=datetime.now(UTC),
        )
        s.add(case)
        s.flush()
        fe = FeedbackEvent(
            case_id=case.id,
            implant_index=0,
            verdict="correct",
            created_at=datetime.now(UTC),
        )
        s.add(fe)
        s.commit()
        fe.verdict = "wrong"
        with pytest.raises(AppendOnlyError):
            s.commit()
        s.rollback()


def test_alembic_upgrade_head_clean(tmp_path: Path) -> None:
    """Acceptance: migrations apply clean from zero against a fresh SQLite."""

    db_path = tmp_path / "alembic.db"
    repo_root = Path(__file__).resolve().parents[1]
    env = {
        "IMPLANTIC_DATABASE_URL": f"sqlite:///{db_path}",
        "PATH": __import__("os").environ.get("PATH", ""),
    }
    result = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=str(repo_root),
        env={**__import__("os").environ, **env},
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
    assert db_path.is_file()

    # Sanity: inspect the freshly-migrated DB.
    engine = create_engine_from_url(f"sqlite:///{db_path}")
    inspector = inspect(engine)
    assert "model_versions" in inspector.get_table_names()


def test_predictions_json_roundtrip(seeded) -> None:
    with seeded() as s:
        case = Case(
            id=uuid4(),
            content_hash="r" * 64,
            image_quality="acceptable",
            status="ok",
            model_version_id=STUB_MODEL_VERSION_ID,
            created_at=datetime.now(UTC),
        )
        s.add(case)
        s.flush()
        pred_payload = [
            {
                "manufacturer": "Stub A",
                "system": "S A",
                "connection": "internal hex",
                "confidence": 0.72,
            },
            {
                "manufacturer": "Stub B",
                "system": "S B",
                "connection": "internal hex",
                "confidence": 0.20,
            },
            {
                "manufacturer": "Stub C",
                "system": "S C",
                "connection": "conical",
                "confidence": 0.08,
            },
        ]
        s.add(
            ImplantPrediction(
                case_id=case.id,
                implant_index=0,
                box_x1=10,
                box_y1=20,
                box_x2=30,
                box_y2=40,
                decision="review_required",
                explanation="x",
                predictions=pred_payload,
                look_alikes=["Stub B"],
                component_refs=["STUB_A-FIX-001"],
                model_version_id=STUB_MODEL_VERSION_ID,
            )
        )
        s.commit()
        reloaded = s.query(ImplantPrediction).one()
        # JSON round-trip survives intact.
        assert json.loads(json.dumps(reloaded.predictions)) == pred_payload
        assert reloaded.look_alikes == ["Stub B"]
