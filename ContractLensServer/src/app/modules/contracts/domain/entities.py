from dataclasses import dataclass
from datetime import datetime
from typing import Literal
from uuid import UUID, uuid4

from app.modules.contracts.domain.errors import InvalidPdfError, ScannedPdfError
from app.shared.utils import utcnow

MIN_TEXT_CHARS = 50
"""Abaixo disso o PDF é tratado como escaneado (sem texto selecionável)."""

type ChunkKind = Literal["text", "table"]


@dataclass(frozen=True, slots=True)
class BoundingBox:
    """Retângulo em pontos PDF, com origem no topo esquerdo da página."""

    x0: float
    top: float
    x1: float
    bottom: float


@dataclass(frozen=True, slots=True)
class PageSize:
    page: int
    width: float
    height: float


@dataclass(frozen=True, slots=True)
class TextChunk:
    """Trecho do documento com página e posição, base da rastreabilidade."""

    id: str
    page: int
    order: int
    text: str
    bbox: BoundingBox
    kind: ChunkKind = "text"


@dataclass(frozen=True, slots=True)
class Contract:
    id: UUID
    filename: str
    storage_key: str
    size_bytes: int
    sha256: str
    page_count: int
    pages: tuple[PageSize, ...]
    created_at: datetime

    @classmethod
    def create(
        cls,
        *,
        filename: str,
        size_bytes: int,
        sha256: str,
        pages: tuple[PageSize, ...],
    ) -> Contract:
        if not filename.lower().endswith(".pdf"):
            raise InvalidPdfError("Envie um arquivo PDF.")
        contract_id = uuid4()
        return cls(
            id=contract_id,
            filename=filename,
            storage_key=f"{contract_id}.pdf",
            size_bytes=size_bytes,
            sha256=sha256,
            page_count=len(pages),
            pages=pages,
            created_at=utcnow(),
        )


def ensure_selectable_text(chunks: list[TextChunk]) -> None:
    """Regra do MVP: aceita apenas PDFs com texto selecionável."""
    total = sum(len(chunk.text.strip()) for chunk in chunks)
    if total < MIN_TEXT_CHARS:
        raise ScannedPdfError(
            "Este PDF parece ser um documento escaneado (sem texto selecionável). "
            "No momento só aceitamos PDFs com texto selecionável. Gere o PDF a partir do "
            "arquivo original ou aplique OCR antes de enviar."
        )
