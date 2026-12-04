from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.modules.auth.domain.entities import User


class RegisterIn(BaseModel):
    email: str = Field(min_length=3, max_length=320)
    password: str = Field(min_length=8, max_length=128)


class LoginIn(BaseModel):
    email: str = Field(min_length=3, max_length=320)
    password: str = Field(min_length=1, max_length=128)


class UserOut(BaseModel):
    id: UUID
    email: str
    created_at: datetime

    @classmethod
    def from_entity(cls, user: User) -> UserOut:
        return cls(id=user.id, email=user.email, created_at=user.created_at)


class LoginOut(BaseModel):
    access_token: str
    token_type: str
    expires_in: int
    user: UserOut
