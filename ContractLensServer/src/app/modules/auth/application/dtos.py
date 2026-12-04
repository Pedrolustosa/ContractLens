from dataclasses import dataclass
from uuid import UUID

from app.modules.auth.domain.entities import User


@dataclass(frozen=True, slots=True)
class AuthSession:
    access_token: str
    token_type: str
    expires_in: int
    user: User


@dataclass(frozen=True, slots=True)
class PublicUser:
    id: UUID
    email: str

    @classmethod
    def from_entity(cls, user: User) -> PublicUser:
        return cls(id=user.id, email=user.email)
