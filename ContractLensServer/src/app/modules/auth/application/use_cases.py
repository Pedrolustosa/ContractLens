from uuid import UUID

from app.modules.auth.application.dtos import AuthSession
from app.modules.auth.application.ports import (
    AccessTokenService,
    AuthUnitOfWork,
    PasswordHasher,
)
from app.modules.auth.domain.entities import User
from app.modules.auth.domain.errors import (
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
    UserNotFoundError,
)
from app.modules.auth.domain.value_objects import Email, PlainPassword


class RegisterUser:
    def __init__(self, uow: AuthUnitOfWork, hasher: PasswordHasher) -> None:
        self._uow = uow
        self._hasher = hasher

    async def execute(self, *, email: str, password: str) -> User:
        parsed_email = Email(email)
        plain = PlainPassword(password)
        async with self._uow as uow:
            if await uow.users.get_by_email(parsed_email.value) is not None:
                raise EmailAlreadyRegisteredError(parsed_email.value)
            user = User.create(
                email=parsed_email,
                password_hash=self._hasher.hash(plain.value),
            )
            await uow.users.add(user)
            await uow.commit()
        return user


class AuthenticateUser:
    def __init__(
        self,
        uow: AuthUnitOfWork,
        hasher: PasswordHasher,
        tokens: AccessTokenService,
    ) -> None:
        self._uow = uow
        self._hasher = hasher
        self._tokens = tokens

    async def execute(self, *, email: str, password: str) -> AuthSession:
        parsed_email = Email(email)
        async with self._uow as uow:
            user = await uow.users.get_by_email(parsed_email.value)
        if user is None or not self._hasher.verify(password, user.password_hash):
            raise InvalidCredentialsError()
        token, expires_in = self._tokens.issue(user.id)
        return AuthSession(
            access_token=token,
            token_type="bearer",
            expires_in=expires_in,
            user=user,
        )


class GetCurrentUser:
    def __init__(self, uow: AuthUnitOfWork) -> None:
        self._uow = uow

    async def execute(self, user_id: UUID) -> User:
        async with self._uow as uow:
            user = await uow.users.get(user_id)
        if user is None:
            raise UserNotFoundError(user_id)
        return user
