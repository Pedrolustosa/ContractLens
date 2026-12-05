from collections.abc import Callable
from uuid import UUID

from app.modules.analysis.application.use_cases import GetAnalysis
from app.modules.analysis.domain.entities import JobStatus
from app.modules.analysis.domain.errors import AnalysisNotFoundError as AnalysisModuleNotFoundError
from app.modules.contracts.application.use_cases import GetContract
from app.modules.contracts.domain.errors import ContractNotFoundError
from app.modules.reports.domain.entities import (
    LEGAL_NOTICE,
    PRODUCT_NAME,
    AnalysisReport,
    ReportClause,
    ReportRiskLevel,
    sort_clauses_by_risk,
)
from app.modules.reports.domain.errors import AnalysisNotFoundError, AnalysisNotReadyError

TYPE_LABELS_PT = {
    "rental": "Locação",
    "services": "Serviços",
    "financing": "Financiamento",
    "unknown": "Não identificado",
}


class AnalysisModuleReportSource:
    def __init__(
        self,
        get_analysis_factory: Callable[[], GetAnalysis],
        get_contract_factory: Callable[[], GetContract],
    ) -> None:
        self._get_analysis_factory = get_analysis_factory
        self._get_contract_factory = get_contract_factory

    async def get_completed(self, analysis_id: UUID, owner_id: UUID) -> AnalysisReport:
        try:
            analysis = await self._get_analysis_factory().execute(analysis_id, owner_id)
        except AnalysisModuleNotFoundError as exc:
            raise AnalysisNotFoundError(analysis_id) from exc
        if analysis.status != JobStatus.COMPLETED:
            raise AnalysisNotReadyError()
        try:
            contract = await self._get_contract_factory().execute(analysis.contract_id, owner_id)
        except ContractNotFoundError as exc:
            raise AnalysisNotFoundError(analysis_id) from exc
        type_key = analysis.contract_type.value if analysis.contract_type else "unknown"
        clauses = sort_clauses_by_risk(
            [
                ReportClause(
                    title=clause.title,
                    risk=ReportRiskLevel(clause.risk.value),
                    risk_reason=clause.risk_reason,
                    plain_summary=clause.plain_summary,
                    quote=clause.quote,
                    page=clause.evidences[0].page if clause.evidences else 1,
                )
                for clause in analysis.clauses
            ]
        )
        return AnalysisReport(
            product_name=PRODUCT_NAME,
            contract_filename=contract.filename,
            contract_type_label=TYPE_LABELS_PT.get(type_key, TYPE_LABELS_PT["unknown"]),
            analyzed_at=analysis.updated_at,
            summary=analysis.summary or "",
            legal_notice=LEGAL_NOTICE,
            clauses=clauses,
            financing=None,
        )
