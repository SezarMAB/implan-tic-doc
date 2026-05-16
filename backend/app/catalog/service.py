"""Catalog lookup — pure DB queries, no decisions / no text generation."""

from __future__ import annotations

from dataclasses import dataclass, field

from sqlalchemy.orm import Session

from app.db.models import CatalogComponent, CatalogSystem, LookalikeCluster


@dataclass(frozen=True)
class CatalogRefs:
    look_alikes: list[str] = field(default_factory=list)
    component_refs: list[str] = field(default_factory=list)
    catalog_url: str | None = None


class CatalogService:
    """Thin DB-backed catalog. One DB session per call; no implicit cache."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def refs_for(self, class_id: str) -> CatalogRefs:
        system = self._session.get(CatalogSystem, class_id)
        if system is None:
            return CatalogRefs(catalog_url=None)

        look_alikes: list[str] = []
        if system.lookalike_cluster_id is not None:
            cluster = self._session.get(LookalikeCluster, system.lookalike_cluster_id)
            if cluster is not None:
                for sibling_id in cluster.member_system_ids:
                    if sibling_id == class_id:
                        continue
                    sibling = self._session.get(CatalogSystem, sibling_id)
                    if sibling is not None:
                        look_alikes.append(f"{sibling.manufacturer} {sibling.system}")

        component_refs = [
            comp.id
            for comp in self._session.query(CatalogComponent)
            .filter(CatalogComponent.system_id == class_id)
            .order_by(CatalogComponent.id)
            .all()
        ]

        return CatalogRefs(
            look_alikes=look_alikes,
            component_refs=component_refs,
            catalog_url=f"/api/catalog/systems/{class_id}",
        )
