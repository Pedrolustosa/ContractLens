from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from uuid import UUID, uuid4

from app.modules.analysis.domain.contract_types import ContractType
from app.modules.analysis.domain.errors import InvalidAnalysisTransitionError
from app.modules.analysis.domain.risk import RiskLevel
from app.shared.utils import utcnow

DISCLAIMER = (
    "Esta análise é um apoio à leitura e não substitui a orientação de um advogado "
    "ou de um consultor financeiro."
)


class JobStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass(frozen=True, slots=True)
class BoundingBox:
    x0: float
    top: float
    x1: float
    bottom: float


@dataclass(frozen=True, slots=True)
class Evidence:
    """Onde o achado está no PDF: página, posição e dimensão da página (para escalar)."""

    chunk_id: str
    page: int
    page_width: float
    page_height: float
    bbox: BoundingBox


@dataclass(frozen=True, slots=True)
class Clause:
    id: str
    key: str
    title: str
    quote: str
    plain_summary: str
    risk: RiskLevel
    risk_reason: str
    values: dict[str, str]
    evidences: tuple[Evidence, ...]


@dataclass(frozen=True, slots=True)
class FinancingFigure:
    key: str
    label: str
    value: str
    raw_text: str
    quote: str
    evidences: tuple[Evidence, ...]


@dataclass(slots=True)
class Analysis:
    id: UUID
    contract_id: UUID
    status: JobStatus
    created_at: datetime
    updated_at: datetime
    prompt_version: str = ""
    contract_type: ContractType | None = None
    summary: str | None = None
    clauses: list[Clause] = field(default_factory=list)
    figures: list[FinancingFigure] = field(default_factory=list)
    error: str | None = None

    @classmethod
    def create(cls, contract_id: UUID) -> Analysis:
        now = utcnow()
        return cls(
            id=uuid4(),
            contract_id=contract_id,
            status=JobStatus.PENDING,
            created_at=now,
            updated_at=now,
        )

    @property
    def high_risk_count(self) -> int:
        return sum(1 for clause in self.clauses if clause.risk == RiskLevel.HIGH)

    def mark_running(self, prompt_version: str = "") -> None:
        if self.status not in (JobStatus.PENDING, JobStatus.FAILED):
            raise InvalidAnalysisTransitionError(f"Análise já está {self.status.value}.")
        self.status = JobStatus.RUNNING
        self.prompt_version = prompt_version
        self.error = None
        self.updated_at = utcnow()

    def complete(
        self,
        *,
        contract_type: ContractType,
        summary: str,
        clauses: Sequence[Clause],
        figures: Sequence[FinancingFigure],
    ) -> None:
        if self.status != JobStatus.RUNNING:
            raise InvalidAnalysisTransitionError("Só é possível concluir uma análise em execução.")
        self.status = JobStatus.COMPLETED
        self.contract_type = contract_type
        self.summary = summary
        self.clauses = list(clauses)
        self.figures = list(figures)
        self.updated_at = utcnow()

    def fail(self, message: str) -> None:
        self.status = JobStatus.FAILED
        self.error = message
        self.updated_at = utcnow()
