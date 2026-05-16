"""FastAPI dependencies for bearer-token authentication."""

from __future__ import annotations

from dataclasses import dataclass

from fastapi import Depends, HTTPException, Request, status

from app.config import Settings, get_settings

from .access_list import is_on_access_list
from .jwt import InvalidTokenError, decode_token


@dataclass(frozen=True)
class AuthedUser:
    email: str


def _unauthorized(message: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail={"error": "unauthorized", "message": message},
        headers={"WWW-Authenticate": "Bearer"},
    )


def current_user(request: Request, settings: Settings = Depends(get_settings)) -> AuthedUser:
    auth = request.headers.get("authorization") or request.headers.get("Authorization")
    if not auth or not auth.lower().startswith("bearer "):
        raise _unauthorized("missing bearer token")
    token = auth.split(" ", 1)[1].strip()
    if not token:
        raise _unauthorized("empty bearer token")
    try:
        claims = decode_token(token, settings)
    except InvalidTokenError as exc:
        raise _unauthorized(f"invalid token: {exc}") from exc
    if not is_on_access_list(claims.sub, settings.access_list):
        # User existed when token was issued, but has since been removed.
        raise _unauthorized("user not on access list")
    return AuthedUser(email=claims.sub)


def require_authenticated(user: AuthedUser = Depends(current_user)) -> AuthedUser:
    """Alias dependency for routers that just want a 'logged in' gate."""

    return user
