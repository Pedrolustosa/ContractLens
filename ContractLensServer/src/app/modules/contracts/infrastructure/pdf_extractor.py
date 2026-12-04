import io
from typing import Any

import pdfplumber
from pypdf import PdfReader

from app.modules.contracts.application.dtos import ExtractedDocument
from app.modules.contracts.domain.entities import BoundingBox, PageSize, TextChunk
from app.modules.contracts.domain.errors import InvalidPdfError

MAX_LINES_PER_BLOCK = 6
MAX_GAP_FACTOR = 0.8


class PdfPlumberTextExtractor:
    """Extrai blocos de texto e tabelas com página e posição (pontos PDF, topo esquerdo)."""

    def extract(self, content: bytes) -> ExtractedDocument:
        try:
            reader = PdfReader(io.BytesIO(content))
            if reader.is_encrypted:
                raise InvalidPdfError("O PDF está protegido por senha.")
            with pdfplumber.open(io.BytesIO(content)) as pdf:
                pages: list[PageSize] = []
                chunks: list[TextChunk] = []
                for page in pdf.pages:
                    number = page.page_number
                    pages.append(
                        PageSize(page=number, width=float(page.width), height=float(page.height))
                    )
                    chunks.extend(self._extract_page(page, number))
        except InvalidPdfError:
            raise
        except Exception as exc:
            raise InvalidPdfError("Não foi possível ler o PDF enviado.") from exc
        return ExtractedDocument(pages=tuple(pages), chunks=chunks)

    def _extract_page(self, page: Any, number: int) -> list[TextChunk]:
        tables = page.find_tables()
        table_boxes = [tuple(table.bbox) for table in tables]

        def inside_table(line: dict[str, Any]) -> bool:
            cx = (line["x0"] + line["x1"]) / 2
            cy = (line["top"] + line["bottom"]) / 2
            return any(
                x0 <= cx <= x1 and top <= cy <= bottom for x0, top, x1, bottom in table_boxes
            )

        blocks: list[tuple[str, BoundingBox, str]] = []
        current: list[dict[str, Any]] = []
        for line in page.extract_text_lines():
            if inside_table(line) or not str(line["text"]).strip():
                continue
            if current and self._starts_new_block(current, line):
                blocks.append(self._close_block(current))
                current = []
            current.append(line)
        if current:
            blocks.append(self._close_block(current))

        for table in tables:
            rows = [
                " | ".join((cell or "").strip() for cell in row) for row in table.extract() if row
            ]
            text = "\n".join(row for row in rows if row.strip(" |"))
            if text:
                x0, top, x1, bottom = table.bbox
                blocks.append((text, BoundingBox(x0, top, x1, bottom), "table"))

        blocks.sort(key=lambda block: (block[1].top, block[1].x0))
        return [
            TextChunk(
                id=f"p{number}-b{index}",
                page=number,
                order=index,
                text=text,
                bbox=bbox,
                kind="table" if kind == "table" else "text",
            )
            for index, (text, bbox, kind) in enumerate(blocks)
        ]

    @staticmethod
    def _starts_new_block(current: list[dict[str, Any]], line: dict[str, Any]) -> bool:
        previous = current[-1]
        height = max(float(previous["bottom"]) - float(previous["top"]), 1.0)
        gap = float(line["top"]) - float(previous["bottom"])
        return len(current) >= MAX_LINES_PER_BLOCK or gap > height * MAX_GAP_FACTOR

    @staticmethod
    def _close_block(lines: list[dict[str, Any]]) -> tuple[str, BoundingBox, str]:
        text = "\n".join(str(line["text"]).strip() for line in lines)
        bbox = BoundingBox(
            x0=min(float(line["x0"]) for line in lines),
            top=min(float(line["top"]) for line in lines),
            x1=max(float(line["x1"]) for line in lines),
            bottom=max(float(line["bottom"]) for line in lines),
        )
        return text, bbox, "text"
