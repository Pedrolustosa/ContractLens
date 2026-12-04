from decimal import Decimal
from uuid import uuid4

from fastapi import FastAPI

from app.modules.analysis.application.dtos import AnalysesListParams
from app.modules.analysis.domain.contract_types import ContractType
from app.modules.analysis.domain.entities import Analysis, BoundingBox, Clause, Evidence, JobStatus
from app.modules.analysis.domain.risk import RiskLevel
from app.modules.analysis.infrastructure.repository import SqlAlchemyAnalysisUnitOfWork
from app.modules.auth.domain.entities import User
from app.modules.auth.domain.value_objects import Email
from app.modules.auth.infrastructure.repository import SqlAlchemyAuthUnitOfWork
from app.modules.contracts.domain.entities import BoundingBox as ContractBox
from app.modules.contracts.domain.entities import Contract, PageSize, TextChunk
from app.modules.contracts.infrastructure.repository import SqlAlchemyContractsUnitOfWork
from app.modules.financing.domain.entities import (
    AmortizationSystem,
    DeclaredValues,
    ExtraAmortization,
    FinancingInputs,
    RateKind,
)
from app.modules.financing.infrastructure.repository import SqlAlchemyFinancingUnitOfWork


async def test_user_repository_roundtrip_and_email_case(app: FastAPI) -> None:
    factory = app.state.session_factory
    user = User.create(email=Email("Owner@Example.com"), password_hash="hash")
    async with SqlAlchemyAuthUnitOfWork(factory) as uow:
        await uow.users.add(user)
        await uow.commit()
    async with SqlAlchemyAuthUnitOfWork(factory) as uow:
        by_id = await uow.users.get(user.id)
        by_email = await uow.users.get_by_email("owner@example.com")
        missing = await uow.users.get_by_email("other@example.com")
    assert by_id == user
    assert by_email == user
    assert missing is None


async def test_contract_repository_roundtrip(app: FastAPI) -> None:
    factory = app.state.session_factory
    owner_id = uuid4()
    other_owner = uuid4()
    contract = Contract.create(
        owner_id=owner_id,
        filename="c.pdf",
        size_bytes=10,
        sha256="a" * 64,
        pages=(PageSize(1, 595.0, 842.0),),
    )
    chunks = [
        TextChunk("p1-b1", 1, 1, "segundo", ContractBox(1, 20, 30, 40)),
        TextChunk("p1-b0", 1, 0, "primeiro", ContractBox(1, 2, 3, 4), kind="table"),
    ]
    async with SqlAlchemyContractsUnitOfWork(factory) as uow:
        await uow.contracts.add(contract, chunks)
        await uow.commit()
    async with SqlAlchemyContractsUnitOfWork(factory) as uow:
        loaded = await uow.contracts.get_for_owner(contract.id, owner_id)
        foreign = await uow.contracts.get_for_owner(contract.id, other_owner)
        stored = await uow.contracts.get_chunks(contract.id)
        listed, total = await uow.contracts.list_by_owner(
            owner_id,
            search_normalized=None,
            sort="created_at_desc",
            page=1,
            page_size=10,
        )
        missing = await uow.contracts.get_for_owner(uuid4(), owner_id)
    assert loaded == contract
    assert foreign is None
    assert [c.text for c in stored] == ["primeiro", "segundo"]
    assert stored[0].kind == "table" and stored[0].bbox == ContractBox(1, 2, 3, 4)
    assert [c.id for c in listed] == [contract.id]
    assert total == 1
    assert missing is None


async def test_analysis_repository_roundtrip_and_filter(app: FastAPI) -> None:
    factory = app.state.session_factory
    owner_id = uuid4()
    contract_id = uuid4()
    analysis = Analysis.create(contract_id, owner_id)
    other = Analysis.create(uuid4(), owner_id)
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
        filtered = await uow.analyses.list_by_owner(
            owner_id,
            AnalysesListParams(
                contract_ids=(contract_id,),
                status=None,
                has_high_risk=None,
                page=1,
                page_size=10,
            ),
        )
        everything = await uow.analyses.list_by_owner(
            owner_id,
            AnalysesListParams(
                contract_ids=None,
                status=None,
                has_high_risk=None,
                page=1,
                page_size=10,
            ),
        )
        foreign = await uow.analyses.get_for_owner(analysis.id, uuid4())
    assert loaded is not None
    assert loaded.status == JobStatus.COMPLETED
    assert loaded.clauses == [clause]
    assert loaded.contract_type == ContractType.RENTAL
    assert [a.id for a in filtered.items] == [analysis.id]
    assert len(everything.items) == 2
    assert foreign is None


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
    async with SqlAlchemyFinancingUnitOfWork(factory) as uow:
        loaded = await uow.scenarios.get(analysis_id)
    assert loaded == inputs
