"""Database layer — SQLAlchemy 2.0 ORM, Alembic migrations, seed.

POC: targets SQLite (`poc.db`). Models use cross-dialect types
(`Uuid`, `JSON`, `DateTime(timezone=True)`) so a future MVP can swap to
PostgreSQL by changing `IMPLANTIC_DATABASE_URL` without rewriting models.

Append-only invariant: `feedback_events` and `audit_log` reject UPDATE /
DELETE via a SQLAlchemy session event (see `models.install_append_only_guard`).
"""

from .engine import create_engine_from_url, session_factory
from .models import (
    AuditLog,
    Base,
    Case,
    CatalogComponent,
    CatalogSystem,
    FeedbackEvent,
    ImplantPrediction,
    LookalikeCluster,
    ModelVersion,
    install_append_only_guard,
)
from .seed import seed_catalog

__all__ = [
    "AuditLog",
    "Base",
    "Case",
    "CatalogComponent",
    "CatalogSystem",
    "FeedbackEvent",
    "ImplantPrediction",
    "LookalikeCluster",
    "ModelVersion",
    "create_engine_from_url",
    "install_append_only_guard",
    "seed_catalog",
    "session_factory",
]
