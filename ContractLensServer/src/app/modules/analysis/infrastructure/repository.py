from collections.abc import Sequence
from typing import Any, TypedDict, cast
from uuid import UUID

from sqlalchemy import and_, delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.analysis.application.dtos import AnalysesListParams, AnalysesListResult
from app.modules.analysis.domain.contract_types import ContractType
from app.modules.analysis.domain.entities import (
    Analysis,
    BoundingBox,
    Clause,
    Evidence,
    FinancingFigure,
    JobStatus,
)
from app.modules.analysis.domain.risk import RiskLevel
from app.modules.analysis.infrastructure.models import AnalysisModel
from app.shared.database import SqlAlchemyUnitOfWork
from app.shared.timestamps import ensure_utc


class EvidenceRecord(TypedDict):
    chunk_id: str
    page: int
    page_width: float
    page_height: float
    bbox: list[float]


class ClauseRecord(TypedDict):
    id: str
    key: str
    title: str
    quote: str
    plain_summary: str
    risk: str
    risk_reason: str
    values: dict[str, str]
    evidences: list[EvidenceRecord]


class FigureRecord(TypedDict):
    key: str
    label: str
    value: str
    raw_text: str
    quote: str
    evidences: list[EvidenceRecord]


def _evidence_to_dict(evidence: Evidence) -> EvidenceRecord:
    return {
        "chunk_id": evidence.chunk_id,
        "page": evidence.page,
        "page_width": evidence.page_width,
        "page_height": evidence.page_height,
        "bbox": [evidence.bbox.x0, evidence.bbox.top, evidence.bbox.x1, evidence.bbox.bottom],
    }


def _evidence_from_dict(data: EvidenceRecord) -> Evidence:
    x0, top, x1, bottom = data["bbox"]
    return Evidence(
        chunk_id=data["chunk_id"],
        page=data["page"],
        page_width=data["page_width"],
        page_height=data["page_height"],
        bbox=BoundingBox(x0, top, x1, bottom),
    )


def _clause_to_dict(clause: Clause) -> ClauseRecord:
    return {
        "id": clause.id,
        "key": clause.key,
        "title": clause.title,
        "quote": clause.quote,
        "plain_summary": clause.plain_summary,
        "risk": clause.risk.value,
        "risk_reason": clause.risk_reason,
        "values": clause.values,
        "evidences": [_evidence_to_dict(e) for e in clause.evidences],
    }


def _clause_from_dict(data: ClauseRecord) -> Clause:
    return Clause(
        id=data["id"],
        key=data["key"],
        title=data["title"],
        quote=data["quote"],
        plain_summary=data["plain_summary"],
        risk=RiskLevel(data["risk"]),
        risk_reason=data["risk_reason"],
        values=dict(data["values"]),
        evidences=tuple(_evidence_from_dict(e) for e in data["evidences"]),
    )


def _figure_to_dict(figure: FinancingFigure) -> FigureRecord:
    return {
        "key": figure.key,
        "label": figure.label,
        "value": figure.value,
        "raw_text": figure.raw_text,
        "quote": figure.quote,
        "evidences": [_evidence_to_dict(e) for e in figure.evidences],
    }


def _figure_from_dict(data: FigureRecord) -> FinancingFigure:
    return FinancingFigure(
        key=data["key"],
        label=data["label"],
        value=data["value"],
        raw_text=data["raw_text"],
        quote=data["quote"],
        evidences=tuple(_evidence_from_dict(e) for e in data["evidences"]),
    )


def _to_entity(model: AnalysisModel) -> Analysis:
    return Analysis(
        id=model.id,
        contract_id=model.contract_id,
        owner_id=model.owner_id,
        status=JobStatus(model.status),
        created_at=ensure_utc(model.created_at),
        updated_at=ensure_utc(model.updated_at),
        prompt_version=model.prompt_version,
        contract_type=ContractType(model.contract_type) if model.contract_type else None,
        summary=model.summary,
        clauses=[_clause_from_dict(cast(ClauseRecord, c)) for c in model.clauses],
        figures=[_figure_from_dict(cast(FigureRecord, f)) for f in model.figures],
        error=model.error,
    )


def _apply(model: AnalysisModel, analysis: Analysis) -> None:
    model.contract_id = analysis.contract_id
    model.owner_id = analysis.owner_id
    model.status = analysis.status.value
    model.contract_type = analysis.contract_type.value if analysis.contract_type else None
    model.summary = analysis.summary
    model.clauses = cast(list[dict[str, Any]], [_clause_to_dict(c) for c in analysis.clauses])
    model.figures = cast(list[dict[str, Any]], [_figure_to_dict(f) for f in analysis.figures])
    model.clause_count = len(analysis.clauses)
    model.high_risk_count = analysis.high_risk_count
    model.error = analysis.error
    model.prompt_version = analysis.prompt_version
    model.created_at = analysis.created_at
    model.updated_at = analysis.updated_at


class SqlAlchemyAnalysisRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, analysis: Analysis) -> None:
        model = AnalysisModel(id=analysis.id)
        _apply(model, analysis)
        self._session.add(model)

    async def save(self, analysis: Analysis) -> None:
        model = await self._session.get(AnalysisModel, analysis.id)
        if model is None:
            await self.add(analysis)
            return
        _apply(model, analysis)

    async def get(self, analysis_id: UUID) -> Analysis | None:
        model = await self._session.get(AnalysisModel, analysis_id)
        return _to_entity(model) if model else None

    async def get_for_owner(self, analysis_id: UUID, owner_id: UUID) -> Analysis | None:
        result = await self._session.scalars(
            select(AnalysisModel).where(
                AnalysisModel.id == analysis_id,
                AnalysisModel.owner_id == owner_id,
            )
        )
        model = result.first()
        return _to_entity(model) if model else None

    async def list_by_owner(self, owner_id: UUID, params: AnalysesListParams) -> AnalysesListResult:
        if params.contract_ids:
            latest_per_contract = (
                select(
                    AnalysisModel.contract_id.label("contract_id"),
                    func.max(AnalysisModel.created_at).label("max_created_at"),
                )
                .where(
                    AnalysisModel.owner_id == owner_id,
                    AnalysisModel.contract_id.in_(params.contract_ids),
                )
                .group_by(AnalysisModel.contract_id)
                .subquery()
            )
            statement = (
                select(AnalysisModel)
                .join(
                    latest_per_contract,
                    and_(
                        AnalysisModel.contract_id == latest_per_contract.c.contract_id,
                        AnalysisModel.created_at == latest_per_contract.c.max_created_at,
                    ),
                )
                .where(AnalysisModel.owner_id == owner_id)
            )
        else:
            statement = select(AnalysisModel).where(AnalysisModel.owner_id == owner_id)

        if params.status is not None:
            statement = statement.where(AnalysisModel.status == params.status.value)
        if params.has_high_risk is True:
            statement = statement.where(AnalysisModel.high_risk_count > 0)
        if params.has_high_risk is False:
            statement = statement.where(AnalysisModel.high_risk_count == 0)

        statement = statement.order_by(AnalysisModel.created_at.desc())
        count_stmt = select(func.count()).select_from(statement.subquery())
        statement = statement.offset((params.page - 1) * params.page_size).limit(params.page_size)
        total = int((await self._session.scalar(count_stmt)) or 0)
        items = tuple(_to_entity(model) for model in await self._session.scalars(statement))
        return AnalysesListResult(
            items=items,
            total=total,
            page=params.page,
            page_size=params.page_size,
        )

    async def list_interrupted(self) -> Sequence[Analysis]:
        result = await self._session.scalars(
            select(AnalysisModel).where(
                AnalysisModel.status.in_([JobStatus.PENDING.value, JobStatus.RUNNING.value])
            )
        )
        return [_to_entity(model) for model in result]

    async def delete_for_contract(self, contract_id: UUID, owner_id: UUID) -> Sequence[UUID]:
        ids = list(
            await self._session.scalars(
                select(AnalysisModel.id).where(
                    AnalysisModel.contract_id == contract_id,
                    AnalysisModel.owner_id == owner_id,
                )
            )
        )
        if ids:
            await self._session.execute(
                delete(AnalysisModel).where(
                    AnalysisModel.contract_id == contract_id,
                    AnalysisModel.owner_id == owner_id,
                )
            )
            await self._session.flush()
        return ids

    async def has_in_progress_for_contract(self, contract_id: UUID, owner_id: UUID) -> bool:
        analysis_id = await self._session.scalar(
            select(AnalysisModel.id)
            .where(
                AnalysisModel.contract_id == contract_id,
                AnalysisModel.owner_id == owner_id,
                AnalysisModel.status.in_([JobStatus.PENDING.value, JobStatus.RUNNING.value]),
            )
            .limit(1)
        )
        return analysis_id is not None


class SqlAlchemyAnalysisUnitOfWork(SqlAlchemyUnitOfWork):
    analyses: SqlAlchemyAnalysisRepository

    def _init_repositories(self) -> None:
        self.analyses = SqlAlchemyAnalysisRepository(self.session)
