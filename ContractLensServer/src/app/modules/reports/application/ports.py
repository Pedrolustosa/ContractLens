from typing import Protocol
from uuid import UUID

from app.modules.reports.domain.entities import AnalysisReport, FinancingSection


class AnalysisReportSource(Protocol):
    async def get_completed(self, analysis_id: UUID, owner_id: UUID) -> AnalysisReport: ...


class FinancingReportSource(Protocol):
    async def get_confirmed(self, analysis_id: UUID, owner_id: UUID) -> FinancingSection | None: ...


class ReportRenderer(Protocol):
    def render(self, report: AnalysisReport) -> bytes: ...
