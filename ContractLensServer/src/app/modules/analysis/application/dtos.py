from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, Field

from app.modules.analysis.domain.contract_types import ContractType
from app.modules.analysis.domain.entities import BoundingBox
from app.modules.analysis.domain.risk import RiskLevel


@dataclass(frozen=True, slots=True)
class ChunkRef:
    """Trecho enviado ao LLM; o `id` volta nas respostas para ligar o achado à posição no PDF."""

    id: str
    page: int
    text: str
    kind: Literal["text", "table"]
    bbox: BoundingBox
    page_width: float
    page_height: float


@dataclass(frozen=True, slots=True)
class TextPart:
    index: int
    chunks: tuple[ChunkRef, ...]

    @property
    def char_count(self) -> int:
        return sum(len(chunk.text) for chunk in self.chunks)


@dataclass(frozen=True, slots=True)
class ContractTextSnapshot:
    chunks: tuple[ChunkRef, ...]


# --- Saídas estruturadas do LLM (validadas com Pydantic) ---


class TypeDetection(BaseModel):
    contract_type: ContractType
    confidence: float = Field(ge=0, le=1)
    reason: str = ""


class ExtractedClause(BaseModel):
    key: str
    quote: str
    chunk_ids: list[str] = Field(default_factory=list)
    plain_summary: str
    risk: RiskLevel = RiskLevel.LOW
    risk_reason: str = ""
    values: dict[str, str] = Field(default_factory=dict)


class ExtractedFigure(BaseModel):
    key: str
    value: str
    raw_text: str = ""
    chunk_ids: list[str] = Field(default_factory=list)


class ExtractionResult(BaseModel):
    clauses: list[ExtractedClause] = Field(default_factory=list)
    figures: list[ExtractedFigure] = Field(default_factory=list)


class SummaryResult(BaseModel):
    summary: str = Field(min_length=1)
