from datetime import UTC, datetime
from decimal import Decimal
from uuid import uuid4

import pytest

from app.modules.reports.application.use_cases import GenerateAnalysisReport, sanitize_filename
from app.modules.reports.domain.entities import (
    LEGAL_NOTICE,
    PRODUCT_NAME,
    AnalysisReport,
    FinancingComparisonRow,
    FinancingConfirmedInputs,
    FinancingSection,
    ReportClause,
    ReportRiskLevel,
    sort_clauses_by_risk,
)
from app.modules.reports.domain.errors import AnalysisNotReadyError


def make_clause(risk: ReportRiskLevel, title: str) -> ReportClause:
    return ReportClause(
        title=title,
        risk=risk,
        risk_reason=f"Motivo {title}",
        plain_summary=f"Resumo {title}",
        quote=f"Trecho original com acentuação: condição {title}",
        page=1,
    )


def make_report(*, financing: FinancingSection | None = None) -> AnalysisReport:
    clauses = sort_clauses_by_risk(
        [
            make_clause(ReportRiskLevel.LOW, "Partes"),
            make_clause(ReportRiskLevel.HIGH, "Aceleração"),
            make_clause(ReportRiskLevel.MEDIUM, "Foro"),
        ]
    )
    return AnalysisReport(
        product_name=PRODUCT_NAME,
        contract_filename="contrato_financiamento.pdf",
        contract_type_label="Financiamento",
        analyzed_at=datetime(2026, 12, 4, 15, 30, tzinfo=UTC),
        summary="Resumo em português com acentuação: análise concluída.",
        legal_notice=LEGAL_NOTICE,
        clauses=clauses,
        financing=financing,
    )


def make_financing() -> FinancingSection:
    return FinancingSection(
        confirmed=FinancingConfirmedInputs(
            principal=Decimal("300000"),
            annual_rate_percent=Decimal("9.5"),
            rate_kind="nominal",
            term_months=240,
            system="sac",
            monthly_fee=Decimal("30"),
            upfront_fees=Decimal("0"),
        ),
        comparisons=(
            FinancingComparisonRow(
                label="Primeira parcela",
                declared=Decimal("2900"),
                calculated=Decimal("3655"),
                difference=Decimal("-755"),
                diverges=True,
                unit="money",
            ),
            FinancingComparisonRow(
                label="CET anual",
                declared=Decimal("10.35"),
                calculated=Decimal("10.80"),
                difference=Decimal("-0.45"),
                diverges=True,
                unit="percent",
            ),
        ),
        total_cost=Decimal("530000"),
        total_interest=Decimal("230000"),
        interest_saved=Decimal("12000"),
        months_saved=8,
    )


class FakeAnalysisSource:
    def __init__(self, report: AnalysisReport | None = None, *, not_ready: bool = False) -> None:
        self.report = report or make_report()
        self.not_ready = not_ready

    async def get_completed(self, analysis_id, owner_id):
        if self.not_ready:
            raise AnalysisNotReadyError()
        return self.report


class FakeFinancingSource:
    def __init__(self, section: FinancingSection | None = None) -> None:
        self.section = section

    async def get_confirmed(self, analysis_id, owner_id):
        return self.section


class CapturingRenderer:
    def __init__(self) -> None:
        self.report: AnalysisReport | None = None

    def render(self, report: AnalysisReport) -> bytes:
        self.report = report
        return b"%PDF-fake"


async def test_generate_report_without_financing_keeps_risk_order() -> None:
    renderer = CapturingRenderer()
    pdf, filename = await GenerateAnalysisReport(
        FakeAnalysisSource(),
        FakeFinancingSource(None),
        renderer,
    ).execute(uuid4(), uuid4())
    assert pdf.startswith(b"%PDF")
    assert filename.startswith("relatorio-")
    assert renderer.report is not None
    assert renderer.report.financing is None
    assert [c.risk for c in renderer.report.clauses] == [
        ReportRiskLevel.HIGH,
        ReportRiskLevel.MEDIUM,
        ReportRiskLevel.LOW,
    ]


async def test_generate_report_with_financing_section() -> None:
    renderer = CapturingRenderer()
    financing = make_financing()
    await GenerateAnalysisReport(
        FakeAnalysisSource(),
        FakeFinancingSource(financing),
        renderer,
    ).execute(uuid4(), uuid4())
    assert renderer.report is not None
    assert renderer.report.financing == financing


async def test_generate_report_rejects_incomplete_analysis() -> None:
    with pytest.raises(AnalysisNotReadyError):
        await GenerateAnalysisReport(
            FakeAnalysisSource(not_ready=True),
            FakeFinancingSource(None),
            CapturingRenderer(),
        ).execute(uuid4(), uuid4())


def test_sanitize_filename_keeps_safe_chars_only() -> None:
    assert sanitize_filename("contrato@#finança!.pdf") == "contrato_finan_a_.pdf"
    assert sanitize_filename("???") == "relatorio"
