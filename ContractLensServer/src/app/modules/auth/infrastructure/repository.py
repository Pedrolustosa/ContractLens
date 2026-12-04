from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.auth.domain.entities import User
from app.modules.auth.infrastructure.models import UserModel
from app.shared.database import SqlAlchemyUnitOfWork
from app.shared.timestamps import ensure_utc


def _to_entity(model: UserModel) -> User:
    return User(
        id=model.id,
        email=model.email,
        password_hash=model.password_hash,
        created_at=ensure_utc(model.created_at),
    )


class SqlAlchemyUserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, user: User) -> None:
        self._session.add(
            UserModel(
                id=user.id,
                email=user.email,
                password_hash=user.password_hash,
                created_at=user.created_at,
            )
        )

    async def get(self, user_id: UUID) -> User | None:
        model = await self._session.get(UserModel, user_id)
        return _to_entity(model) if model else None

    async def get_by_email(self, email: str) -> User | None:
        result = await self._session.scalars(select(UserModel).where(UserModel.email == email))
        model = result.first()
        return _to_entity(model) if model else None


class SqlAlchemyAuthUnitOfWork(SqlAlchemyUnitOfWork):
    users: SqlAlchemyUserRepository

    def _init_repositories(self) -> None:
        self.users = SqlAlchemyUserRepository(self.session)
