import httpx


async def test_register_login_and_me(client: httpx.AsyncClient) -> None:
    register = await client.post(
        "/api/v1/auth/register",
        json={"email": "Ada@Example.com", "password": "Password1"},
    )
    assert register.status_code == 201
    body = register.json()
    assert body["email"] == "ada@example.com"
    assert "password" not in body and "password_hash" not in body

    duplicate = await client.post(
        "/api/v1/auth/register",
        json={"email": "ada@example.com", "password": "Password1"},
    )
    assert duplicate.status_code == 409

    bad_login = await client.post(
        "/api/v1/auth/login",
        json={"email": "ada@example.com", "password": "WrongPass1"},
    )
    assert bad_login.status_code == 401
    assert bad_login.json()["error"]["message"] == "E-mail ou senha inválidos"

    login = await client.post(
        "/api/v1/auth/login",
        json={"email": "ADA@example.com", "password": "Password1"},
    )
    assert login.status_code == 200
    session = login.json()
    assert session["token_type"] == "bearer"
    assert session["expires_in"] > 0
    assert session["user"]["email"] == "ada@example.com"

    me = await client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {session['access_token']}"},
    )
    assert me.status_code == 200
    assert me.json()["id"] == session["user"]["id"]

    assert (await client.get("/api/v1/auth/me")).status_code == 401
