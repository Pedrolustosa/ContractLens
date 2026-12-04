from collections.abc import Sequence
from dataclasses import dataclass
from typing import Literal

from app.modules.contracts.domain.entities import Contract, PageSize, TextChunk


@dataclass(frozen=True, slots=True)
class ExtractedDocument:
    pages: tuple[PageSize, ...]
    chunks: Sequence[TextChunk]


@dataclass(frozen=True, slots=True)
class ContractText:
    contract: Contract
    chunks: Sequence[TextChunk]


@dataclass(frozen=True, slots=True)
class ContractFile:
    filename: str
    content: bytes


type ContractSort = Literal["created_at_desc", "created_at_asc", "filename_asc", "filename_desc"]


@dataclass(frozen=True, slots=True)
class ContractListParams:
    search: str | None
    sort: ContractSort
    page: int
    page_size: int


@dataclass(frozen=True, slots=True)
class ContractListResult:
    items: Sequence[Contract]
    total: int
    page: int
    page_size: int
