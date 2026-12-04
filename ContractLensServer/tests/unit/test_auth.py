from datetime import UTC, datetime, timedelta
from uuid import uuid4

import jwt
import pytest
from fastapi import FastAPI

from app.modules.auth.application.use_cases import AuthenticateUser, RegisterUser
from app.modules.auth.domain.errors import (
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
    InvalidTokenError,
)
from app.modules.auth.domain.value_objects import (
    Email,
    InvalidEmailError,
    InvalidPasswordError,
    PlainPassword,
)
from app.modules.auth.infrastructure.jwt_tokens import JwtAccessTokenService
from app.modules.auth.infrastructure.password_hasher import Argon2PasswordHasher
from app.modules.auth.infrastructure.repository import SqlAlchemyAuthUnitOfWork


def test_email_normalizes_and_rejects_invalid() -> None:
    assert Email("  Ada@Example.COM ").value == "ada@example.com"
    with pytest.raises(InvalidEmailError):
        Email("not-an-email")


def test_password_rules() -> None:
    PlainPassword("Password1")
    with pytest.raises(InvalidPasswordError):
        PlainPassword("short1")
    with pytest.raises(InvalidPasswordError):
        PlainPassword("nodigits")
    with pytest.raises(InvalidPasswordError):
        PlainPassword("12345678")


def test_jwt_issue_and_verify_roundtrip() -> None:
    service = JwtAccessTokenService(secret_key="x" * 32, expire_minutes=60)
    user_id = uuid4()
    token, expires_in = service.issue(user_id)
    assert expires_in == 3600
    assert service.verify(token) == user_id


def test_jwt_rejects_expired_tampered_and_bad_sub() -> None:
    service = JwtAccessTokenService(secret_key="x" * 32, expire_minutes=60)
    user_id = uuid4()
    now = datetime.now(UTC)
    expired = jwt.encode(
        {"sub": str(user_id), "iat": now - timedelta(hours=2), "exp": now - timedelta(hours=1)},
        "secret",
        algorithm="HS256",
    )
    with pytest.raises(InvalidTokenError):
        service.verify(expired)

    token, _ = service.issue(user_id)
    with pytest.raises(InvalidTokenError):
        JwtAccessTokenService(secret_key="y" * 32, expire_minutes=60).verify(token)

    bad_sub = jwt.encode(
        {"sub": "not-a-uuid", "iat": now, "exp": now + timedelta(hours=1)},
        "secret",
        algorithm="HS256",
    )
    with pytest.raises(InvalidTokenError):
        service.verify(bad_sub)

    none_alg = jwt.encode(
        {"sub": str(user_id), "iat": now, "exp": now + timedelta(hours=1)},
        key=None,
        algorithm="none",
    )
    with pytest.raises(InvalidTokenError):
        service.verify(none_alg)


async def test_register_and_authenticate_use_cases(app: FastAPI) -> None:
    factory = app.state.session_factory
    hasher = Argon2PasswordHasher()
    tokens = JwtAccessTokenService(secret_key="x" * 32, expire_minutes=30)
    register = RegisterUser(SqlAlchemyAuthUnitOfWork(factory), hasher)
    user = await register.execute(email="User@Example.com", password="Password1")
    assert user.email == "user@example.com"

    with pytest.raises(EmailAlreadyRegisteredError):
        await register.execute(email="user@example.com", password="Password1")

    auth = AuthenticateUser(SqlAlchemyAuthUnitOfWork(factory), hasher, tokens)
    session = await auth.execute(email="USER@example.com", password="Password1")
    assert session.user.id == user.id
    assert tokens.verify(session.access_token) == user.id

    with pytest.raises(InvalidCredentialsError):
        await auth.execute(email="user@example.com", password="WrongPass1")

    with pytest.raises(InvalidCredentialsError):
        await auth.execute(email="missing@example.com", password="Password1")
