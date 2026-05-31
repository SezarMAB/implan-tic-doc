"""Catalog seed for the POC.

Idempotent: re-running `make seed` does NOT duplicate rows. Drives off the
synthetic-fixture `CLASSES` so the catalog the backend serves matches what
the stub `InferenceSource` returns.
"""

from __future__ import annotations

import sys
from pathlib import Path

from sqlalchemy.orm import Session

# Resolve ml/fixtures regardless of cwd — this module runs from both CLI
# (`python -m app.db.seed`) and pytest (which adds repo paths differently).
_ML_ROOT = Path(__file__).resolve().parents[3] / "ml"
if str(_ML_ROOT) not in sys.path:
    sys.path.insert(0, str(_ML_ROOT))

from fixtures.manifest import CLASSES  # noqa: E402

from .models import (  # noqa: E402
    CatalogComponent,
    CatalogSystem,
    LookalikeCluster,
    ModelVersion,
)

# Initial stub model version row — keeps the FK chain in
# `cases.model_version_id` and `implant_predictions.model_version_id`
# satisfiable from day one.
STUB_MODEL_VERSION_ID = "stub-yolo11-v0+effnetv2-v0"


def _seed_lookalike_clusters(session: Session) -> dict[str, LookalikeCluster]:
    """Group the 5 fixture classes by `connection` family. Same-family systems
    look alike on a radiograph (this is the real-world failure mode the
    'unknown' decision is designed to surface).
    """

    by_connection: dict[str, list[str]] = {}
    for cls in CLASSES:
        by_connection.setdefault(cls.connection, []).append(cls.id)

    out: dict[str, LookalikeCluster] = {}
    for connection, member_ids in by_connection.items():
        if len(member_ids) < 2:
            continue
        cluster_id = f"cluster_{connection.replace(' ', '_')}"
        cluster = session.get(LookalikeCluster, cluster_id)
        if cluster is None:
            cluster = LookalikeCluster(
                id=cluster_id,
                name=f"{connection} family",
                member_system_ids=list(member_ids),
            )
            session.add(cluster)
        else:
            cluster.member_system_ids = list(member_ids)
        out[connection] = cluster
    session.flush()
    return out


def _seed_catalog_systems(
    session: Session, clusters_by_connection: dict[str, LookalikeCluster]
) -> None:
    for cls in CLASSES:
        existing = session.get(CatalogSystem, cls.id)
        cluster = clusters_by_connection.get(cls.connection)
        if existing is None:
            session.add(
                CatalogSystem(
                    id=cls.id,
                    manufacturer=cls.manufacturer,
                    system=cls.system,
                    connection=cls.connection,
                    lookalike_cluster_id=cluster.id if cluster else None,
                )
            )
        else:
            existing.manufacturer = cls.manufacturer
            existing.system = cls.system
            existing.connection = cls.connection
            existing.lookalike_cluster_id = cluster.id if cluster else None


def _seed_catalog_components(session: Session) -> None:
    # Two placeholder component refs per system so the lookup-by-system query
    # exercises a 1-N join.
    for cls in CLASSES:
        for ref in ("FIX-001", "ABT-001"):
            comp_id = f"{cls.id.upper()}-{ref}"
            if session.get(CatalogComponent, comp_id) is None:
                session.add(
                    CatalogComponent(
                        id=comp_id,
                        system_id=cls.id,
                        description=f"{cls.manufacturer} {cls.system} {ref}",
                    )
                )


def _seed_model_version(session: Session) -> None:
    if session.get(ModelVersion, STUB_MODEL_VERSION_ID) is None:
        session.add(
            ModelVersion(
                id=STUB_MODEL_VERSION_ID,
                detector="yolo11-stub-v0",
                classifier="effnetv2-stub-v0",
                source="stub",
            )
        )


def seed_catalog(session: Session) -> None:
    """Idempotent catalog seed. Safe to re-run."""

    clusters = _seed_lookalike_clusters(session)
    _seed_catalog_systems(session, clusters)
    _seed_catalog_components(session)
    _seed_model_version(session)
    session.flush()


def _main() -> int:
    from app.config import get_settings

    from .engine import create_engine_from_url, session_factory

    settings = get_settings()
    engine = create_engine_from_url(settings.database_url)
    from .models import Base

    Base.metadata.create_all(bind=engine)
    factory = session_factory(engine)
    with factory() as session:
        seed_catalog(session)
        session.commit()
    print(f"[seed] catalog seeded at {settings.database_url}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
