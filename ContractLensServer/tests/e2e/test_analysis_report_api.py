from io import BytesIO
from uuid import UUID

import httpx
import pdfplumber
from fastapi import FastAPI

from app.modules.analysis.domain.entities import Analysis
from app.modules.analysis.infrastructure.repository import SqlAlchemyAnalysisUnitOfWork
from tests.e2e.test_analysis_flow import analyze, create_contract
from tests.factories import FINANCING_PAGES, RENTAL_PAGES


async def test_download_report_for_completed_analysis(
    client: httpx.AsyncClient, auth_headers: dict[str, str]
) -> None:
    analysis = await analyze(client, RENTAL_PAGES, auth_headers)
    assert analysis["status"] == "completed"
    response = await client.get(
        f"/api/v1/analyses/{analysis['id']}/report",
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/pdf")
    assert "attachment" in response.headers["content-disposition"]
    assert "filename=" in response.headers["content-disposition"]
    assert response.content.startswith(b"%PDF")


async def test_download_financing_report_includes_comparison_after_confirmation(
    client: httpx.AsyncClient, auth_headers: dict[str, str]
) -> None:
    analysis = await analyze(client, FINANCING_PAGES, auth_headers)
    created = await client.post(
        f"/api/v1/analyses/{analysis['id']}/financing",
        json={
            "confirmed": True,
            "principal": 300000,
            "annual_rate_percent": 9.5,
            "rate_kind": "nominal",
            "term_months": 240,
            "system": "sac",
            "declared_installment": 2900,
            "declared_cet_annual_percent": 10.35,
        },
        headers=auth_headers,
    )
    assert created.status_code == 200
    report = await client.get(
        f"/api/v1/analyses/{analysis['id']}/report",
        headers=auth_headers,
    )
    assert report.status_code == 200
    assert report.content.startswith(b"%PDF")
    with pdfplumber.open(BytesIO(report.content)) as pdf:
        joined = "\n".join((page.extract_text() or "") for page in pdf.pages)
    assert "Financiamento confirmado" in joined
    assert "Comparativo" in joined


async def test_report_returns_404_for_other_user(
    client: httpx.AsyncClient,
    auth_headers: dict[str, str],
    other_headers: dict[str, str],
) -> None:
    analysis = await analyze(client, RENTAL_PAGES, auth_headers)
    response = await client.get(
        f"/api/v1/analyses/{analysis['id']}/report",
        headers=other_headers,
    )
    assert response.status_code == 404


async def test_report_returns_409_while_analysis_in_progress(
    client: httpx.AsyncClient, auth_headers: dict[str, str], app: FastAPI
) -> None:
    contract = await create_contract(client, FINANCING_PAGES, auth_headers)
    me = (await client.get("/api/v1/auth/me", headers=auth_headers)).json()
    pending = Analysis.create(UUID(contract["id"]), UUID(me["id"]))
    async with SqlAlchemyAnalysisUnitOfWork(app.state.session_factory) as uow:
        await uow.analyses.add(pending)
        await uow.commit()
    response = await client.get(
        f"/api/v1/analyses/{pending.id}/report",
        headers=auth_headers,
    )
    assert response.status_code == 409
    assert "concluída" in response.json()["error"]["message"].lower()


async def test_report_requires_authentication(client: httpx.AsyncClient) -> None:
    response = await client.get("/api/v1/analyses/11111111-1111-4111-8111-111111111111/report")
    assert response.status_code == 401
