"""FastAPI application factory (POC build).

Builds the engine, session factory, and stub `InferenceSource` once at
startup and stashes them on `app.state`. Per-request dependencies in
`app.api.dependencies` read from `app.state`.

POC posture: no auth, single user, localhost only. The `/auth/login` shape
remains in `shared/contract/openapi.yaml` as reserved for a future MVP
build; the POC backend deliberately does not mount it.
"""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import analyze, cases, feedback, health
from app.config import Settings, get_settings
from app.db.engine import create_engine_from_url, session_factory
from app.db.models import Base, CatalogSystem
from app.db.seed import seed_catalog
from app.inference.stub import load_stub_inference_source
from app.logging import configure_logging, get_logger


def _error_payload(
    error: str, message: str, details: dict[str, Any] | None = None
) -> dict[str, Any]:
    body: dict[str, Any] = {"error": error, "message": message}
    if details is not None:
        body["details"] = details
    return body


def _bootstrap_db(
    settings: Settings,
) -> tuple[object, object]:
    """Create engine + factory and ensure the schema + catalog are ready.

    Uses `Base.metadata.create_all` so a fresh `poc.db` is usable from
    `make dev` without a manual `make migrate`. Alembic is still the
    source of truth for migration history (see `alembic/`).
    """

    engine = create_engine_from_url(settings.database_url)
    Base.metadata.create_all(bind=engine)
    factory = session_factory(engine)
    with factory() as session:
        if session.query(CatalogSystem).count() == 0:
            seed_catalog(session)
            session.commit()
    return engine, factory


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    configure_logging(dev=False)
    log = get_logger("app")

    engine, factory = _bootstrap_db(settings)
    inference_source = load_stub_inference_source(
        manifest_path=settings.fixtures_manifest_path,
        fixtures_dir=settings.fixtures_dir,
    )

    app = FastAPI(
        title="Implantic API",
        version=settings.version,
        docs_url="/api/docs",
        redoc_url=None,
        openapi_url="/api/openapi.json",
    )
    app.state.engine = engine
    app.state.session_factory = factory
    app.state.inference_source = inference_source

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
    )

    app.include_router(health.router, prefix="/api")
    app.include_router(analyze.router, prefix="/api")
    app.include_router(feedback.router, prefix="/api")
    app.include_router(cases.router, prefix="/api")

    @app.exception_handler(HTTPException)
    async def _http_exc_handler(_: Request, exc: HTTPException) -> JSONResponse:
        if isinstance(exc.detail, dict) and "error" in exc.detail and "message" in exc.detail:
            payload = exc.detail
        else:
            payload = _error_payload(error="http_error", message=str(exc.detail))
        return JSONResponse(status_code=exc.status_code, content=payload, headers=exc.headers)

    @app.exception_handler(RequestValidationError)
    async def _validation_exc_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content=_error_payload(
                error="invalid_request",
                message="Request failed schema validation.",
                details={"errors": exc.errors()},
            ),
        )

    log.info(
        "app.start",
        version=settings.version,
        inference_source=settings.inference_source,
        db=settings.database_url,
    )
    return app


app = create_app()
