import anyio
import httpx

from tests.factories import FINANCING_PAGES, RENTAL_PAGES, UNSUPPORTED_PAGES, make_pdf


async def analyze(
    client: httpx.AsyncClient, pages: list[list[str]], headers: dict[str, str]
) -> dict:
    contract = (
        await client.post(
            "/api/v1/contracts",
            files={"file": ("c.pdf", make_pdf(pages), "application/pdf")},
            headers=headers,
        )
    ).json()
    started = await client.post(f"/api/v1/contracts/{contract['id']}/analyses", headers=headers)
    assert started.status_code == 202
    assert started.json()["status"] == "pending"
    return (await client.get(f"/api/v1/analyses/{started.json()['id']}", headers=headers)).json()


async def create_contract(
    client: httpx.AsyncClient, pages: list[list[str]], headers: dict[str, str]
) -> dict:
    return (
        await client.post(
            "/api/v1/contracts",
            files={"file": ("c.pdf", make_pdf(pages), "application/pdf")},
            headers=headers,
        )
    ).json()


async def start_and_wait_analysis(
    client: httpx.AsyncClient, contract_id: str, headers: dict[str, str]
) -> dict:
    started = await client.post(f"/api/v1/contracts/{contract_id}/analyses", headers=headers)
    assert started.status_code == 202
    for _ in range(50):
        current = await client.get(f"/api/v1/analyses/{started.json()['id']}", headers=headers)
        body = current.json()
        if body["status"] in {"completed", "failed"}:
            return body
        await anyio.sleep(0.05)
    return (await client.get(f"/api/v1/analyses/{started.json()['id']}", headers=headers)).json()


async def test_health(client: httpx.AsyncClient) -> None:
    assert (await client.get("/health")).json() == {"status": "ok"}


async def test_financing_contract_flow_with_traceable_findings(
    client: httpx.AsyncClient, auth_headers: dict[str, str]
) -> None:
    analysis = await analyze(client, FINANCING_PAGES, auth_headers)
    assert analysis["status"] == "completed"
    assert analysis["contract_type"] == "financing"
    assert analysis["contract_type_label"] == "Financing"
    assert "does not replace" in analysis["disclaimer"]
    assert analysis["summary"]
    clauses = {c["key"]: c for c in analysis["clauses"]}
    assert {
        "parties",
        "cet",
        "acceleration",
        "collateral",
        "jurisdiction",
        "insurance_fees",
    } <= set(clauses)
    assert clauses["acceleration"]["risk"] == "high"
    assert analysis["clauses"][0]["risk"] == "high"
    for clause in analysis["clauses"]:
        assert clause["quote"] and clause["risk_reason"]
        evidence = clause["evidences"][0]
        assert evidence["page"] in (1, 2)
        assert evidence["x0"] < evidence["x1"] and evidence["top"] < evidence["bottom"]
        assert evidence["page_width"] > 0
    assert clauses["jurisdiction"]["evidences"][0]["page"] == 2
    figures = {f["key"]: f for f in analysis["figures"]}
    assert figures["principal"]["value"] == "300000.00"
    assert figures["term_months"]["value"] == "240"
    assert figures["installment"]["value"] == "2900.00"
    assert figures["amortization_system"]["value"] == "sac"
    assert figures["cet_annual"]["value"] == "10.35"
    assert "R$ 300.000,00" in figures["principal"]["quote"]
    listed = (
        await client.get(
            "/api/v1/analyses",
            params={"contract_ids": analysis["contract_id"]},
            headers=auth_headers,
        )
    ).json()
    assert listed["items"][0]["id"] == analysis["id"]
    assert listed["items"][0]["high_risk_count"] >= 1


async def test_financing_confirmation_calculation_and_divergence(
    client: httpx.AsyncClient, auth_headers: dict[str, str]
) -> None:
    analysis = await analyze(client, FINANCING_PAGES, auth_headers)
    url = f"/api/v1/analyses/{analysis['id']}/financing"
    assert (await client.get(url, headers=auth_headers)).status_code == 404
    payload = {
        "confirmed": True,
        "principal": 300000,
        "annual_rate_percent": 9.5,
        "rate_kind": "nominal",
        "term_months": 240,
        "system": "sac",
        "monthly_fee": 30,
        "extra_amortizations": [{"month": 12, "amount": 20000}],
        "declared_installment": 2900,
        "declared_cet_annual_percent": 10.35,
    }
    response = await client.post(url, json=payload, headers=auth_headers)
    assert response.status_code == 200
    body = response.json()
    assert round(body["first_payment"], 2) == 3655.0
    installment = next(c for c in body["comparisons"] if c["key"] == "installment")
    assert installment["diverges"] is True
    assert installment["difference"] < 0
    assert body["months_saved"] > 0 and body["interest_saved"] > 0
    assert body["with_extras"]["months"] < body["baseline"]["months"] == 240
    assert len(body["baseline_schedule"]) == 240
    assert body["yearly"][0]["year"] == 1 and body["cet_annual_percent"] > 9.5
    saved = (await client.get(url, headers=auth_headers)).json()
    assert saved["inputs"]["principal"] == 300000
    assert saved["first_payment"] == body["first_payment"]


async def test_financing_requires_human_confirmation_and_valid_numbers(
    client: httpx.AsyncClient, auth_headers: dict[str, str]
) -> None:
    url = "/api/v1/analyses/6f9619ff-8b86-d011-b42d-00c04fc964ff/financing"
    base = {
        "principal": 1000,
        "annual_rate_percent": 10,
        "rate_kind": "nominal",
        "term_months": 12,
        "system": "price",
    }
    assert (
        await client.post(url, json={**base, "confirmed": False}, headers=auth_headers)
    ).status_code == 422
    assert (await client.post(url, json={**base}, headers=auth_headers)).status_code == 422
    invalid = await client.post(
        url,
        json={**base, "confirmed": True, "extra_amortizations": [{"month": 99, "amount": 10}]},
        headers=auth_headers,
    )
    assert invalid.status_code == 422
    assert invalid.json()["error"]["code"] == "invalid_financing_inputs"


async def test_rental_contract_flags_auto_renewal_penalty_and_foro(
    client: httpx.AsyncClient, auth_headers: dict[str, str]
) -> None:
    analysis = await analyze(client, RENTAL_PAGES, auth_headers)
    assert analysis["status"] == "completed"
    assert analysis["contract_type"] == "rental"
    assert analysis["figures"] == []
    risks = {c["key"]: c["risk"] for c in analysis["clauses"]}
    assert risks["auto_renewal"] == "high"
    assert risks["penalty"] == "high"
    assert risks["jurisdiction"] == "medium"


async def test_unsupported_contract_fails_with_clear_error(
    client: httpx.AsyncClient, auth_headers: dict[str, str]
) -> None:
    pages = [
        [*UNSUPPORTED_PAGES[0], "Texto adicional para atingir o mínimo de caracteres do documento."]
    ]
    analysis = await analyze(client, pages, auth_headers)
    assert analysis["status"] == "failed"
    assert "Supported types" in analysis["error"]
    assert analysis["clauses"] == []


async def test_analysis_of_unknown_contract_is_404(
    client: httpx.AsyncClient, auth_headers: dict[str, str]
) -> None:
    response = await client.post(
        "/api/v1/contracts/6f9619ff-8b86-d011-b42d-00c04fc964ff/analyses",
        headers=auth_headers,
    )
    assert response.status_code == 404
    assert (
        await client.get(
            "/api/v1/analyses/6f9619ff-8b86-d011-b42d-00c04fc964ff",
            headers=auth_headers,
        )
    ).status_code == 404


async def test_cross_user_isolation_for_analysis_and_financing(
    client: httpx.AsyncClient,
    auth_headers: dict[str, str],
    other_headers: dict[str, str],
) -> None:
    analysis = await analyze(client, FINANCING_PAGES, auth_headers)
    assert (await client.get("/api/v1/analyses", headers=other_headers)).json()["items"] == []
    assert (
        await client.get(f"/api/v1/analyses/{analysis['id']}", headers=other_headers)
    ).status_code == 404
    assert (
        await client.post(
            f"/api/v1/contracts/{analysis['contract_id']}/analyses",
            headers=other_headers,
        )
    ).status_code == 404
    url = f"/api/v1/analyses/{analysis['id']}/financing"
    payload = {
        "confirmed": True,
        "principal": 300000,
        "annual_rate_percent": 9.5,
        "rate_kind": "nominal",
        "term_months": 240,
        "system": "sac",
    }
    assert (await client.post(url, json=payload, headers=other_headers)).status_code == 404
    assert (await client.get(url, headers=other_headers)).status_code == 404


async def test_latest_analysis_listing_for_contract_ids(
    client: httpx.AsyncClient, auth_headers: dict[str, str]
) -> None:
    contract = await create_contract(client, FINANCING_PAGES, auth_headers)
    _ = await start_and_wait_analysis(client, contract["id"], auth_headers)
    second = await start_and_wait_analysis(client, contract["id"], auth_headers)

    listing = await client.get(
        "/api/v1/analyses",
        params={"contract_ids": contract["id"], "page": 1, "page_size": 10},
        headers=auth_headers,
    )
    assert listing.status_code == 200
    listed = listing.json()
    assert listed["total"] == 1
    assert listed["items"][0]["id"] == second["id"]
    assert listed["items"][0]["contract_id"] == contract["id"]
