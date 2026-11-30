"""Authentication API endpoints."""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from peekview.api.captcha import enforce_captcha
from peekview.api.rate_limit import (
    limiter,
    login_rate_limit,
    oauth_introspect_rate_limit,
)
from peekview.auth import (
    create_access_token,
    hash_password,
    require_auth,
    verify_password,
)
from peekview.exceptions import (
    InvalidCredentialsError,
    InvalidPasswordError,
    LastAdminError,
    NotFoundError,
    RegistrationError,
)
from peekview.models import (
    RESERVED_USERNAMES,
    AuthResponse,
    ChangePasswordRequest,
    UpdateProfileRequest,
    User,
    UserLogin,
    UserRegister,
    UserResponse,
)
from peekview.security.credential_limit import require_non_oauth_auth

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/register", status_code=201)
@limiter.limit(login_rate_limit)
async def register(data: UserRegister, request: Request, response: Response) -> AuthResponse:
    """Register a new user.

    First user can always register (even if allow_registration=False).
    Returns REGISTRATION_FAILED (400) on failure to prevent username enumeration.
    """
    engine = request.app.state.engine
    config = request.app.state.config

    # Check if registration is allowed
    with Session(engine) as session:
        user_count = session.exec(select(User)).first()

        # First user exception: always allowed (and will be admin)
        is_first_user = user_count is None
        if not is_first_user and not config.auth.allow_registration:
            from peekview.exceptions import PeekError

            class RegistrationDisabledError(PeekError):
                status_code = 403
                error_code = "REGISTRATION_DISABLED"

            raise RegistrationDisabledError("Registration is disabled")

    # Captcha verification (skipped for first user if exempt_first_user=True)
    await enforce_captcha(
        token=data.captcha_token,
        auth_config=config.auth,
        is_first_user=is_first_user,
    )

    # Validate reserved usernames
    if data.username.lower() in RESERVED_USERNAMES:
        raise RegistrationError("Registration failed. Please try a different username.")

    # Hash password
    password_hash = hash_password(data.password)

    # Create user (first user is automatically admin)
    user = User(
        username=data.username,
        password_hash=password_hash,
        display_name=data.display_name,
        is_admin=is_first_user,
    )

    try:
        with Session(engine) as session:
            session.add(user)
            session.commit()
            session.refresh(user)
    except IntegrityError:
        # Username already taken - return generic error to prevent enumeration
        raise RegistrationError("Registration failed. Please try a different username.") from None

    # Generate JWT
    from peekview.auth import _load_or_generate_secret_key

    secret_key = _load_or_generate_secret_key(config.auth.secret_key)
    token = create_access_token(user.id, secret_key, config.auth.token_expire_days)

    response.set_cookie(
        key="peekview_token",
        value=token,
        httponly=True,
        secure=request.url.scheme == "https",
        samesite="lax",
        max_age=config.auth.token_expire_days * 86400,
        path="/",
    )

    return AuthResponse(
        access_token=token,
        user=UserResponse(
            id=user.id,
            username=user.username,
            display_name=user.display_name,
            is_active=user.is_active,
            is_admin=user.is_admin,
            created_at=user.created_at,
        ),
    )


@router.post("/login")
@limiter.limit(login_rate_limit)
async def login(data: UserLogin, request: Request, response: Response) -> AuthResponse:
    """Login with username and password.

    Returns INVALID_CREDENTIALS (401) on failure (generic, prevents enumeration).
    """
    engine = request.app.state.engine
    config = request.app.state.config

    # Captcha verification (required when enabled; no first-user exempt for login)
    await enforce_captcha(
        token=data.captcha_token,
        auth_config=config.auth,
        is_first_user=False,  # login never exempts
    )

    with Session(engine) as session:
        user = session.exec(select(User).where(User.username == data.username)).first()

    # Generic error: don't reveal whether username exists or password is wrong
    if user is None or not user.is_active:
        raise InvalidCredentialsError("Invalid username or password")

    from peekview.auth import verify_password

    if not verify_password(data.password, user.password_hash):
        raise InvalidCredentialsError("Invalid username or password")

    # Generate JWT
    from peekview.auth import _load_or_generate_secret_key

    secret_key = _load_or_generate_secret_key(config.auth.secret_key)
    token = create_access_token(user.id, secret_key, config.auth.token_expire_days)

    response.set_cookie(
        key="peekview_token",
        value=token,
        httponly=True,
        secure=request.url.scheme == "https",
        samesite="lax",
        max_age=config.auth.token_expire_days * 86400,
        path="/",
    )

    return AuthResponse(
        access_token=token,
        user=UserResponse(
            id=user.id,
            username=user.username,
            display_name=user.display_name,
            is_active=user.is_active,
            is_admin=user.is_admin,
            created_at=user.created_at,
        ),
    )


@router.post("/logout", status_code=204)
async def logout(response: Response):
    response.delete_cookie(key="peekview_token", path="/")


@router.get("/me")
async def get_me(user: User = Depends(require_auth)) -> UserResponse:
    """Get current authenticated user info."""
    return UserResponse(
        id=user.id,
        username=user.username,
        display_name=user.display_name,
        is_active=user.is_active,
        is_admin=user.is_admin,
        created_at=user.created_at,
    )


@router.patch("/me")
async def update_profile(
    data: UpdateProfileRequest,
    request: Request,
    current_user: User = Depends(require_non_oauth_auth),
) -> UserResponse:
    engine = request.app.state.engine
    with Session(engine) as session:
        user = session.get(User, current_user.id)
        if not user:
            raise NotFoundError("User not found")
        if data.display_name is not None:
            trimmed = data.display_name.strip()
            user.display_name = trimmed if trimmed else None
        session.add(user)
        session.commit()
        session.refresh(user)
    return UserResponse(
        id=user.id,
        username=user.username,
        display_name=user.display_name,
        is_active=user.is_active,
        is_admin=user.is_admin,
        created_at=user.created_at,
    )


@router.delete("/me", status_code=204)
async def delete_self(
    request: Request,
    current_user: User = Depends(require_non_oauth_auth),
) -> None:
    engine = request.app.state.engine
    admin_service = request.app.state.admin_service

    if current_user.is_admin:
        from sqlalchemy import func as sa_func

        with Session(engine) as s:
            count = s.exec(
                select(sa_func.count()).where(
                    User.is_admin.is_(True), User.is_active.is_(True)
                )
            ).one()
        if count <= 1:
            raise LastAdminError("Cannot delete the last active admin")

    admin_service.delete_user(current_user.id, current_user_id=-1)


@router.post("/change-password", status_code=204)
async def change_password(
    data: ChangePasswordRequest,
    request: Request,
    current_user: User = Depends(require_non_oauth_auth),
) -> None:
    engine = request.app.state.engine

    if not verify_password(data.old_password, current_user.password_hash):
        raise InvalidPasswordError("Old password is incorrect")

    with Session(engine) as session:
        user = session.get(User, current_user.id)
        if not user:
            raise NotFoundError("User not found")
        user.password_hash = hash_password(data.new_password)
        session.add(user)
        session.commit()


class TokenIntrospectionRequest(BaseModel):
    """Body for OAuth token introspection (RFC 7662 style, first-party caller only)."""

    token: str = Field(min_length=1, max_length=4096)


class TokenIntrospectionResponse(BaseModel):
    active: bool
    user_id: int | None = None
    username: str | None = None
    scopes: list[str] = Field(default_factory=list)


@router.post("/oauth/introspect", include_in_schema=False)
@limiter.limit(oauth_introspect_rate_limit)
async def introspect_oauth_token(
    data: TokenIntrospectionRequest,
    request: Request,
    _caller: User = Depends(require_non_oauth_auth),
) -> TokenIntrospectionResponse:
    """Validate a third-party OAuth access token **on behalf of** a trusted first-party caller.

    This exists so the MCP Server can verify the token a client presented to it
    without ever forwarding that token as a `Bearer` credential (MCP 2026-07-28:
    "The MCP server MUST NOT pass through the token it received from the MCP
    client"). The caller authenticates with its own first-party credential; the
    token under inspection travels in the request body and is resolved through the
    same strict verifier the API itself uses (signature, exp, aud, iss, DB state,
    scope intersection). An unknown/invalid token yields `active: false` rather
    than an error, so the endpoint is not an existence oracle.
    """
    from peekview.oauth.store import resolve_access_token

    credential = resolve_access_token(request, data.token)
    if credential is None or credential.user is None:
        return TokenIntrospectionResponse(active=False)

    scopes = credential.scopes
    if isinstance(scopes, str):
        parsed_scopes = [s for s in scopes.split() if s]
    elif scopes is None:
        parsed_scopes = []
    else:
        parsed_scopes = sorted(str(s) for s in scopes)

    return TokenIntrospectionResponse(
        active=True,
        user_id=credential.user.id,
        username=credential.user.username,
        scopes=parsed_scopes,
    )
