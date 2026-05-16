"""FastAPI request-scoped dependencies.

Engine, session-factory, and the stub `InferenceSource` are built once at
startup (see `app.main.create_app`) and stashed on `app.state`. Per-request
deps just open / close a session and re-use the in-memory inference source.
"""

from __future__ import annotations

from collections.abc import Iterator

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.catalog import CatalogService
from app.db.engine import session_scope
from app.inference.interface import InferenceSource


def get_session(request: Request) -> Iterator[Session]:
    factory = request.app.state.session_factory
    with session_scope(factory) as session:
        yield session


def get_inference_source(request: Request) -> InferenceSource:
    src: InferenceSource = request.app.state.inference_source
    return src


def get_catalog_service(session: Session = Depends(get_session)) -> CatalogService:
    return CatalogService(session)
