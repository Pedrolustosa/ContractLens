from dataclasses import replace
from decimal import Decimal
from uuid import uuid4

from fastapi import FastAPI

from app.modules.analysis.domain.contract_types import ContractType
from app.modules.analysis.domain.entities import (
    Analysis,
    BoundingBox,
    Clause,
    Evidence,
    JobStatus,
)
from app.modules.analysis.domain.risk import RiskLevel
from app.modules.analysis.infrastructure.repository import SqlAlchemyAnalysisUnitOfWork
from app.modules.contracts.domain.entities import BoundingBox as ContractBox
from app.modules.contracts.domain.entities import (
    Contract,
    PageSize,
    TextChunk,
)
from app.modules.contracts.infrastructure.repository import SqlAlchemyContractsUnitOfWork
from app.modules.financing.domain.entities import (
    AmortizationSystem,
    DeclaredValues,
    ExtraAmortization,
    FinancingInputs,
    RateKind,
)
from app.modules.financing.infrastructure.repository import SqlAlchemyFinancingUnitOfWork


async def test_contract_repository_roundtrip(app: FastAPI) -> None:
    factory = app.state.session_factory
    contract = Contract.create(
        filename="c.pdf", size_bytes=10, sha256="a" * 64, pages=(PageSize(1, 595.0, 842.0),)
    )
    chunks = [
        TextChunk("p1-b1", 1, 1, "segundo", ContractBox(1, 20, 30, 40)),
        TextChunk("p1-b0", 1, 0, "primeiro", ContractBox(1, 2, 3, 4), kind="table"),
    ]

    async with SqlAlchemyContractsUnitOfWork(factory) as uow:
        await uow.contracts.add(contract, chunks)
        await uow.commit()
    async with SqlAlchemyContractsUnitOfWork(factory) as uow:
        loaded = await uow.contracts.get(contract.id)
        stored = await uow.contracts.get_chunks(contract.id)
        listed = await uow.contracts.list_all()
        missing = await uow.contracts.get(uuid4())

    assert loaded == contract
    assert [c.text for c in stored] == ["primeiro", "segundo"]
    assert stored[0].kind == "table" and stored[0].bbox == ContractBox(1, 2, 3, 4)
    assert [c.id for c in listed] == [contract.id]
    assert missing is None


async def test_analysis_repository_roundtrip_and_filter(app: FastAPI) -> None:
    factory = app.state.session_factory
    contract_id = uuid4()
    analysis = Analysis.create(contract_id)
    other = Analysis.create(uuid4())
    evidence = Evidence("p1-b0", 1, 595.0, 842.0, BoundingBox(1, 2, 3, 4))
    clause = Clause(
        "c1",
        "penalty",
        "Multa",
        "Multa de 20%",
        "Resumo",
        RiskLevel.HIGH,
        "Alta",
        {"valores": "20%"},
        (evidence,),
    )

    async with SqlAlchemyAnalysisUnitOfWork(factory) as uow:
        await uow.analyses.add(analysis)
        await uow.analyses.add(other)
        await uow.commit()
    analysis.mark_running("v1")
    analysis.complete(contract_type=ContractType.RENTAL, summary="ok", clauses=[clause], figures=[])
    async with SqlAlchemyAnalysisUnitOfWork(factory) as uow:
        await uow.analyses.save(analysis)
        await uow.commit()
    async with SqlAlchemyAnalysisUnitOfWork(factory) as uow:
        loaded = await uow.analyses.get(analysis.id)
        filtered = await uow.analyses.list_all(contract_id)
        everything = await uow.analyses.list_all()

    assert loaded is not None
    assert loaded.status == JobStatus.COMPLETED
    assert loaded.clauses == [clause]
    assert loaded.contract_type == ContractType.RENTAL
    assert [a.id for a in filtered] == [analysis.id]
    assert len(everything) == 2


async def test_financing_repository_upsert(app: FastAPI) -> None:
    factory = app.state.session_factory
    analysis_id = uuid4()
    inputs = FinancingInputs(
        principal=Decimal("300000"),
        annual_rate_percent=Decimal("9.5"),
        rate_kind=RateKind.NOMINAL,
        term_months=240,
        system=AmortizationSystem.SAC,
        extra_amortizations=(ExtraAmortization(12, Decimal("5000")),),
        declared=DeclaredValues(installment=Decimal("2900")),
    )

    async with SqlAlchemyFinancingUnitOfWork(factory) as uow:
        assert await uow.scenarios.get(analysis_id) is None
        await uow.scenarios.upsert(analysis_id, inputs)
        await uow.commit()
    updated = replace(inputs, term_months=180)
    async with SqlAlchemyFinancingUnitOfWork(factory) as uow:
        await uow.scenarios.upsert(analysis_id, updated)
        await uow.commit()
    async with SqlAlchemyFinancingUnitOfWork(factory) as uow:
        assert await uow.scenarios.get(analysis_id) == updated
