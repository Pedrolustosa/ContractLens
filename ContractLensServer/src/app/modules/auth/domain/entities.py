from dataclasses import dataclass
from datetime import datetime
from uuid import UUID, uuid4

from app.modules.auth.domain.value_objects import Email
from app.shared.timestamps import utcnow


@dataclass(frozen=True, slots=True)
class User:
    id: UUID
    email: str
    password_hash: str
    created_at: datetime

    @classmethod
    def create(cls, *, email: Email, password_hash: str) -> User:
        return cls(
            id=uuid4(),
            email=email.value,
            password_hash=password_hash,
            created_at=utcnow(),
        )
