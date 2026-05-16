"""initial schema — POC

Revision ID: 0001_initial
Revises:
Create Date: 2026-05-16
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision: str = "0001_initial"
down_revision: str | None = None
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.create_table(
        "lookalike_clusters",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("member_system_ids", sa.JSON(), nullable=False),
    )

    op.create_table(
        "catalog_systems",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("manufacturer", sa.String(length=128), nullable=False),
        sa.Column("system", sa.String(length=128), nullable=False),
        sa.Column("connection", sa.String(length=64), nullable=False),
        sa.Column(
            "lookalike_cluster_id",
            sa.String(length=64),
            sa.ForeignKey("lookalike_clusters.id", ondelete="SET NULL"),
            nullable=True,
        ),
    )

    op.create_table(
        "catalog_components",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column(
            "system_id",
            sa.String(length=64),
            sa.ForeignKey("catalog_systems.id", ondelete="CASCADE"),
            nullable=False,
            index=True,
        ),
        sa.Column("description", sa.String(length=256), nullable=False),
    )

    op.create_table(
        "model_versions",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("detector", sa.String(length=64), nullable=False),
        sa.Column("classifier", sa.String(length=64), nullable=False),
        sa.Column("source", sa.String(length=16), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "cases",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("user_email", sa.String(length=255), nullable=True),
        sa.Column("content_hash", sa.String(length=64), nullable=False, unique=True, index=True),
        sa.Column("image_quality", sa.String(length=16), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column(
            "model_version_id",
            sa.String(length=64),
            sa.ForeignKey("model_versions.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "implant_predictions",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "case_id",
            sa.Uuid(),
            sa.ForeignKey("cases.id", ondelete="CASCADE"),
            nullable=False,
            index=True,
        ),
        sa.Column("implant_index", sa.Integer(), nullable=False),
        sa.Column("box_x1", sa.Integer(), nullable=False),
        sa.Column("box_y1", sa.Integer(), nullable=False),
        sa.Column("box_x2", sa.Integer(), nullable=False),
        sa.Column("box_y2", sa.Integer(), nullable=False),
        sa.Column("decision", sa.String(length=32), nullable=False),
        sa.Column("explanation", sa.String(length=1024), nullable=False),
        sa.Column("predictions", sa.JSON(), nullable=False),
        sa.Column("look_alikes", sa.JSON(), nullable=False),
        sa.Column("component_refs", sa.JSON(), nullable=False),
        sa.Column(
            "model_version_id",
            sa.String(length=64),
            sa.ForeignKey("model_versions.id", ondelete="RESTRICT"),
            nullable=False,
        ),
    )

    op.create_table(
        "feedback_events",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "case_id",
            sa.Uuid(),
            sa.ForeignKey("cases.id", ondelete="RESTRICT"),
            nullable=False,
            index=True,
        ),
        sa.Column("implant_index", sa.Integer(), nullable=False),
        sa.Column("verdict", sa.String(length=16), nullable=False),
        sa.Column("corrected_label", sa.JSON(), nullable=True),
        sa.Column("user_email", sa.String(length=255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "audit_log",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("ts", sa.DateTime(timezone=True), nullable=False, index=True),
        sa.Column("actor", sa.String(length=255), nullable=False),
        sa.Column("action", sa.String(length=64), nullable=False),
        sa.Column("entity", sa.String(length=64), nullable=False),
        sa.Column("entity_id", sa.String(length=64), nullable=False),
        sa.Column("details", sa.JSON(), nullable=True),
    )


def downgrade() -> None:
    op.drop_table("audit_log")
    op.drop_table("feedback_events")
    op.drop_table("implant_predictions")
    op.drop_table("cases")
    op.drop_table("model_versions")
    op.drop_table("catalog_components")
    op.drop_table("catalog_systems")
    op.drop_table("lookalike_clusters")
