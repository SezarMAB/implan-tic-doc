"""SQLAlchemy 2.0 ORM models for the POC.

All time columns are timezone-aware UTC. All UUID columns use SQLA 2.0's
cross-dialect `Uuid` type (native on PostgreSQL, CHAR(32) on SQLite). JSON
columns hold ranked predictions and corrected-label payloads verbatim from
the API contract.

Append-only tables (`feedback_events`, `audit_log`) reject UPDATE / DELETE
at the ORM session level (see `install_append_only_guard`). The guard is a
runtime safety net; production deployments can additionally lock these
tables down at the SQL level.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import (
    JSON,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Uuid,
    event,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship


def _utcnow() -> datetime:
    return datetime.now(UTC)


class Base(DeclarativeBase):
    """Single declarative base used by Alembic autogenerate."""


# ---------------------------------------------------------------------------
# Catalog
# ---------------------------------------------------------------------------


class LookalikeCluster(Base):
    __tablename__ = "lookalike_clusters"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    member_system_ids: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)

    systems: Mapped[list[CatalogSystem]] = relationship(
        back_populates="lookalike_cluster", lazy="selectin"
    )


class CatalogSystem(Base):
    __tablename__ = "catalog_systems"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    manufacturer: Mapped[str] = mapped_column(String(128), nullable=False)
    system: Mapped[str] = mapped_column(String(128), nullable=False)
    connection: Mapped[str] = mapped_column(String(64), nullable=False)
    lookalike_cluster_id: Mapped[str | None] = mapped_column(
        ForeignKey("lookalike_clusters.id", ondelete="SET NULL"),
        nullable=True,
    )

    lookalike_cluster: Mapped[LookalikeCluster | None] = relationship(
        back_populates="systems", lazy="joined"
    )
    components: Mapped[list[CatalogComponent]] = relationship(
        back_populates="system", cascade="all, delete-orphan", lazy="selectin"
    )


class CatalogComponent(Base):
    __tablename__ = "catalog_components"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    system_id: Mapped[str] = mapped_column(
        ForeignKey("catalog_systems.id", ondelete="CASCADE"), nullable=False, index=True
    )
    description: Mapped[str] = mapped_column(String(256), nullable=False)

    system: Mapped[CatalogSystem] = relationship(back_populates="components")


# ---------------------------------------------------------------------------
# Model versions
# ---------------------------------------------------------------------------


class ModelVersion(Base):
    __tablename__ = "model_versions"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    detector: Mapped[str] = mapped_column(String(64), nullable=False)
    classifier: Mapped[str] = mapped_column(String(64), nullable=False)
    source: Mapped[str] = mapped_column(String(16), nullable=False)  # 'stub' | 'real'
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )


# ---------------------------------------------------------------------------
# Case + predictions
# ---------------------------------------------------------------------------


class Case(Base):
    __tablename__ = "cases"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    # POC has no auth; user_email is nullable so we can attribute later.
    user_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    # NOT unique — same image uploaded twice creates two distinct cases
    # (each `/analyze` call is a fresh audit event).
    content_hash: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    image_quality: Mapped[str] = mapped_column(String(16), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False)
    model_version_id: Mapped[str] = mapped_column(
        ForeignKey("model_versions.id", ondelete="RESTRICT"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )

    predictions: Mapped[list[ImplantPrediction]] = relationship(
        back_populates="case",
        cascade="all, delete-orphan",
        order_by="ImplantPrediction.implant_index",
        lazy="selectin",
    )
    model_version: Mapped[ModelVersion] = relationship(lazy="joined")


class ImplantPrediction(Base):
    __tablename__ = "implant_predictions"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    case_id: Mapped[UUID] = mapped_column(
        ForeignKey("cases.id", ondelete="CASCADE"), nullable=False, index=True
    )
    implant_index: Mapped[int] = mapped_column(Integer, nullable=False)
    box_x1: Mapped[int] = mapped_column(Integer, nullable=False)
    box_y1: Mapped[int] = mapped_column(Integer, nullable=False)
    box_x2: Mapped[int] = mapped_column(Integer, nullable=False)
    box_y2: Mapped[int] = mapped_column(Integer, nullable=False)
    decision: Mapped[str] = mapped_column(String(32), nullable=False)
    explanation: Mapped[str] = mapped_column(String(1024), nullable=False)
    # Verbatim top-3 ranked predictions from the contract — JSON for portability.
    predictions: Mapped[list[dict[str, Any]]] = mapped_column(JSON, nullable=False)
    look_alikes: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    component_refs: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    # FK enforcement — per task plan, predictions → model_versions is the
    # provenance chain auditors want to follow.
    model_version_id: Mapped[str] = mapped_column(
        ForeignKey("model_versions.id", ondelete="RESTRICT"), nullable=False
    )

    case: Mapped[Case] = relationship(back_populates="predictions")
    model_version: Mapped[ModelVersion] = relationship(lazy="joined")


# ---------------------------------------------------------------------------
# Append-only logs
# ---------------------------------------------------------------------------


class FeedbackEvent(Base):
    __tablename__ = "feedback_events"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    case_id: Mapped[UUID] = mapped_column(
        ForeignKey("cases.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    implant_index: Mapped[int] = mapped_column(Integer, nullable=False)
    verdict: Mapped[str] = mapped_column(String(16), nullable=False)
    corrected_label: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    user_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )


class AuditLog(Base):
    __tablename__ = "audit_log"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ts: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False, index=True
    )
    actor: Mapped[str] = mapped_column(String(255), nullable=False)
    action: Mapped[str] = mapped_column(String(64), nullable=False)
    entity: Mapped[str] = mapped_column(String(64), nullable=False)
    entity_id: Mapped[str] = mapped_column(String(64), nullable=False)
    details: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)


# ---------------------------------------------------------------------------
# Append-only guard
# ---------------------------------------------------------------------------


_APPEND_ONLY = {AuditLog, FeedbackEvent}


class AppendOnlyError(RuntimeError):
    """Raised when an UPDATE or DELETE is attempted on an append-only table."""


def _block_mutations(session: Session, _flush_context: object, _instances: object) -> None:
    for obj in session.dirty:
        if type(obj) in _APPEND_ONLY:
            raise AppendOnlyError(
                f"{type(obj).__tablename__} is append-only — UPDATEs are not allowed"
            )
    for obj in session.deleted:
        if type(obj) in _APPEND_ONLY:
            raise AppendOnlyError(
                f"{type(obj).__tablename__} is append-only — DELETEs are not allowed"
            )


def install_append_only_guard(session_or_factory: object) -> None:
    """Attach the append-only guard to a Session class or a sessionmaker.

    Idempotent — calling twice is a no-op (SQLAlchemy de-duplicates by
    function identity for the `propagate=True` listener).
    """

    event.listen(session_or_factory, "before_flush", _block_mutations, propagate=True)
