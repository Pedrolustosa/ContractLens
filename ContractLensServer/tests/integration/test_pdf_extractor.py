import pytest

from app.modules.contracts.domain.entities import ensure_selectable_text
from app.modules.contracts.domain.errors import InvalidPdfError, ScannedPdfError
from app.modules.contracts.infrastructure.pdf_extractor import PdfPlumberTextExtractor
from tests.factories import (
    FINANCING_PAGES,
    make_pdf,
    make_scanned_pdf,
    make_table_pdf,
)

extractor = PdfPlumberTextExtractor()


def test_extracts_blocks_with_page_and_position() -> None:
    document = extractor.extract(make_pdf(FINANCING_PAGES))

    assert [(p.page, round(p.width), round(p.height)) for p in document.pages] == [
        (1, 595, 842),
        (2, 595, 842),
    ]
    assert {chunk.page for chunk in document.chunks} == {1, 2}
    for chunk in document.chunks:
        assert chunk.id.startswith(f"p{chunk.page}-b")
        assert 0 <= chunk.bbox.x0 < chunk.bbox.x1 <= 595
        assert 0 <= chunk.bbox.top < chunk.bbox.bottom <= 842
    first = document.chunks[0]
    assert "CONTRATO DE FINANCIAMENTO" in first.text
    assert first.bbox.top < document.chunks[1].bbox.top  # ordem de leitura


def test_blank_lines_split_blocks_and_texts_keep_accents() -> None:
    document = extractor.extract(make_pdf(FINANCING_PAGES))
    text = "\n".join(chunk.text for chunk in document.chunks)

    assert len(document.chunks) >= 10
    assert "valor financiado é de R$ 300.000,00" in text
    assert "alienação fiduciária" in text


def test_tables_become_table_chunks() -> None:
    document = extractor.extract(make_table_pdf())

    tables = [chunk for chunk in document.chunks if chunk.kind == "table"]
    assert len(tables) == 1
    assert "R$ 3.625,00" in tables[0].text
    assert "|" in tables[0].text


def test_scanned_pdf_is_detected_as_having_no_selectable_text() -> None:
    document = extractor.extract(make_scanned_pdf())

    with pytest.raises(ScannedPdfError, match="escaneado"):
        ensure_selectable_text(list(document.chunks))


def test_invalid_bytes_raise_invalid_pdf() -> None:
    with pytest.raises(InvalidPdfError):
        extractor.extract(b"%PDF-1.4 isto nao e um pdf de verdade")
