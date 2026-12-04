from collections.abc import Callable
from uuid import UUID

from app.modules.analysis.application.dtos import ChunkRef, ContractTextSnapshot
from app.modules.analysis.domain.entities import BoundingBox
from app.modules.contracts.application.dtos import ContractText
from app.modules.contracts.application.use_cases import GetContractText


class ContractsModuleTextReader:
    """Adapter (anti-corruption layer): traduz o texto do módulo `contracts` para `analysis`."""

    def __init__(self, use_case_factory: Callable[[], GetContractText]) -> None:
        self._use_case_factory = use_case_factory

    async def ensure_exists(self, contract_id: UUID) -> None:
        await self._use_case_factory().execute(contract_id)

    async def read(self, contract_id: UUID) -> ContractTextSnapshot:
        text: ContractText = await self._use_case_factory().execute(contract_id)
        sizes = {page.page: page for page in text.contract.pages}
        return ContractTextSnapshot(
            chunks=tuple(
                ChunkRef(
                    id=chunk.id,
                    page=chunk.page,
                    text=chunk.text,
                    kind=chunk.kind,
                    bbox=BoundingBox(
                        chunk.bbox.x0, chunk.bbox.top, chunk.bbox.x1, chunk.bbox.bottom
                    ),
                    page_width=sizes[chunk.page].width,
                    page_height=sizes[chunk.page].height,
                )
                for chunk in text.chunks
            )
        )
