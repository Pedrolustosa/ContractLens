from collections.abc import Sequence
from types import TracebackType
from typing import Protocol, Self
from uuid import UUID

from app.modules.analysis.application.dtos import (
    AnalysesListParams,
    AnalysesListResult,
    ContractTextSnapshot,
    ExtractionResult,
    SummaryResult,
    TextPart,
    TypeDetection,
)
from app.modules.analysis.domain.contract_types import ClauseSpec, ContractType, FigureSpec
from app.modules.analysis.domain.entities import Analysis, Clause


class LLMGateway(Protocol):
    @property
    def prompt_version(self) -> str: ...

    async def detect_contract_type(self, sample: str) -> TypeDetection: ...

    async def extract(
        self,
        contract_type: ContractType,
        part: TextPart,
        clause_specs: Sequence[ClauseSpec],
        figure_specs: Sequence[FigureSpec],
    ) -> ExtractionResult: ...

    async def summarize(
        self, contract_type: ContractType, clauses: Sequence[Clause]
    ) -> SummaryResult: ...


class ContractTextReader(Protocol):
    async def ensure_exists(self, contract_id: UUID, owner_id: UUID) -> None: ...

    async def read(self, contract_id: UUID, owner_id: UUID) -> ContractTextSnapshot: ...


class AnalysisRepository(Protocol):
    async def add(self, analysis: Analysis) -> None: ...

    async def save(self, analysis: Analysis) -> None: ...

    async def get(self, analysis_id: UUID) -> Analysis | None: ...

    async def get_for_owner(self, analysis_id: UUID, owner_id: UUID) -> Analysis | None: ...

    async def list_by_owner(
        self, owner_id: UUID, params: AnalysesListParams
    ) -> AnalysesListResult: ...

    async def list_interrupted(self) -> Sequence[Analysis]: ...

    async def delete_for_contract(self, contract_id: UUID, owner_id: UUID) -> Sequence[UUID]: ...

    async def has_in_progress_for_contract(self, contract_id: UUID, owner_id: UUID) -> bool: ...


class AnalysisUnitOfWork(Protocol):
    @property
    def analyses(self) -> AnalysisRepository: ...

    async def __aenter__(self) -> Self: ...

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None: ...

    async def commit(self) -> None: ...
