import httpx
from fastapi import FastAPI

from tests.factories import FINANCING_PAGES, make_pdf, make_scanned_pdf

PDF = ("contrato.pdf", None, "application/pdf")


async def upload(
    client: httpx.AsyncClient, content: bytes, name: str = "contrato.pdf"
) -> httpx.Response:
    return await client.post(
        "/api/v1/contracts", files={"file": (name, content, "application/pdf")}
    )


async def test_upload_returns_contract_with_page_sizes(client: httpx.AsyncClient) -> None:
    response = await upload(client, make_pdf(FINANCING_PAGES))

    assert response.status_code == 201
    body = response.json()
    assert body["filename"] == "contrato.pdf"
    assert body["page_count"] == 2
    assert [p["page"] for p in body["pages"]] == [1, 2]
    assert round(body["pages"][0]["width"]) == 595


async def test_list_get_and_download_file(client: httpx.AsyncClient) -> None:
    content = make_pdf(FINANCING_PAGES)
    created = (await upload(client, content)).json()

    listed = (await client.get("/api/v1/contracts")).json()
    fetched = (await client.get(f"/api/v1/contracts/{created['id']}")).json()
    file_response = await client.get(f"/api/v1/contracts/{created['id']}/file")

    assert [c["id"] for c in listed] == [created["id"]]
    assert fetched["id"] == created["id"]
    assert file_response.status_code == 200
    assert file_response.headers["content-type"] == "application/pdf"
    assert file_response.content == content


async def test_unknown_contract_returns_domain_error_payload(client: httpx.AsyncClient) -> None:
    response = await client.get("/api/v1/contracts/6f9619ff-8b86-d011-b42d-00c04fc964ff")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "contract_not_found"


async def test_scanned_pdf_is_rejected_with_guidance(client: httpx.AsyncClient) -> None:
    response = await upload(client, make_scanned_pdf())

    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "scanned_pdf"
    assert "escaneado" in error["message"]


async def test_non_pdf_is_rejected(client: httpx.AsyncClient) -> None:
    response = await upload(client, b"nao sou um pdf", name="contrato.pdf")

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid_pdf"


async def test_oversized_file_is_rejected(client: httpx.AsyncClient, app: FastAPI) -> None:
    app.state.settings.max_upload_mb = 0

    response = await upload(client, make_pdf(FINANCING_PAGES))

    assert response.status_code == 413
    assert response.json()["error"]["code"] == "file_too_large"


async def test_cors_allows_configured_origin(client: httpx.AsyncClient) -> None:
    response = await client.get("/health", headers={"Origin": "http://localhost:5173"})

    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"
