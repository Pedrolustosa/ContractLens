from decimal import Decimal
from io import BytesIO
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas as pdfcanvas
from reportlab.platypus import (
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from app.modules.reports.domain.entities import (
    AnalysisReport,
    FinancingSection,
    ReportClause,
    ReportRiskLevel,
)

ASSETS = Path(__file__).resolve().parent / "assets"
FONT_REG = "ReportVera"
FONT_BOLD = "ReportVeraBold"

RISK_COLORS = {
    ReportRiskLevel.HIGH: colors.HexColor("#B91C1C"),
    ReportRiskLevel.MEDIUM: colors.HexColor("#C2410C"),
    ReportRiskLevel.LOW: colors.HexColor("#15803D"),
}


def _register_fonts() -> None:
    if FONT_REG in pdfmetrics.getRegisteredFontNames():
        return
    pdfmetrics.registerFont(TTFont(FONT_REG, str(ASSETS / "Vera.ttf")))
    pdfmetrics.registerFont(TTFont(FONT_BOLD, str(ASSETS / "VeraBd.ttf")))


def _money(value: Decimal) -> str:
    quantized = value.quantize(Decimal("0.01"))
    formatted = f"{quantized:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {formatted}"


def _percent(value: Decimal) -> str:
    quantized = value.quantize(Decimal("0.01"))
    formatted = f"{quantized:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{formatted}%"


def _format_value(value: Decimal | None, unit: str) -> str:
    if value is None:
        return "—"
    if unit == "percent":
        return _percent(value)
    return _money(value)


class _NumberedCanvas(pdfcanvas.Canvas):  # type: ignore[misc]
    def __init__(self, *args: object, legal_notice: str = "", **kwargs: object) -> None:
        super().__init__(*args, **kwargs)
        self._saved_page_states: list[dict[str, object]] = []
        self._legal_notice = legal_notice

    def showPage(self) -> None:
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self) -> None:
        page_count = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_footer(page_count)
            pdfcanvas.Canvas.showPage(self)
        pdfcanvas.Canvas.save(self)

    def _draw_footer(self, page_count: int) -> None:
        self.saveState()
        self.setFont(FONT_REG, 8)
        self.setFillColor(colors.HexColor("#57534E"))
        y = 14 * mm
        self.drawString(18 * mm, y, f"Página {self._pageNumber} de {page_count}")
        notice = self._legal_notice
        if len(notice) > 110:
            notice = notice[:107] + "..."
        self.drawString(18 * mm, y - 4 * mm, notice)
        self.restoreState()


class PdfReportRenderer:
    def render(self, report: AnalysisReport) -> bytes:
        _register_fonts()
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            leftMargin=18 * mm,
            rightMargin=18 * mm,
            topMargin=18 * mm,
            bottomMargin=24 * mm,
            title=f"Relatório — {report.contract_filename}",
            author=report.product_name,
        )
        styles = self._styles()
        story: list[object] = []
        story.extend(self._header(report, styles))
        story.append(Spacer(1, 6 * mm))
        notice_table = Table(
            [[Paragraph(report.legal_notice, styles["notice"])]],
            colWidths=[doc.width],
        )
        notice_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FEF3C7")),
                    ("BOX", (0, 0), (-1, -1), 0.8, colors.HexColor("#D97706")),
                    ("LEFTPADDING", (0, 0), (-1, -1), 8),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                    ("TOPPADDING", (0, 0), (-1, -1), 8),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ]
            )
        )
        story.append(notice_table)
        story.append(Spacer(1, 8 * mm))
        story.append(Paragraph("Resumo", styles["h2"]))
        story.append(Paragraph(self._escape(report.summary).replace("\n", "<br/>"), styles["body"]))
        story.append(Spacer(1, 6 * mm))
        story.append(Paragraph("Painel de riscos", styles["h2"]))
        story.append(self._risk_panel(report, styles, doc.width))
        story.append(Spacer(1, 6 * mm))
        story.append(Paragraph("Cláusulas", styles["h2"]))
        for clause in report.clauses:
            story.append(self._clause_block(clause, styles, doc.width))
            story.append(Spacer(1, 4 * mm))
        if report.financing is not None:
            story.append(Spacer(1, 4 * mm))
            story.append(Paragraph("Financiamento confirmado", styles["h2"]))
            story.extend(self._financing_blocks(report.financing, styles, doc.width))

        doc.build(
            story,
            canvasmaker=lambda *args, **kwargs: _NumberedCanvas(
                *args, legal_notice=report.legal_notice, **kwargs
            ),
        )
        return buffer.getvalue()

    def _styles(self) -> dict[str, ParagraphStyle]:
        base = getSampleStyleSheet()
        return {
            "product": ParagraphStyle(
                "product",
                parent=base["Normal"],
                fontName=FONT_BOLD,
                fontSize=16,
                textColor=colors.HexColor("#1C1917"),
                spaceAfter=2 * mm,
            ),
            "meta": ParagraphStyle(
                "meta",
                parent=base["Normal"],
                fontName=FONT_REG,
                fontSize=10,
                textColor=colors.HexColor("#44403C"),
                leading=14,
            ),
            "h2": ParagraphStyle(
                "h2",
                parent=base["Heading2"],
                fontName=FONT_BOLD,
                fontSize=12,
                textColor=colors.HexColor("#1C1917"),
                spaceBefore=2 * mm,
                spaceAfter=3 * mm,
            ),
            "body": ParagraphStyle(
                "body",
                parent=base["Normal"],
                fontName=FONT_REG,
                fontSize=10,
                leading=14,
                alignment=TA_JUSTIFY,
                textColor=colors.HexColor("#292524"),
            ),
            "notice": ParagraphStyle(
                "notice",
                parent=base["Normal"],
                fontName=FONT_BOLD,
                fontSize=9,
                leading=12,
                alignment=TA_LEFT,
                textColor=colors.HexColor("#92400E"),
            ),
            "clause_title": ParagraphStyle(
                "clause_title",
                parent=base["Normal"],
                fontName=FONT_BOLD,
                fontSize=11,
                textColor=colors.HexColor("#1C1917"),
            ),
            "small": ParagraphStyle(
                "small",
                parent=base["Normal"],
                fontName=FONT_REG,
                fontSize=9,
                leading=12,
                textColor=colors.HexColor("#44403C"),
            ),
            "quote": ParagraphStyle(
                "quote",
                parent=base["Normal"],
                fontName=FONT_REG,
                fontSize=9,
                leading=12,
                textColor=colors.HexColor("#1C1917"),
                leftIndent=4,
            ),
            "seal": ParagraphStyle(
                "seal",
                parent=base["Normal"],
                fontName=FONT_BOLD,
                fontSize=8,
                textColor=colors.white,
                alignment=TA_CENTER,
            ),
            "table_cell": ParagraphStyle(
                "table_cell",
                parent=base["Normal"],
                fontName=FONT_REG,
                fontSize=8,
                leading=11,
            ),
            "table_header": ParagraphStyle(
                "table_header",
                parent=base["Normal"],
                fontName=FONT_BOLD,
                fontSize=8,
                leading=11,
            ),
        }

    def _header(self, report: AnalysisReport, styles: dict[str, ParagraphStyle]) -> list[object]:
        when = report.analyzed_at.strftime("%d/%m/%Y %H:%M UTC")
        return [
            Paragraph(report.product_name, styles["product"]),
            Paragraph(
                f"<b>Arquivo:</b> {self._escape(report.contract_filename)}<br/>"
                f"<b>Tipo:</b> {self._escape(report.contract_type_label)}<br/>"
                f"<b>Data da análise:</b> {when}",
                styles["meta"],
            ),
        ]

    def _risk_panel(
        self, report: AnalysisReport, styles: dict[str, ParagraphStyle], width: float
    ) -> Table:
        counts = report.risk_counts
        data = [
            [
                Paragraph("Nível", styles["table_header"]),
                Paragraph("Quantidade", styles["table_header"]),
            ],
            [
                Paragraph("Alto", styles["table_cell"]),
                Paragraph(str(counts[ReportRiskLevel.HIGH]), styles["table_cell"]),
            ],
            [
                Paragraph("Médio", styles["table_cell"]),
                Paragraph(str(counts[ReportRiskLevel.MEDIUM]), styles["table_cell"]),
            ],
            [
                Paragraph("Baixo", styles["table_cell"]),
                Paragraph(str(counts[ReportRiskLevel.LOW]), styles["table_cell"]),
            ],
        ]
        table = Table(data, colWidths=[width * 0.5, width * 0.5])
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E7E5E4")),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D6D3D1")),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )
        return table

    def _clause_block(
        self, clause: ReportClause, styles: dict[str, ParagraphStyle], width: float
    ) -> KeepTogether:
        seal_color = RISK_COLORS[clause.risk]
        seal = Table(
            [[Paragraph(clause.risk.label_pt, styles["seal"])]],
            colWidths=[28 * mm],
        )
        seal.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), seal_color),
                    ("TOPPADDING", (0, 0), (-1, -1), 3),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ]
            )
        )
        header = Table(
            [[Paragraph(self._escape(clause.title), styles["clause_title"]), seal]],
            colWidths=[width - 36 * mm, 32 * mm],
        )
        header.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FAFAF9")),
                    ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#D6D3D1")),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )
        return KeepTogether(
            [
                header,
                Spacer(1, 2 * mm),
                Paragraph(
                    f"<b>Justificativa:</b> {self._escape(clause.risk_reason)}",
                    styles["small"],
                ),
                Spacer(1, 1 * mm),
                Paragraph(
                    f"<b>Resumo:</b> {self._escape(clause.plain_summary)}",
                    styles["small"],
                ),
                Spacer(1, 1 * mm),
                Paragraph(
                    f"<b>Trecho original (página {clause.page}):</b> "
                    f"“{self._escape(clause.quote)}”",
                    styles["quote"],
                ),
            ]
        )

    def _financing_blocks(
        self, section: FinancingSection, styles: dict[str, ParagraphStyle], width: float
    ) -> list[object]:
        confirmed = section.confirmed
        blocks: list[object] = [
            Paragraph(
                "<b>Dados confirmados</b><br/>"
                f"Principal: {_money(confirmed.principal)} · "
                f"Taxa anual: {_percent(confirmed.annual_rate_percent)} "
                f"({self._escape(confirmed.rate_kind)}) · "
                f"Prazo: {confirmed.term_months} meses · "
                f"Sistema: {self._escape(confirmed.system.upper())} · "
                f"Taxa mensal/seguro: {_money(confirmed.monthly_fee)} · "
                f"Taxas iniciais: {_money(confirmed.upfront_fees)}",
                styles["body"],
            ),
            Spacer(1, 4 * mm),
            Paragraph("Comparativo declarado × recalculado", styles["h2"]),
        ]
        rows = [
            [
                Paragraph("Indicador", styles["table_header"]),
                Paragraph("Declarado", styles["table_header"]),
                Paragraph("Recalculado", styles["table_header"]),
                Paragraph("Diferença", styles["table_header"]),
                Paragraph("Divergência", styles["table_header"]),
            ]
        ]
        style_commands: list[tuple[object, ...]] = [
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E7E5E4")),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D6D3D1")),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]
        for index, item in enumerate(section.comparisons, start=1):
            rows.append(
                [
                    Paragraph(self._escape(item.label), styles["table_cell"]),
                    Paragraph(_format_value(item.declared, item.unit), styles["table_cell"]),
                    Paragraph(_format_value(item.calculated, item.unit), styles["table_cell"]),
                    Paragraph(_format_value(item.difference, item.unit), styles["table_cell"]),
                    Paragraph("Sim" if item.diverges else "Não", styles["table_cell"]),
                ]
            )
            if item.diverges:
                style_commands.append(
                    ("BACKGROUND", (0, index), (-1, index), colors.HexColor("#FEE2E2"))
                )
        table = Table(
            rows,
            colWidths=[
                width * 0.32,
                width * 0.17,
                width * 0.17,
                width * 0.17,
                width * 0.17,
            ],
        )
        table.setStyle(TableStyle(style_commands))
        blocks.append(table)
        blocks.append(Spacer(1, 4 * mm))
        blocks.append(
            Paragraph(
                f"<b>Custo total:</b> {_money(section.total_cost)}<br/>"
                f"<b>Total de juros:</b> {_money(section.total_interest)}<br/>"
                f"<b>Efeito das amortizações extras:</b> "
                f"economia de {_money(section.interest_saved)} em juros e "
                f"{section.months_saved} mês(es) a menos no prazo.",
                styles["body"],
            )
        )
        return blocks

    @staticmethod
    def _escape(value: str) -> str:
        return (
            value.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
        )
