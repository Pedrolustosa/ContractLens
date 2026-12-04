import httpx

from tests.factories import (
    FINANCING_PAGES,
    RENTAL_PAGES,
    UNSUPPORTED_PAGES,
    make_pdf,
)


async def analyze(client: httpx.AsyncClient, pages: list[list[str]]) -> dict:  # type: ignore[type-arg]
    contract = (
        await client.post(
            "/api/v1/contracts", files={"file": ("c.pdf", make_pdf(pages), "application/pdf")}
        )
    ).json()
    started = await client.post(f"/api/v1/contracts/{contract['id']}/analyses")
    assert started.status_code == 202
    assert started.json()["status"] == "pending"
    return (await client.get(f"/api/v1/analyses/{started.json()['id']}")).json()  # type: ignore[no-any-return]


async def test_health(client: httpx.AsyncClient) -> None:
    assert (await client.get("/health")).json() == {"status": "ok"}


async def test_financing_contract_flow_with_traceable_findings(client: httpx.AsyncClient) -> None:
    analysis = await analyze(client, FINANCING_PAGES)

    assert analysis["status"] == "completed"
    assert analysis["contract_type"] == "financing"
    assert analysis["contract_type_label"] == "Financiamento"
    assert "não substitui" in analysis["disclaimer"]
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
    assert analysis["clauses"][0]["risk"] == "high"  # ordenadas por risco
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
        await client.get("/api/v1/analyses", params={"contract_id": analysis["contract_id"]})
    ).json()
    assert listed[0]["id"] == analysis["id"] and listed[0]["high_risk_count"] >= 1


async def test_financing_confirmation_calculation_and_divergence(client: httpx.AsyncClient) -> None:
    analysis = await analyze(client, FINANCING_PAGES)
    url = f"/api/v1/analyses/{analysis['id']}/financing"
    assert (await client.get(url)).status_code == 404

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
    response = await client.post(url, json=payload)

    assert response.status_code == 200
    body = response.json()
    assert round(body["first_payment"], 2) == 3655.0  # 1250 + 2375 de juros + 30 de seguro
    installment = next(c for c in body["comparisons"] if c["key"] == "installment")
    assert installment["diverges"] is True
    assert installment["difference"] < 0
    assert body["months_saved"] > 0 and body["interest_saved"] > 0
    assert body["with_extras"]["months"] < body["baseline"]["months"] == 240
    assert len(body["baseline_schedule"]) == 240
    assert body["yearly"][0]["year"] == 1 and body["cet_annual_percent"] > 9.5

    saved = (await client.get(url)).json()
    assert saved["inputs"]["principal"] == 300000
    assert saved["first_payment"] == body["first_payment"]


async def test_financing_requires_human_confirmation_and_valid_numbers(
    client: httpx.AsyncClient,
) -> None:
    url = "/api/v1/analyses/6f9619ff-8b86-d011-b42d-00c04fc964ff/financing"
    base = {
        "principal": 1000,
        "annual_rate_percent": 10,
        "rate_kind": "nominal",
        "term_months": 12,
        "system": "price",
    }

    assert (await client.post(url, json={**base, "confirmed": False})).status_code == 422
    assert (await client.post(url, json={**base})).status_code == 422
    invalid = await client.post(
        url,
        json={**base, "confirmed": True, "extra_amortizations": [{"month": 99, "amount": 10}]},
    )
    assert invalid.status_code == 422
    assert invalid.json()["error"]["code"] == "invalid_financing_inputs"


async def test_rental_contract_flags_auto_renewal_penalty_and_foro(
    client: httpx.AsyncClient,
) -> None:
    analysis = await analyze(client, RENTAL_PAGES)

    assert analysis["status"] == "completed"
    assert analysis["contract_type"] == "rental"
    assert analysis["figures"] == []
    risks = {c["key"]: c["risk"] for c in analysis["clauses"]}
    assert risks["auto_renewal"] == "high"
    assert risks["penalty"] == "high"
    assert risks["jurisdiction"] == "medium"


async def test_unsupported_contract_fails_with_clear_error(client: httpx.AsyncClient) -> None:
    pages = [
        [*UNSUPPORTED_PAGES[0], "Texto adicional para atingir o mínimo de caracteres do documento."]
    ]

    analysis = await analyze(client, pages)

    assert analysis["status"] == "failed"
    assert "Tipos suportados" in analysis["error"]
    assert analysis["clauses"] == []


async def test_analysis_of_unknown_contract_is_404(client: httpx.AsyncClient) -> None:
    response = await client.post("/api/v1/contracts/6f9619ff-8b86-d011-b42d-00c04fc964ff/analyses")

    assert response.status_code == 404
    assert (
        await client.get("/api/v1/analyses/6f9619ff-8b86-d011-b42d-00c04fc964ff")
    ).status_code == 404
