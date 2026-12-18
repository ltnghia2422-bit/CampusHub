"""HTTP interface (CMP-01) for auth: validate input and call the service."""

from typing import Annotated

from fastapi import APIRouter, Depends

from app.auth.repository import IdentityRepository
from app.auth.schemas import Me, RegisterRequest
from app.auth.service import AuthService
from app.core.database import get_store
from app.core.errors import ErrorResponse
from app.core.passwords import PasswordHasher, get_password_hasher
from app.core.store import SQLAlchemyStore

router = APIRouter(prefix="/api/auth", tags=["auth"])


def get_auth_service(
    store: Annotated[SQLAlchemyStore, Depends(get_store)],
    hasher: Annotated[PasswordHasher, Depends(get_password_hasher)],
) -> AuthService:
    return AuthService(store, IdentityRepository(), hasher)


@router.post(
    "/register",
    status_code=201,
    responses={409: {"model": ErrorResponse}, 422: {"model": ErrorResponse}},
)
def register(
    request: RegisterRequest, service: Annotated[AuthService, Depends(get_auth_service)]
) -> Me:
    """UC-01: public sign-up. Creates an Active account; no token is issued."""
    return Me.of(service.register(request.email, request.full_name, request.password))
