from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from app.modules.analysis.domain.contract_types import CONTRACT_TYPE_CONFIGS, ContractType
from app.modules.analysis.domain.entities import (
    DISCLAIMER,
    Analysis,
    Clause,
    Evidence,
    FinancingFigure,
    JobStatus,
)
from app.modules.analysis.domain.risk import RiskLevel


class EvidenceOut(BaseModel):
    chunk_id: str
    page: int
    page_width: float
    page_height: float
    x0: float
    top: float
    x1: float
    bottom: float

    @classmethod
    def from_entity(cls, evidence: Evidence) -> EvidenceOut:
        return cls(
            chunk_id=evidence.chunk_id,
            page=evidence.page,
            page_width=evidence.page_width,
            page_height=evidence.page_height,
            x0=evidence.bbox.x0,
            top=evidence.bbox.top,
            x1=evidence.bbox.x1,
            bottom=evidence.bbox.bottom,
        )


class ClauseOut(BaseModel):
    id: str
    key: str
    title: str
    quote: str
    plain_summary: str
    risk: RiskLevel
    risk_reason: str
    values: dict[str, str]
    evidences: list[EvidenceOut]

    @classmethod
    def from_entity(cls, clause: Clause) -> ClauseOut:
        return cls(
            id=clause.id,
            key=clause.key,
            title=clause.title,
            quote=clause.quote,
            plain_summary=clause.plain_summary,
            risk=clause.risk,
            risk_reason=clause.risk_reason,
            values=clause.values,
            evidences=[EvidenceOut.from_entity(e) for e in clause.evidences],
        )


class FigureOut(BaseModel):
    key: str
    label: str
    value: str
    raw_text: str
    quote: str
    evidences: list[EvidenceOut]

    @classmethod
    def from_entity(cls, figure: FinancingFigure) -> FigureOut:
        return cls(
            key=figure.key,
            label=figure.label,
            value=figure.value,
            raw_text=figure.raw_text,
            quote=figure.quote,
            evidences=[EvidenceOut.from_entity(e) for e in figure.evidences],
        )


class AnalysisSummaryOut(BaseModel):
    id: UUID
    contract_id: UUID
    status: JobStatus
    contract_type: ContractType | None
    clause_count: int
    high_risk_count: int
    created_at: datetime

    @classmethod
    def from_entity(cls, analysis: Analysis) -> AnalysisSummaryOut:
        return cls(
            id=analysis.id,
            contract_id=analysis.contract_id,
            status=analysis.status,
            contract_type=analysis.contract_type,
            clause_count=len(analysis.clauses),
            high_risk_count=analysis.high_risk_count,
            created_at=analysis.created_at,
        )


class AnalysisOut(BaseModel):
    id: UUID
    contract_id: UUID
    status: JobStatus
    contract_type: ContractType | None
    contract_type_label: str | None
    summary: str | None
    clauses: list[ClauseOut]
    figures: list[FigureOut]
    error: str | None
    disclaimer: str
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_entity(cls, analysis: Analysis) -> AnalysisOut:
        label = (
            CONTRACT_TYPE_CONFIGS[analysis.contract_type].label if analysis.contract_type else None
        )
        return cls(
            id=analysis.id,
            contract_id=analysis.contract_id,
            status=analysis.status,
            contract_type=analysis.contract_type,
            contract_type_label=label,
            summary=analysis.summary,
            clauses=[ClauseOut.from_entity(c) for c in analysis.clauses],
            figures=[FigureOut.from_entity(f) for f in analysis.figures],
            error=analysis.error,
            disclaimer=DISCLAIMER,
            created_at=analysis.created_at,
            updated_at=analysis.updated_at,
        )


class AnalysesListOut(BaseModel):
    items: list[AnalysisSummaryOut]
    total: int
    page: int
    page_size: int
