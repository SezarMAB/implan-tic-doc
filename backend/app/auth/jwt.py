"""Short-lived JWT issuance and verification."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

import jwt as pyjwt

from app.config import Settings


@dataclass(frozen=True)
class TokenClaims:
    sub: str
    exp: int
    iat: int


def create_token(email: str, settings: Settings, *, now: int | None = None) -> tuple[str, int]:
    """Returns (token, expires_in_seconds)."""

    issued = int(now if now is not None else time.time())
    ttl = settings.jwt_ttl_seconds
    payload: dict[str, Any] = {
        "sub": email,
        "iat": issued,
        "exp": issued + ttl,
    }
    token = pyjwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)
    return token, ttl


class InvalidTokenError(Exception):
    """Raised when a bearer token is missing, malformed, or expired."""


def decode_token(token: str, settings: Settings) -> TokenClaims:
    try:
        payload = pyjwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
            options={"require": ["sub", "exp", "iat"]},
        )
    except pyjwt.PyJWTError as exc:
        raise InvalidTokenError(str(exc)) from exc

    sub = payload.get("sub")
    if not isinstance(sub, str) or not sub:
        raise InvalidTokenError("missing sub")
    return TokenClaims(sub=sub, exp=int(payload["exp"]), iat=int(payload["iat"]))
