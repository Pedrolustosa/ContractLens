"""Fábricas de PDFs de teste (texto selecionável, tabela e escaneado) e de objetos de domínio."""

import io

from pypdf import PdfWriter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle

from app.modules.analysis.application.dtos import ChunkRef
from app.modules.analysis.domain.entities import BoundingBox


def make_pdf(pages: list[list[str]]) -> bytes:
    """Cada linha vira uma linha do PDF; string vazia gera um espaço (novo bloco)."""
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    for lines in pages:
        y = 800.0
        pdf.setFont("Helvetica", 10)
        for line in lines:
            if line:
                pdf.drawString(50, y, line)
            y -= 14
        pdf.showPage()
    pdf.save()
    return buffer.getvalue()


def make_scanned_pdf() -> bytes:
    """PDF sem camada de texto (página em branco), como um documento escaneado."""
    writer = PdfWriter()
    writer.add_blank_page(width=595, height=842)
    buffer = io.BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


def make_table_pdf() -> bytes:
    buffer = io.BytesIO()
    table = Table(
        [["Parcela", "Valor"], ["1", "R$ 3.625,00"], ["2", "R$ 3.620,00"]],
        style=TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.black)]),
    )
    SimpleDocTemplate(buffer, pagesize=A4).build([table])
    return buffer.getvalue()


FINANCING_PAGES: list[list[str]] = [
    [
        "CONTRATO DE FINANCIAMENTO COM ALIENAÇÃO FIDUCIÁRIA",
        "",
        "Pelo presente instrumento, de um lado o BANCO EXEMPLO S.A., doravante CREDOR, e de outro lado",
        "MARIA DA SILVA, doravante DEVEDOR, qualificados neste contrato, celebram o presente financiamento.",
        "",
        "CLÁUSULA 1 - O valor financiado é de R$ 300.000,00 (trezentos mil reais), pago ao vendedor.",
        "",
        "CLÁUSULA 2 - A taxa de juros nominal é de 9,50% ao ano e a taxa de juros efetiva é de 9,92% a.a.",
        "O Custo Efetivo Total (CET) é de 10,35% ao ano.",
        "",
        "CLÁUSULA 3 - O prazo é de 240 meses, com parcelas mensais calculadas pelo Sistema de",
        "Amortização Constante (SAC). A primeira parcela é de R$ 2.900,00, já incluídos os encargos.",
        "",
        "CLÁUSULA 4 - O devedor pagará seguro de vida e invalidez, obrigatório durante todo o contrato.",
    ],
    [
        "CLÁUSULA 5 - Em caso de atraso no pagamento, incidirão multa moratória de 2% e juros de mora",
        "de 1% ao mês sobre o valor em atraso.",
        "",
        "CLÁUSULA 6 - Ocorrerá o vencimento antecipado da dívida em caso de qualquer descumprimento",
        "de obrigação, independentemente de notificação.",
        "",
        "CLÁUSULA 7 - A quitação antecipada é permitida, mediante tarifa de 1% sobre o saldo devedor.",
        "",
        "CLÁUSULA 8 - O imóvel fica em alienação fiduciária em garantia da dívida.",
        "",
        "CLÁUSULA 9 - Fica eleito o foro da comarca de São Paulo para dirimir dúvidas deste contrato.",
    ],
]

RENTAL_PAGES: list[list[str]] = [
    [
        "CONTRATO DE LOCAÇÃO RESIDENCIAL",
        "",
        "Pelo presente contrato, o LOCADOR cede ao LOCATÁRIO o imóvel residencial situado em Recife.",
        "",
        "O aluguel mensal é de R$ 2.500,00, com pagamento até o dia 5 de cada mês.",
        "",
        "O contrato será renovado automaticamente por igual período, sem aviso prévio das partes.",
        "",
        "Em caso de rescisão antecipada, o locatário pagará multa de 20% sobre o valor do contrato.",
        "",
        "Fica eleito o foro de eleição da comarca do Recife para resolver conflitos.",
    ]
]

UNSUPPORTED_PAGES: list[list[str]] = [
    [
        "Receita de bolo de cenoura com cobertura de chocolate para a sobremesa de domingo.",
        "Misture as cenouras, os ovos e o óleo no liquidificador e leve ao forno por quarenta minutos.",
    ]
]


def chunk(
    chunk_id: str, text: str, *, page: int = 1, top: float = 100.0, kind: str = "text"
) -> ChunkRef:
    return ChunkRef(
        id=chunk_id,
        page=page,
        text=text,
        kind="table" if kind == "table" else "text",
        bbox=BoundingBox(50.0, top, 500.0, top + 30),
        page_width=595.0,
        page_height=842.0,
    )
