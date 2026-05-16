"""SQLAlchemy engine / session factory helpers.

Why a wrapper: the POC uses SQLite. SQLite needs `PRAGMA foreign_keys=ON`
at connection time to actually enforce the FKs the models declare. This
module installs that pragma via a connect-listener so all consumers
(`/api/*`, Alembic migrations, tests) behave identically.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from .models import install_append_only_guard


def _enable_sqlite_foreign_keys(engine: Engine) -> None:
    if engine.dialect.name != "sqlite":
        return

    @event.listens_for(engine, "connect")
    def _set_pragma(dbapi_connection: object, _: object) -> None:
        cursor = dbapi_connection.cursor()  # type: ignore[attr-defined]
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


def create_engine_from_url(url: str, *, echo: bool = False) -> Engine:
    """Create an Engine with sensible POC defaults."""

    engine = create_engine(
        url,
        echo=echo,
        future=True,
        # SQLite needs same-thread relaxed for FastAPI's threadpool workers.
        connect_args={"check_same_thread": False} if url.startswith("sqlite") else {},
    )
    _enable_sqlite_foreign_keys(engine)
    return engine


def session_factory(engine: Engine) -> sessionmaker[Session]:
    factory: sessionmaker[Session] = sessionmaker(
        bind=engine, autoflush=False, autocommit=False, expire_on_commit=False
    )
    install_append_only_guard(factory)
    return factory


@contextmanager
def session_scope(factory: sessionmaker[Session]) -> Iterator[Session]:
    """Convenience context manager — commits on success, rolls back on exception."""

    session = factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
