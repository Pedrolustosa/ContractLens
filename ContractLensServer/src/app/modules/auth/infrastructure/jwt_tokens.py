from datetime import UTC, datetime, timedelta
from uuid import UUID

import jwt

from app.modules.auth.application.ports import AccessTokenService
from app.modules.auth.domain.errors import InvalidTokenError

ALGORITHM = "HS256"


class JwtAccessTokenService:
    def __init__(self, *, secret_key: str, expire_minutes: int) -> None:
        self._secret = secret_key
        self._expire_minutes = expire_minutes

    def issue(self, user_id: UUID) -> tuple[str, int]:
        now = datetime.now(UTC)
        expires_in = self._expire_minutes * 60
        payload = {
            "sub": str(user_id),
            "iat": now,
            "exp": now + timedelta(minutes=self._expire_minutes),
        }
        token = jwt.encode(payload, self._secret, algorithm=ALGORITHM)
        return str(token), expires_in

    def verify(self, token: str) -> UUID:
        try:
            payload = jwt.decode(
                token,
                self._secret,
                algorithms=[ALGORITHM],
                options={"require": ["sub", "iat", "exp"]},
            )
            return UUID(str(payload["sub"]))
        except (jwt.PyJWTError, ValueError, TypeError, KeyError) as exc:
            raise InvalidTokenError() from exc


def build_access_token_service(*, secret_key: str, expire_minutes: int) -> AccessTokenService:
    return JwtAccessTokenService(secret_key=secret_key, expire_minutes=expire_minutes)
