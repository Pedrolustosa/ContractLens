from collections.abc import Sequence
from types import TracebackType
from typing import Protocol, Self
from uuid import UUID

from app.modules.contracts.application.dtos import ExtractedDocument
from app.modules.contracts.domain.entities import Contract, TextChunk


class ContractRepository(Protocol):
    async def add(self, contract: Contract, chunks: Sequence[TextChunk]) -> None: ...

    async def get_for_owner(self, contract_id: UUID, owner_id: UUID) -> Contract | None: ...

    async def list_by_owner(
        self,
        owner_id: UUID,
        *,
        search_normalized: str | None,
        sort: str,
        page: int,
        page_size: int,
    ) -> tuple[Sequence[Contract], int]: ...

    async def get_chunks(self, contract_id: UUID) -> Sequence[TextChunk]: ...

    async def delete_for_owner(self, contract_id: UUID, owner_id: UUID) -> bool: ...


class FileStorage(Protocol):
    async def save(self, key: str, content: bytes) -> None: ...

    async def read(self, key: str) -> bytes: ...

    async def delete(self, key: str) -> None: ...


class PdfTextExtractor(Protocol):
    def extract(self, content: bytes) -> ExtractedDocument: ...


class ContractsUnitOfWork(Protocol):
    @property
    def contracts(self) -> ContractRepository: ...

    async def __aenter__(self) -> Self: ...

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None: ...

    async def commit(self) -> None: ...
