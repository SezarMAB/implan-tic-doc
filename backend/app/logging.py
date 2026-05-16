"""Structured logging via structlog.

JSON renderer in production, key-value renderer in dev. Bound context lives on
the structlog context vars so each request can attach `case_id`, `user_email`,
etc. without threading them by hand.

Safety: log lines MUST NOT include image bytes, raw upload paths, or any PII.
Only `case_id` (uuid) and `content_hash` (sha256 prefix) ever land in logs.
"""

from __future__ import annotations

import logging
import sys
from typing import Any

import structlog


def configure_logging(*, dev: bool = False) -> None:
    """Wire structlog + the stdlib logger to one renderer."""

    processors: list[Any] = [
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
    ]
    if dev:
        processors.append(structlog.dev.ConsoleRenderer())
    else:
        processors.append(structlog.processors.JSONRenderer())

    structlog.configure(
        processors=processors,
        wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(file=sys.stdout),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str | None = None) -> Any:
    return structlog.get_logger(name)
