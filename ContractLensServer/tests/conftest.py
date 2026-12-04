from collections.abc import AsyncIterator
from pathlib import Path

import httpx
import pytest
from fastapi import FastAPI
from pydantic import SecretStr

from app.config import Settings
from app.main import create_app
from app.shared.database import Base


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return Settings(
        app_env="test",
        database_url=f"sqlite+aiosqlite:///{tmp_path / 'test.db'}",
        storage_dir=tmp_path / "storage",
        llm_provider="fake",
        cors_origins=["http://localhost:5173"],
        secret_key=SecretStr("test-secret-key-not-for-production"),
    )


@pytest.fixture
async def app(settings: Settings) -> AsyncIterator[FastAPI]:
    application = create_app(settings)
    engine = application.state.engine
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)
        await connection.run_sync(Base.metadata.create_all)
    yield application
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest.fixture
async def client(app: FastAPI) -> AsyncIterator[httpx.AsyncClient]:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as http_client:
        yield http_client


async def register_and_login(
    client: httpx.AsyncClient,
    *,
    email: str = "user@example.com",
    password: str = "Password1",
) -> dict:
    register = await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password},
    )
    assert register.status_code == 201, register.text
    login = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert login.status_code == 200, login.text
    return login.json()


@pytest.fixture
async def auth_session(client: httpx.AsyncClient) -> dict:
    return await register_and_login(client)


@pytest.fixture
async def auth_headers(auth_session: dict) -> dict[str, str]:
    return {"Authorization": f"Bearer {auth_session['access_token']}"}


@pytest.fixture
async def other_session(client: httpx.AsyncClient) -> dict:
    return await register_and_login(client, email="other@example.com", password="Password2")


@pytest.fixture
async def other_headers(other_session: dict) -> dict[str, str]:
    return {"Authorization": f"Bearer {other_session['access_token']}"}
