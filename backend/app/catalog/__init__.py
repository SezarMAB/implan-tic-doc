"""Catalog lookup service.

Reads `catalog_systems` + `lookalike_clusters` + `catalog_components` to
turn a class id (e.g. `stub_a`) into a contract `CatalogRefs` payload:
look-alike system display names, component reference codes, and a
same-origin catalog URL.
"""

from .service import CatalogRefs, CatalogService

__all__ = ["CatalogRefs", "CatalogService"]
