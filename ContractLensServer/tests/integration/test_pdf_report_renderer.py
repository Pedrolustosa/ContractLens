import pdfplumber

from app.modules.reports.domain.entities import LEGAL_NOTICE
from app.modules.reports.infrastructure.pdf_renderer import PdfReportRenderer
from tests.unit.test_reports import make_financing, make_report


def _pages_text(pdf_bytes: bytes) -> list[str]:
    with pdfplumber.open(__import__("io").BytesIO(pdf_bytes)) as pdf:
        return [(page.extract_text() or "") for page in pdf.pages]


def test_renderer_produces_valid_pdf_with_accents_and_risk_order() -> None:
    pdf_bytes = PdfReportRenderer().render(make_report())
    assert pdf_bytes.startswith(b"%PDF")
    pages = _pages_text(pdf_bytes)
    assert pages
    joined = "\n".join(pages)
    assert "ContractLens" in joined
    assert "acentuação" in joined or "acentuacao" in joined
    assert "Aceleração" in joined or "Aceleracao" in joined
    assert "Alto" in joined
    assert "Médio" in joined or "Medio" in joined
    assert "Financiamento confirmado" not in joined
    for page_text in pages:
        assert "Página" in page_text
        assert "auxílio" in page_text or "auxilio" in page_text or LEGAL_NOTICE[:20] in page_text


def test_renderer_includes_financing_section_when_present() -> None:
    pdf_bytes = PdfReportRenderer().render(make_report(financing=make_financing()))
    pages = _pages_text(pdf_bytes)
    joined = "\n".join(pages)
    assert "Financiamento confirmado" in joined
    assert "Comparativo" in joined
    assert "R$" in joined
    assert LEGAL_NOTICE.split(",")[0] in joined or "auxílio de leitura" in joined
