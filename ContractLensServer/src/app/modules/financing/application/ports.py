from types import TracebackType
from typing import Protocol, Self
from uuid import UUID

from app.modules.financing.domain.entities import FinancingInputs


class FinancingScenarioRepository(Protocol):
    async def get(self, analysis_id: UUID) -> FinancingInputs | None: ...

    async def upsert(self, analysis_id: UUID, inputs: FinancingInputs) -> None: ...

    async def delete(self, analysis_id: UUID) -> bool: ...


class AnalysisAccessPolicy(Protocol):
    async def ensure_accessible_financing(self, analysis_id: UUID, owner_id: UUID) -> None: ...


class FinancingUnitOfWork(Protocol):
    @property
    def scenarios(self) -> FinancingScenarioRepository: ...

    async def __aenter__(self) -> Self: ...

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None: ...

    async def commit(self) -> None: ...
