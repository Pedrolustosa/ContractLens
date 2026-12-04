from collections.abc import Awaitable, Callable, Sequence

import structlog

from app.modules.analysis.application.dtos import (
    ExtractionResult,
    SummaryResult,
    TextPart,
    TypeDetection,
)
from app.modules.analysis.application.ports import LLMGateway
from app.modules.analysis.domain.contract_types import ClauseSpec, ContractType, FigureSpec
from app.modules.analysis.domain.entities import Clause
from app.modules.analysis.domain.errors import LLMOutputInvalidError

logger = structlog.get_logger()


class RetryingLLMGateway:
    """Repete chamadas cuja saída não passou na validação Pydantic (tentativas limitadas)."""

    def __init__(self, inner: LLMGateway, max_retries: int) -> None:
        self._inner = inner
        self._max_retries = max_retries

    @property
    def prompt_version(self) -> str:
        return self._inner.prompt_version

    async def _with_retry[T](self, name: str, call: Callable[[], Awaitable[T]]) -> T:
        attempts = self._max_retries + 1
        last_error: LLMOutputInvalidError | None = None
        for attempt in range(1, attempts + 1):
            try:
                return await call()
            except LLMOutputInvalidError as exc:
                last_error = exc
                logger.warning("llm_output_invalid", call=name, attempt=attempt, attempts=attempts)
        raise LLMOutputInvalidError(
            f"O modelo não retornou uma resposta válida após {attempts} tentativas.",
            details={"call": name},
        ) from last_error

    async def detect_contract_type(self, sample: str) -> TypeDetection:
        return await self._with_retry("detect", lambda: self._inner.detect_contract_type(sample))

    async def extract(
        self,
        contract_type: ContractType,
        part: TextPart,
        clause_specs: Sequence[ClauseSpec],
        figure_specs: Sequence[FigureSpec],
    ) -> ExtractionResult:
        return await self._with_retry(
            "extract",
            lambda: self._inner.extract(contract_type, part, clause_specs, figure_specs),
        )

    async def summarize(
        self, contract_type: ContractType, clauses: Sequence[Clause]
    ) -> SummaryResult:
        return await self._with_retry(
            "summarize", lambda: self._inner.summarize(contract_type, clauses)
        )
