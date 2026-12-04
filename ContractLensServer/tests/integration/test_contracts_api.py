import httpx
from fastapi import FastAPI

from tests.factories import FINANCING_PAGES, make_pdf, make_scanned_pdf

PDF = ("contract.pdf", None, "application/pdf")


async def upload(
    client: httpx.AsyncClient,
    content: bytes,
    headers: dict[str, str],
    name: str = "contract.pdf",
) -> httpx.Response:
    return await client.post(
        "/api/v1/contracts",
        files={"file": (name, content, "application/pdf")},
        headers=headers,
    )


async def test_upload_returns_contract_with_page_sizes(
    client: httpx.AsyncClient, auth_headers: dict[str, str]
) -> None:
    response = await upload(client, make_pdf(FINANCING_PAGES), auth_headers)
    assert response.status_code == 201
    body = response.json()
    assert body["filename"] == "contract.pdf"
    assert body["page_count"] == 2
    assert [p["page"] for p in body["pages"]] == [1, 2]
    assert round(body["pages"][0]["width"]) == 595


async def test_list_get_and_download_file(
    client: httpx.AsyncClient, auth_headers: dict[str, str]
) -> None:
    content = make_pdf(FINANCING_PAGES)
    created = (await upload(client, content, auth_headers)).json()
    listed = (await client.get("/api/v1/contracts", headers=auth_headers)).json()
    fetched = (await client.get(f"/api/v1/contracts/{created['id']}", headers=auth_headers)).json()
    file_response = await client.get(
        f"/api/v1/contracts/{created['id']}/file", headers=auth_headers
    )
    assert [c["id"] for c in listed["items"]] == [created["id"]]
    assert listed["total"] == 1
    assert fetched["id"] == created["id"]
    assert file_response.status_code == 200
    assert file_response.headers["content-type"] == "application/pdf"
    assert file_response.content == content


async def test_unknown_contract_returns_domain_error_payload(
    client: httpx.AsyncClient, auth_headers: dict[str, str]
) -> None:
    response = await client.get(
        "/api/v1/contracts/6f9619ff-8b86-d011-b42d-00c04fc964ff",
        headers=auth_headers,
    )
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "contract_not_found"


async def test_scanned_pdf_is_rejected_with_guidance(
    client: httpx.AsyncClient, auth_headers: dict[str, str]
) -> None:
    response = await upload(client, make_scanned_pdf(), auth_headers)
    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "scanned_pdf"
    assert "scanned" in error["message"].lower()


async def test_non_pdf_is_rejected(client: httpx.AsyncClient, auth_headers: dict[str, str]) -> None:
    response = await upload(client, b"nao sou um pdf", auth_headers, name="contract.pdf")
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid_pdf"


async def test_oversized_file_is_rejected(
    client: httpx.AsyncClient, auth_headers: dict[str, str], app: FastAPI
) -> None:
    app.state.settings.max_upload_mb = 0
    response = await upload(client, make_pdf(FINANCING_PAGES), auth_headers)
    assert response.status_code == 413


async def test_contracts_require_auth(client: httpx.AsyncClient) -> None:
    assert (await client.get("/api/v1/contracts")).status_code == 401
    assert (
        await client.post(
            "/api/v1/contracts",
            files={"file": ("c.pdf", make_pdf(FINANCING_PAGES), "application/pdf")},
        )
    ).status_code == 401


async def test_users_are_isolated(
    client: httpx.AsyncClient,
    auth_headers: dict[str, str],
    other_headers: dict[str, str],
) -> None:
    created = (await upload(client, make_pdf(FINANCING_PAGES), auth_headers)).json()
    assert (await client.get("/api/v1/contracts", headers=other_headers)).json()["items"] == []
    assert (
        await client.get(f"/api/v1/contracts/{created['id']}", headers=other_headers)
    ).status_code == 404
    assert (
        await client.get(f"/api/v1/contracts/{created['id']}/file", headers=other_headers)
    ).status_code == 404


async def test_delete_contract_removes_contract_and_related_analysis(
    client: httpx.AsyncClient, auth_headers: dict[str, str]
) -> None:
    created = (await upload(client, make_pdf(FINANCING_PAGES), auth_headers)).json()
    analysis = await client.post(
        f"/api/v1/contracts/{created['id']}/analyses",
        headers=auth_headers,
    )
    assert analysis.status_code == 202

    deleted = await client.delete(f"/api/v1/contracts/{created['id']}", headers=auth_headers)
    assert deleted.status_code == 204

    listed = await client.get("/api/v1/contracts", headers=auth_headers)
    assert listed.status_code == 200
    assert listed.json()["items"] == []

    missing_contract = await client.get(f"/api/v1/contracts/{created['id']}", headers=auth_headers)
    assert missing_contract.status_code == 404

    analyses = await client.get("/api/v1/analyses", headers=auth_headers)
    assert analyses.status_code == 200
    assert all(item["contract_id"] != created["id"] for item in analyses.json()["items"])


async def test_list_contracts_search_sort_and_pagination(
    client: httpx.AsyncClient, auth_headers: dict[str, str]
) -> None:
    await upload(client, make_pdf(FINANCING_PAGES), auth_headers, name="Árvore.pdf")
    await upload(client, make_pdf(FINANCING_PAGES), auth_headers, name="Banana.pdf")
    await upload(client, make_pdf(FINANCING_PAGES), auth_headers, name="Casa.pdf")

    searched = await client.get(
        "/api/v1/contracts",
        params={"search": "arvore", "sort": "filename_asc", "page": 1, "page_size": 10},
        headers=auth_headers,
    )
    assert searched.status_code == 200
    body = searched.json()
    assert body["total"] == 1
    assert body["items"][0]["filename"] == "Árvore.pdf"

    paged = await client.get(
        "/api/v1/contracts",
        params={"sort": "filename_asc", "page": 2, "page_size": 2},
        headers=auth_headers,
    )
    assert paged.status_code == 200
    page = paged.json()
    assert page["page"] == 2
    assert page["page_size"] == 2
    assert page["total"] == 3
    assert len(page["items"]) == 1
