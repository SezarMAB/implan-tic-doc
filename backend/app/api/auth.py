"""POST /auth/login — access-list-gated short-lived bearer token."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from app import contract
from app.auth import create_token, is_on_access_list
from app.config import Settings, get_settings
from app.logging import get_logger

router = APIRouter(tags=["auth"])
log = get_logger(__name__)


@router.post(
    "/auth/login",
    response_model=contract.LoginResponse,
    status_code=status.HTTP_200_OK,
)
def login(
    body: contract.LoginRequest,
    settings: Settings = Depends(get_settings),
) -> contract.LoginResponse:
    email = body.email
    if not is_on_access_list(email, settings.access_list):
        log.info("auth.login.rejected", email_present=bool(email))
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error": "not_on_access_list", "message": "User is not authorised."},
            headers={"WWW-Authenticate": "Bearer"},
        )

    token, ttl = create_token(email, settings)
    log.info("auth.login.ok", user_email=email, ttl=ttl)
    return contract.LoginResponse(
        access_token=token,
        token_type="bearer",
        expires_in=ttl,
        research_only=True,
    )
