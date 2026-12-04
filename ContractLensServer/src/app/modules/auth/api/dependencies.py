from collections.abc import Callable
from typing import cast

from fastapi import Depends, Request

from app.modules.auth.application.ports import (
    AccessTokenService,
    AuthUnitOfWork,
    PasswordHasher,
)
from app.modules.auth.application.use_cases import (
    AuthenticateUser,
    GetCurrentUser,
    RegisterUser,
)


def get_auth_uow(request: Request) -> AuthUnitOfWork:
    factory = cast("Callable[[], AuthUnitOfWork]", request.app.state.auth_uow_factory)
    return factory()


def get_password_hasher(request: Request) -> PasswordHasher:
    return cast("PasswordHasher", request.app.state.password_hasher)


def get_access_token_service(request: Request) -> AccessTokenService:
    return cast("AccessTokenService", request.app.state.access_token_service)


def register_user_use_case(
    uow: AuthUnitOfWork = Depends(get_auth_uow),
    hasher: PasswordHasher = Depends(get_password_hasher),
) -> RegisterUser:
    return RegisterUser(uow, hasher)


def authenticate_user_use_case(
    uow: AuthUnitOfWork = Depends(get_auth_uow),
    hasher: PasswordHasher = Depends(get_password_hasher),
    tokens: AccessTokenService = Depends(get_access_token_service),
) -> AuthenticateUser:
    return AuthenticateUser(uow, hasher, tokens)


def get_current_user_use_case(
    uow: AuthUnitOfWork = Depends(get_auth_uow),
) -> GetCurrentUser:
    return GetCurrentUser(uow)
