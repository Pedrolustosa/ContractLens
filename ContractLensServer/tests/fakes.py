"""Dublês em memória para testar casos de uso sem banco."""

from collections.abc import Sequence
from types import TracebackType
from typing import Self
from uuid import UUID

from app.modules.analysis.application.dtos import ChunkRef, ContractTextSnapshot
from app.modules.analysis.domain.entities import Analysis
from app.modules.contracts.domain.errors import ContractNotFoundError


class InMemoryAnalysisRepository:
    def __init__(self, store: dict[UUID, Analysis]) -> None:
        self._store = store

    async def add(self, analysis: Analysis) -> None:
        self._store[analysis.id] = analysis

    async def save(self, analysis: Analysis) -> None:
        self._store[analysis.id] = analysis

    async def get(self, analysis_id: UUID) -> Analysis | None:
        return self._store.get(analysis_id)

    async def list_all(self, contract_id: UUID | None = None) -> Sequence[Analysis]:
        return [a for a in self._store.values() if contract_id in (None, a.contract_id)]


class InMemoryAnalysisUnitOfWork:
    def __init__(self, store: dict[UUID, Analysis]) -> None:
        self.analyses = InMemoryAnalysisRepository(store)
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


class StaticTextReader:
    def __init__(self, chunks: Sequence[ChunkRef], *, exists: bool = True) -> None:
        self._chunks = tuple(chunks)
        self._exists = exists

    async def ensure_exists(self, contract_id: UUID) -> None:
        if not self._exists:
            raise ContractNotFoundError(contract_id)

    async def read(self, contract_id: UUID) -> ContractTextSnapshot:
        await self.ensure_exists(contract_id)
        return ContractTextSnapshot(chunks=self._chunks)
