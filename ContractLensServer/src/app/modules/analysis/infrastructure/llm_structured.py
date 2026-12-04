from abc import ABC, abstractmethod
from collections.abc import Sequence

from pydantic import BaseModel, ValidationError

from app.modules.analysis.application.dtos import (
    ChunkRef,
    ExtractionResult,
    SummaryResult,
    TextPart,
    TypeDetection,
)
from app.modules.analysis.domain.contract_types import (
    ClauseSpec,
    ContractType,
    FigureSpec,
    get_config,
)
from app.modules.analysis.domain.entities import Clause
from app.modules.analysis.domain.errors import LLMOutputInvalidError
from app.modules.analysis.infrastructure.prompt_loader import (
    PROMPT_VERSION,
    load_prompt,
    render_prompt,
)


def parse_structured[T: BaseModel](raw: str, model: type[T]) -> T:
    """Extrai o JSON da resposta (tolera cercas de código) e valida com Pydantic."""
    start, end = raw.find("{"), raw.rfind("}")
    if start == -1 or end <= start:
        raise LLMOutputInvalidError("A resposta do modelo não contém JSON.")
    try:
        return model.model_validate_json(raw[start : end + 1])
    except ValidationError as exc:
        raise LLMOutputInvalidError(
            "A resposta do modelo não segue o formato esperado.",
            details={"errors": exc.error_count()},
        ) from exc


def _clauses_block(specs: Sequence[ClauseSpec]) -> str:
    return "\n".join(f'- key="{s.key}" | {s.label}: {s.description}' for s in specs)


def _figures_block(specs: Sequence[FigureSpec]) -> str:
    if not specs:
        return ""
    lines = "\n".join(f'- key="{s.key}" | {s.label}: {s.description}' for s in specs)
    return f"Números críticos procurados (campo `figures`; omita os que não aparecerem):\n{lines}\n"


def _chunks_block(chunks: Sequence[ChunkRef]) -> str:
    return "\n\n".join(f"[{c.id}] (página {c.page}, {c.kind})\n{c.text}" for c in chunks)


def _summary_clauses_block(clauses: Sequence[Clause]) -> str:
    return (
        "\n".join(f"- [{c.risk.value}] {c.title}: {c.plain_summary}" for c in clauses)
        or "(nenhuma)"
    )


class StructuredLLMGateway(ABC):
    """Implementa o port `LLMGateway` sobre qualquer provedor de texto: só falta `_complete`."""

    @property
    def prompt_version(self) -> str:
        return PROMPT_VERSION

    @abstractmethod
    async def _complete(self, *, system: str, user: str) -> str: ...

    async def _ask[T: BaseModel](self, prompt: str, model: type[T]) -> T:
        raw = await self._complete(system=load_prompt("system"), user=prompt)
        return parse_structured(raw, model)

    async def detect_contract_type(self, sample: str) -> TypeDetection:
        return await self._ask(render_prompt("detect_type", sample=sample), TypeDetection)

    async def extract(
        self,
        contract_type: ContractType,
        part: TextPart,
        clause_specs: Sequence[ClauseSpec],
        figure_specs: Sequence[FigureSpec],
    ) -> ExtractionResult:
        prompt = render_prompt(
            "extract",
            contract_type_label=get_config(contract_type).label,
            clauses_block=_clauses_block(clause_specs),
            figures_block=_figures_block(figure_specs),
            chunks_block=_chunks_block(part.chunks),
        )
        return await self._ask(prompt, ExtractionResult)

    async def summarize(
        self, contract_type: ContractType, clauses: Sequence[Clause]
    ) -> SummaryResult:
        prompt = render_prompt(
            "summarize",
            contract_type_label=get_config(contract_type).label,
            clauses_block=_summary_clauses_block(clauses),
        )
        return await self._ask(prompt, SummaryResult)
