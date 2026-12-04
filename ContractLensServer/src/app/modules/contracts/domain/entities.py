from dataclasses import dataclass
from datetime import datetime
from typing import Literal
from uuid import UUID, uuid4

from app.modules.contracts.domain.errors import InvalidPdfError, ScannedPdfError
from app.shared.text_normalization import normalize_text
from app.shared.timestamps import utcnow

MIN_TEXT_CHARS = 50
type ChunkKind = Literal["text", "table"]


@dataclass(frozen=True, slots=True)
class BoundingBox:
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
    id: str
    page: int
    order: int
    text: str
    bbox: BoundingBox
    kind: ChunkKind = "text"


@dataclass(frozen=True, slots=True)
class Contract:
    id: UUID
    owner_id: UUID
    filename: str
    filename_normalized: str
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
        owner_id: UUID,
        filename: str,
        size_bytes: int,
        sha256: str,
        pages: tuple[PageSize, ...],
    ) -> Contract:
        if not filename.lower().endswith(".pdf"):
            raise InvalidPdfError("Please upload a PDF file.")
        contract_id = uuid4()
        return cls(
            id=contract_id,
            owner_id=owner_id,
            filename=filename,
            filename_normalized=normalize_text(filename),
            storage_key=f"{contract_id}.pdf",
            size_bytes=size_bytes,
            sha256=sha256,
            page_count=len(pages),
            pages=pages,
            created_at=utcnow(),
        )


def ensure_selectable_text(chunks: list[TextChunk]) -> None:
    total = sum(len(chunk.text.strip()) for chunk in chunks)
    if total < MIN_TEXT_CHARS:
        raise ScannedPdfError(
            "This PDF looks like a scanned document (no selectable text). "
            "We currently only accept PDFs with selectable text. Export the PDF from the "
            "original file or run OCR before uploading."
        )
