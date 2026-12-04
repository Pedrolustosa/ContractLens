from collections.abc import Sequence

from app.modules.analysis.application.dtos import ChunkRef, TextPart


def split_into_parts(chunks: Sequence[ChunkRef], max_chars: int) -> list[TextPart]:
    """Divide contratos longos em partes sem quebrar trechos: cada chunk mantém página e id."""
    parts: list[TextPart] = []
    current: list[ChunkRef] = []
    size = 0
    for chunk in chunks:
        if current and size + len(chunk.text) > max_chars:
            parts.append(TextPart(index=len(parts), chunks=tuple(current)))
            current, size = [], 0
        current.append(chunk)
        size += len(chunk.text)
    if current:
        parts.append(TextPart(index=len(parts), chunks=tuple(current)))
    return parts


def build_sample(chunks: Sequence[ChunkRef], max_chars: int = 4000) -> str:
    """Amostra do início do contrato usada para detectar o tipo."""
    pieces: list[str] = []
    size = 0
    for chunk in chunks:
        if size >= max_chars:
            break
        pieces.append(chunk.text)
        size += len(chunk.text)
    return "\n".join(pieces)[:max_chars]
