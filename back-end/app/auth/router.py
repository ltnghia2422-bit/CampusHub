"""HTTP interface (CMP-01) for auth: validate input and call the service."""

from typing import Annotated

from fastapi import APIRouter, Body, Depends, Response

from app.auth.dependencies import get_current_principal, get_identity_service
from app.auth.principal import Principal
from app.auth.repository import IdentityRepository
from app.auth.schemas import (
    ChangeAccountRequest,
    DecidedBy,
    DecisionRequest,
    LoginRequest,
    LoginResponse,
    Me,
    OrganizerRequestAdminView,
    OrganizerRequestCreate,
    OrganizerRequestView,
    RegisterRequest,
)
from app.auth.service import AccountChange, AuthService, IdentityService
from app.core.clock import Clock, get_clock
from app.core.database import get_store
from app.core.errors import ErrorResponse
from app.core.passwords import PasswordHasher, get_password_hasher
from app.core.store import SQLAlchemyStore
from app.core.tokens import TokenService, get_token_service

router = APIRouter(prefix="/api/auth", tags=["auth"])


def get_auth_service(
    store: Annotated[SQLAlchemyStore, Depends(get_store)],
    hasher: Annotated[PasswordHasher, Depends(get_password_hasher)],
    tokens: Annotated[TokenService, Depends(get_token_service)],
    identity: Annotated[IdentityService, Depends(get_identity_service)],
    clock: Annotated[Clock, Depends(get_clock)],
) -> AuthService:
    return AuthService(store, IdentityRepository(), hasher, tokens, identity, clock)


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


@router.post(
    "/login",
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
    },
)
def login(
    request: LoginRequest, service: Annotated[AuthService, Depends(get_auth_service)]
) -> LoginResponse:
    """UC-02: sign in with email and password; returns a Bearer token of at most 60 minutes."""
    signed_in = service.login(request.email, request.password)
    return LoginResponse(
        access_token=signed_in.token.token,
        token_type="Bearer",  # noqa: S106 (an OAuth token type, not a secret)
        expires_at=signed_in.token.claims.expires_at,
        user=Me.of(signed_in.user),
    )


@router.get("/me", responses={401: {"model": ErrorResponse}, 403: {"model": ErrorResponse}})
def me(
    principal: Annotated[Principal, Depends(get_current_principal)],
    service: Annotated[AuthService, Depends(get_auth_service)],
) -> Me:
    """FR-06: the caller's current account, read again from the database."""
    return Me.of(service.me(principal.user_id))


@router.post("/logout", status_code=204, responses={401: {"model": ErrorResponse}})
def logout(
    principal: Annotated[Principal, Depends(get_current_principal)],
    service: Annotated[AuthService, Depends(get_auth_service)],
) -> Response:
    """UC-20: revoke the caller's token. Replaying it afterwards is a 401."""
    service.logout(principal)
    return Response(status_code=204)


@router.patch(
    "/accounts/{account_id}",
    responses={code: {"model": ErrorResponse} for code in (401, 403, 404, 409, 422)},
)
def change_account(
    account_id: int,
    request: ChangeAccountRequest,
    principal: Annotated[Principal, Depends(get_current_principal)],
    service: Annotated[AuthService, Depends(get_auth_service)],
) -> Me:
    """UC-03 (Admin only): change MSSV, Organizer, Admin or status; each change is audited."""
    given = request.model_fields_set
    change = AccountChange(
        note=request.note,
        mssv_given="mssv" in given,
        mssv=request.mssv,
        is_organizer=request.is_organizer,
        is_admin=request.is_admin,
        status=request.status,
    )
    return Me.of(service.change_account(principal, account_id, change))


@router.post(
    "/organizer-requests",
    status_code=201,
    responses={code: {"model": ErrorResponse} for code in (401, 403, 409, 422)},
)
def request_organizer(
    response: Response,
    principal: Annotated[Principal, Depends(get_current_principal)],
    service: Annotated[AuthService, Depends(get_auth_service)],
    request: Annotated[OrganizerRequestCreate | None, Body()] = None,
) -> OrganizerRequestView:
    """UC-03: ask for Organizer permission. 201 for a new request, 200 for the pending one.

    The body is optional: no body and `{}` both mean "no note".
    """
    row, created = service.request_organizer(principal, None if request is None else request.note)
    response.status_code = 201 if created else 200
    return OrganizerRequestView.of(row)


@router.post(
    "/organizer-requests/{request_id}/decision",
    responses={code: {"model": ErrorResponse} for code in (401, 403, 404, 409, 422)},
)
def decide_organizer_request(
    request_id: int,
    request: DecisionRequest,
    principal: Annotated[Principal, Depends(get_current_principal)],
    service: Annotated[AuthService, Depends(get_auth_service)],
) -> OrganizerRequestAdminView:
    """UC-03 (Admin only): approve or reject a pending request, with a note, once."""
    decision = service.decide_organizer_request(
        principal, request_id, request.approve, request.note
    )
    base = OrganizerRequestView.of(decision.request)
    return OrganizerRequestAdminView(
        **base.model_dump(),
        applicant=Me.of(decision.applicant),
        decided_by=DecidedBy(id=decision.decided_by.id, full_name=decision.decided_by.full_name),
    )
