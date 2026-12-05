from types import TracebackType
from typing import Self
from uuid import UUID, uuid4

import pytest

from app.modules.analysis.application.use_cases import RunAnalysis
from app.modules.analysis.domain.entities import Analysis, JobStatus
from app.modules.analysis.domain.events import AnalysisDeleted
from app.modules.analysis.infrastructure.event_handlers import delete_analyses_for_deleted_contract
from app.modules.analysis.infrastructure.llm_fake import FakeLLMGateway
from app.modules.contracts.application.use_cases import DeleteContract
from app.modules.contracts.domain.entities import Contract, PageSize
from app.modules.contracts.domain.errors import ContractNotFoundError
from app.modules.contracts.domain.events import ContractDeleted
from app.modules.financing.infrastructure.event_handlers import (
    delete_financing_for_deleted_analysis,
)
from app.shared.events import EventBus
from tests.factories import chunk
from tests.fakes import InMemoryAnalysisUnitOfWork, StaticTextReader


class FakeContractsRepository:
    def __init__(self, store: dict[UUID, Contract]) -> None:
        self._store = store

    async def get_for_owner(self, contract_id: UUID, owner_id: UUID) -> Contract | None:
        contract = self._store.get(contract_id)
        if contract is None or contract.owner_id != owner_id:
            return None
        return contract

    async def delete_for_owner(self, contract_id: UUID, owner_id: UUID) -> bool:
        contract = await self.get_for_owner(contract_id, owner_id)
        if contract is None:
            return False
        del self._store[contract_id]
        return True


class FakeContractsUnitOfWork:
    def __init__(self, store: dict[UUID, Contract]) -> None:
        self.contracts = FakeContractsRepository(store)
        self.commits = 0

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        return None

    async def commit(self) -> None:
        self.commits += 1


class FakeStorage:
    def __init__(self, *, fail: bool = False) -> None:
        self.deleted: list[str] = []
        self._fail = fail
        self.order: list[str] | None = None

    async def delete(self, storage_key: str) -> None:
        if self.order is not None:
            self.order.append("storage")
        if self._fail:
            raise RuntimeError("storage unavailable")
        self.deleted.append(storage_key)


class FakeFinancingScenarios:
    def __init__(self, store: set[UUID]) -> None:
        self._store = store

    async def delete(self, analysis_id: UUID) -> bool:
        if analysis_id not in self._store:
            return False
        self._store.remove(analysis_id)
        return True


class FakeFinancingUnitOfWork:
    def __init__(self, store: set[UUID]) -> None:
        self.scenarios = FakeFinancingScenarios(store)
        self.commits = 0

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        return None

    async def commit(self) -> None:
        self.commits += 1


def make_contract(owner_id: UUID | None = None) -> Contract:
    return Contract.create(
        owner_id=owner_id or uuid4(),
        filename="contract.pdf",
        size_bytes=10,
        sha256="abc",
        pages=(PageSize(page=1, width=595, height=842),),
    )


async def test_delete_contract_requires_ownership() -> None:
    contract = make_contract()
    store = {contract.id: contract}
    use_case = DeleteContract(FakeContractsUnitOfWork(store), FakeStorage(), EventBus())
    with pytest.raises(ContractNotFoundError):
        await use_case.execute(contract.id, uuid4())
    assert contract.id in store


async def test_delete_contract_commits_then_deletes_file_then_publishes_event() -> None:
    contract = make_contract()
    store = {contract.id: contract}
    uow = FakeContractsUnitOfWork(store)
    storage = FakeStorage()
    order: list[str] = []
    storage.order = order
    events: list[ContractDeleted] = []
    bus = EventBus()

    async def collect(event: ContractDeleted) -> None:
        order.append("event")
        events.append(event)

    bus.subscribe(ContractDeleted, collect)

    original_commit = uow.commit

    async def tracked_commit() -> None:
        order.append("commit")
        await original_commit()

    uow.commit = tracked_commit  # type: ignore[method-assign]

    await DeleteContract(uow, storage, bus).execute(contract.id, contract.owner_id)
    assert contract.id not in store
    assert storage.deleted == [contract.storage_key]
    assert events[0].contract_id == contract.id
    assert order == ["commit", "storage", "event"]


async def test_delete_contract_keeps_db_delete_when_storage_fails() -> None:
    contract = make_contract()
    store = {contract.id: contract}
    events: list[ContractDeleted] = []
    bus = EventBus()

    async def collect(event: ContractDeleted) -> None:
        events.append(event)

    bus.subscribe(ContractDeleted, collect)
    await DeleteContract(
        FakeContractsUnitOfWork(store), FakeStorage(fail=True), bus
    ).execute(contract.id, contract.owner_id)
    assert contract.id not in store
    assert events[0].contract_id == contract.id


async def test_analysis_consumer_is_idempotent_and_publishes_analysis_deleted() -> None:
    owner_id = uuid4()
    contract_id = uuid4()
    analysis = Analysis.create(contract_id, owner_id)
    store = {analysis.id: analysis}
    events: list[AnalysisDeleted] = []
    bus = EventBus()

    async def collect(event: AnalysisDeleted) -> None:
        events.append(event)

    bus.subscribe(AnalysisDeleted, collect)
    handler = delete_analyses_for_deleted_contract(
        analysis_uow_factory=lambda: InMemoryAnalysisUnitOfWork(store),
        event_bus=bus,
    )
    event = ContractDeleted(contract_id=contract_id, owner_id=owner_id)
    await handler(event)
    await handler(event)
    assert store == {}
    assert [item.analysis_id for item in events] == [analysis.id]


async def test_financing_consumer_is_idempotent() -> None:
    analysis_id = uuid4()
    store = {analysis_id}
    handler = delete_financing_for_deleted_analysis(
        financing_uow_factory=lambda: FakeFinancingUnitOfWork(store)
    )
    event = AnalysisDeleted(analysis_id=analysis_id)
    await handler(event)
    await handler(event)
    assert store == set()


async def test_run_analysis_discards_when_contract_was_deleted() -> None:
    store: dict[UUID, Analysis] = {}
    analysis = Analysis.create(uuid4(), uuid4())
    store[analysis.id] = analysis
    await RunAnalysis(
        uow_factory=lambda: InMemoryAnalysisUnitOfWork(store),
        text_reader=StaticTextReader([], exists=False),
        llm=FakeLLMGateway(),
        event_bus=EventBus(),
        part_max_chars=120,
    ).execute(analysis.id)
    assert store[analysis.id].status != JobStatus.FAILED
    assert store[analysis.id].error is None


async def test_run_analysis_discards_when_analysis_row_was_removed() -> None:
    store: dict[UUID, Analysis] = {}
    analysis = Analysis.create(uuid4(), uuid4())
    store[analysis.id] = analysis

    class RemoveAnalysisReader:
        async def ensure_exists(self, contract_id: UUID, owner_id: UUID) -> None:
            return None

        async def read(self, contract_id: UUID, owner_id: UUID):
            del store[analysis.id]
            return await StaticTextReader(
                [
                    chunk(
                        "p1-b0",
                        "CONTRATO DE LOCAÇÃO. O LOCADOR cede ao LOCATÁRIO o imóvel locado.",
                    )
                ]
            ).read(contract_id, owner_id)

    await RunAnalysis(
        uow_factory=lambda: InMemoryAnalysisUnitOfWork(store),
        text_reader=RemoveAnalysisReader(),
        llm=FakeLLMGateway(),
        event_bus=EventBus(),
        part_max_chars=120,
    ).execute(analysis.id)
    assert analysis.id not in store
