from collections.abc import Sequence
from dataclasses import dataclass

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
