from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol, cast
from uuid import UUID

from fastapi import Request

from app.shared.errors import UnauthorizedError


@dataclass(frozen=True, slots=True)
class CurrentUser:
    id: UUID


class AccessTokenVerifier(Protocol):
    def verify(self, token: str) -> UUID: ...


class UserLookup(Protocol):
    async def execute(self, user_id: UUID) -> object: ...


def _bearer_token(authorization: str | None) -> str:
    if not authorization:
        raise UnauthorizedError("Authentication required.")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token.strip():
        raise UnauthorizedError("Authentication required.")
    return token.strip()


async def get_current_user(request: Request) -> CurrentUser:
    token = _bearer_token(request.headers.get("Authorization"))
    verifier = cast("AccessTokenVerifier", request.app.state.access_token_service)
    try:
        user_id = verifier.verify(token)
    except UnauthorizedError:
        raise
    except Exception as exc:
        raise UnauthorizedError("Invalid or expired access token.") from exc
    lookup_factory = cast(
        "Callable[[], UserLookup]",
        getattr(request.app.state, "get_current_user_factory", None),
    )
    if lookup_factory is not None:
        try:
            await lookup_factory().execute(user_id)
        except Exception as exc:
            raise UnauthorizedError("Invalid or expired access token.") from exc
    return CurrentUser(id=user_id)
