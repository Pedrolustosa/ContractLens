from uuid import UUID

import httpx
from fastapi import FastAPI

from app.modules.analysis.domain.entities import Analysis
from app.modules.analysis.infrastructure.repository import SqlAlchemyAnalysisUnitOfWork
from tests.e2e.test_analysis_flow import analyze, create_contract
from tests.factories import FINANCING_PAGES, RENTAL_PAGES


async def test_reanalyze_returns_409_when_analysis_in_progress(
    client: httpx.AsyncClient, auth_headers: dict[str, str], app: FastAPI
) -> None:
    contract = await create_contract(client, FINANCING_PAGES, auth_headers)
    me = (await client.get("/api/v1/auth/me", headers=auth_headers)).json()
    pending = Analysis.create(UUID(contract["id"]), UUID(me["id"]))
    async with SqlAlchemyAnalysisUnitOfWork(app.state.session_factory) as uow:
        await uow.analyses.add(pending)
        await uow.commit()

    conflict = await client.post(
        f"/api/v1/contracts/{contract['id']}/analyses",
        headers=auth_headers,
    )
    assert conflict.status_code == 409
    assert "andamento" in conflict.json()["error"]["message"].lower()


async def test_delete_contract_removes_financing_scenario(
    client: httpx.AsyncClient, auth_headers: dict[str, str]
) -> None:
    analysis = await analyze(client, FINANCING_PAGES, auth_headers)
    url = f"/api/v1/analyses/{analysis['id']}/financing"
    created = await client.post(
        url,
        json={
            "confirmed": True,
            "principal": 300000,
            "annual_rate_percent": 9.5,
            "rate_kind": "nominal",
            "term_months": 240,
            "system": "sac",
        },
        headers=auth_headers,
    )
    assert created.status_code == 200
    assert (await client.get(url, headers=auth_headers)).status_code == 200

    deleted = await client.delete(
        f"/api/v1/contracts/{analysis['contract_id']}",
        headers=auth_headers,
    )
    assert deleted.status_code == 204
    assert (await client.get(url, headers=auth_headers)).status_code == 404


async def test_list_analyses_filters_status_and_high_risk(
    client: httpx.AsyncClient, auth_headers: dict[str, str]
) -> None:
    await analyze(client, FINANCING_PAGES, auth_headers)
    await analyze(client, RENTAL_PAGES, auth_headers)

    by_status = await client.get(
        "/api/v1/analyses",
        params={"status": "completed", "page": 1, "page_size": 10},
        headers=auth_headers,
    )
    assert by_status.status_code == 200
    status_body = by_status.json()
    assert status_body["total"] >= 2
    assert all(item["status"] == "completed" for item in status_body["items"])

    high_risk = await client.get(
        "/api/v1/analyses",
        params={"has_high_risk": True, "page": 1, "page_size": 10},
        headers=auth_headers,
    )
    assert high_risk.status_code == 200
    risk_body = high_risk.json()
    assert risk_body["page"] == 1
    assert risk_body["page_size"] == 10
    assert all(item["high_risk_count"] >= 1 for item in risk_body["items"])
