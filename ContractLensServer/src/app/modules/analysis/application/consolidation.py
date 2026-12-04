"""Consolida as respostas parciais do LLM: valida ids, monta evidências e aplica regras de risco."""

from collections.abc import Sequence

from app.modules.analysis.application.dtos import (
    ChunkRef,
    ExtractedClause,
    ExtractedFigure,
    ExtractionResult,
)
from app.modules.analysis.domain.contract_types import ClauseSpec, ContractTypeConfig
from app.modules.analysis.domain.entities import Clause, Evidence, FinancingFigure
from app.modules.analysis.domain.risk import assess_risk
from app.shared.utils import normalize_text

QUOTE_LOOKUP_CHARS = 80
MAX_FIGURE_QUOTE_CHARS = 400


def _evidence(chunk: ChunkRef) -> Evidence:
    return Evidence(
        chunk_id=chunk.id,
        page=chunk.page,
        page_width=chunk.page_width,
        page_height=chunk.page_height,
        bbox=chunk.bbox,
    )


def locate_evidences(
    chunk_ids: Sequence[str], quote: str, chunks: Sequence[ChunkRef]
) -> tuple[Evidence, ...]:
    """Usa os ids devolvidos pelo LLM; se forem inválidos, procura o trecho pelo texto citado."""
    by_id = {chunk.id: chunk for chunk in chunks}
    found = [
        _evidence(by_id[chunk_id]) for chunk_id in dict.fromkeys(chunk_ids) if chunk_id in by_id
    ]
    if found:
        return tuple(found)
    needle = normalize_text(quote)[:QUOTE_LOOKUP_CHARS]
    if not needle:
        return ()
    for chunk in chunks:
        if needle in normalize_text(chunk.text):
            return (_evidence(chunk),)
    return ()


def consolidate_clauses(
    results: Sequence[ExtractionResult],
    config: ContractTypeConfig,
    chunks: Sequence[ChunkRef],
) -> list[Clause]:
    specs: dict[str, ClauseSpec] = {spec.key: spec for spec in config.clause_specs}
    order = {spec.key: index for index, spec in enumerate(config.clause_specs)}
    seen: set[tuple[str, str]] = set()
    drafts: list[tuple[ClauseSpec, ExtractedClause, tuple[Evidence, ...]]] = []

    for result in results:
        for extracted in result.clauses:
            spec = specs.get(extracted.key)
            quote = extracted.quote.strip()
            if spec is None or not quote:
                continue
            signature = (spec.key, normalize_text(quote))
            if signature in seen:
                continue
            seen.add(signature)
            drafts.append((spec, extracted, locate_evidences(extracted.chunk_ids, quote, chunks)))

    assessed = []
    for spec, extracted, evidences in drafts:
        assessment = assess_risk(
            spec.risk_rules,
            extracted.quote,
            max(extracted.risk, spec.default_risk, key=lambda r: r.rank),
            extracted.risk_reason,
        )
        assessed.append((spec, extracted, evidences, assessment))

    assessed.sort(
        key=lambda item: (
            -item[3].level.rank,
            order[item[0].key],
            item[2][0].page if item[2] else 0,
        )
    )
    return [
        Clause(
            id=f"c{index}",
            key=spec.key,
            title=spec.label,
            quote=extracted.quote.strip(),
            plain_summary=extracted.plain_summary.strip(),
            risk=assessment.level,
            risk_reason=assessment.reason,
            values=extracted.values,
            evidences=evidences,
        )
        for index, (spec, extracted, evidences, assessment) in enumerate(assessed, start=1)
    ]


def consolidate_figures(
    results: Sequence[ExtractionResult],
    config: ContractTypeConfig,
    chunks: Sequence[ChunkRef],
) -> list[FinancingFigure]:
    labels = {spec.key: spec.label for spec in config.figure_specs}
    by_id = {chunk.id: chunk for chunk in chunks}
    figures: dict[str, FinancingFigure] = {}
    extracted_figures: list[ExtractedFigure] = [f for r in results for f in r.figures]

    for extracted in extracted_figures:
        if extracted.key not in labels or extracted.key in figures or not extracted.value.strip():
            continue
        evidences = locate_evidences(extracted.chunk_ids, extracted.raw_text, chunks)
        source = by_id.get(evidences[0].chunk_id) if evidences else None
        quote = (source.text if source else extracted.raw_text).strip()[:MAX_FIGURE_QUOTE_CHARS]
        figures[extracted.key] = FinancingFigure(
            key=extracted.key,
            label=labels[extracted.key],
            value=extracted.value.strip(),
            raw_text=extracted.raw_text.strip(),
            quote=quote,
            evidences=evidences,
        )
    return [figures[spec.key] for spec in config.figure_specs if spec.key in figures]
