import asyncio

from app.config import get_settings
from app.modules.auth.application.use_cases import RegisterUser
from app.modules.auth.domain.errors import EmailAlreadyRegisteredError
from app.modules.auth.infrastructure.password_hasher import build_password_hasher
from app.modules.auth.infrastructure.repository import SqlAlchemyAuthUnitOfWork
from app.shared.database import build_engine, build_session_factory

DEV_EMAIL = "demo@contractlens.local"
DEV_PASSWORD = "Password1"


async def main() -> None:
    settings = get_settings()
    engine = build_engine(settings.database_url)
    session_factory = build_session_factory(engine)
    register = RegisterUser(SqlAlchemyAuthUnitOfWork(session_factory), build_password_hasher())
    try:
        user = await register.execute(email=DEV_EMAIL, password=DEV_PASSWORD)
        print(f"Created dev user {user.email} ({user.id})")
    except EmailAlreadyRegisteredError:
        print(f"Dev user already exists: {DEV_EMAIL}")
    print(f"Sign in at /entrar with {DEV_EMAIL} / {DEV_PASSWORD}")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
