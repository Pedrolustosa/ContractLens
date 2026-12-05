import re
from uuid import UUID

from app.modules.reports.application.ports import (
    AnalysisReportSource,
    FinancingReportSource,
    ReportRenderer,
)
from app.modules.reports.domain.entities import AnalysisReport


def sanitize_filename(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9 ._-]+", "_", name).strip(" ._")
    return cleaned or "relatorio"


class GenerateAnalysisReport:
    def __init__(
        self,
        analysis_source: AnalysisReportSource,
        financing_source: FinancingReportSource,
        renderer: ReportRenderer,
    ) -> None:
        self._analysis_source = analysis_source
        self._financing_source = financing_source
        self._renderer = renderer

    async def execute(self, analysis_id: UUID, owner_id: UUID) -> tuple[bytes, str]:
        base = await self._analysis_source.get_completed(analysis_id, owner_id)
        financing = await self._financing_source.get_confirmed(analysis_id, owner_id)
        report = AnalysisReport(
            product_name=base.product_name,
            contract_filename=base.contract_filename,
            contract_type_label=base.contract_type_label,
            analyzed_at=base.analyzed_at,
            summary=base.summary,
            legal_notice=base.legal_notice,
            clauses=base.clauses,
            financing=financing,
        )
        pdf = self._renderer.render(report)
        stem = sanitize_filename(report.contract_filename.rsplit(".", 1)[0])
        return pdf, f"relatorio-{stem}.pdf"
