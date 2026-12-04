from collections.abc import Callable, Sequence
from uuid import UUID

import structlog

from app.modules.analysis.application.chunking import build_sample, split_into_parts
from app.modules.analysis.application.consolidation import consolidate_clauses, consolidate_figures
from app.modules.analysis.application.dtos import ExtractionResult
from app.modules.analysis.application.ports import (
    AnalysisUnitOfWork,
    ContractTextReader,
    LLMGateway,
)
from app.modules.analysis.domain.contract_types import ContractType, get_config
from app.modules.analysis.domain.entities import Analysis, JobStatus
from app.modules.analysis.domain.errors import AnalysisNotFoundError
from app.modules.analysis.domain.events import AnalysisCompleted
from app.shared.errors import DomainError
from app.shared.events import EventBus

logger = structlog.get_logger()


class StartAnalysis:
    """Cria a análise (status `pending`); quem chama a processa depois, em background."""

    def __init__(self, uow: AnalysisUnitOfWork, text_reader: ContractTextReader) -> None:
        self._uow = uow
        self._text_reader = text_reader

    async def execute(self, contract_id: UUID) -> Analysis:
        await self._text_reader.ensure_exists(contract_id)
        analysis = Analysis.create(contract_id)
        async with self._uow as uow:
            await uow.analyses.add(analysis)
            await uow.commit()
        return analysis


class RunAnalysis:
    """Executa a análise: tipo, cláusulas por partes, risco e resumo. Nunca propaga falhas."""

    def __init__(
        self,
        uow_factory: Callable[[], AnalysisUnitOfWork],
        text_reader: ContractTextReader,
        llm: LLMGateway,
        event_bus: EventBus,
        part_max_chars: int,
    ) -> None:
        self._uow_factory = uow_factory
        self._text_reader = text_reader
        self._llm = llm
        self._event_bus = event_bus
        self._part_max_chars = part_max_chars

    async def execute(self, analysis_id: UUID) -> None:
        async with self._uow_factory() as uow:
            analysis = await uow.analyses.get(analysis_id)
            if analysis is None:
                raise AnalysisNotFoundError(analysis_id)
            analysis.mark_running(self._llm.prompt_version)
            await uow.analyses.save(analysis)
            await uow.commit()

        try:
            await self._analyze(analysis)
        except DomainError as exc:
            logger.warning("analysis_failed", analysis_id=str(analysis_id), code=exc.code)
            analysis.fail(exc.message)
        except Exception:
            logger.exception("analysis_crashed", analysis_id=str(analysis_id))
            analysis.fail("Falha inesperada ao analisar o contrato.")

        async with self._uow_factory() as uow:
            await uow.analyses.save(analysis)
            await uow.commit()

        if analysis.contract_type is not None and analysis.error is None:
            await self._event_bus.publish(
                AnalysisCompleted(
                    analysis_id=analysis.id,
                    contract_id=analysis.contract_id,
                    contract_type=analysis.contract_type,
                    clause_count=len(analysis.clauses),
                    high_risk_count=analysis.high_risk_count,
                )
            )

    async def _analyze(self, analysis: Analysis) -> None:
        text = await self._text_reader.read(analysis.contract_id)
        detection = await self._llm.detect_contract_type(build_sample(text.chunks))
        contract_type = detection.contract_type
        if contract_type == ContractType.UNKNOWN:
            get_config(contract_type)  # levanta UnsupportedContractTypeError com a mensagem
        config = get_config(contract_type)

        results: list[ExtractionResult] = []
        for part in split_into_parts(text.chunks, self._part_max_chars):
            results.append(
                await self._llm.extract(
                    contract_type, part, config.clause_specs, config.figure_specs
                )
            )

        clauses = consolidate_clauses(results, config, text.chunks)
        figures = consolidate_figures(results, config, text.chunks)
        summary = await self._llm.summarize(contract_type, clauses)
        analysis.complete(
            contract_type=contract_type,
            summary=summary.summary,
            clauses=clauses,
            figures=figures,
        )


class FailInterruptedAnalyses:
    """Na subida: análises que ficaram `pending`/`running` num reinício não terminam mais."""

    def __init__(self, uow_factory: Callable[[], AnalysisUnitOfWork]) -> None:
        self._uow_factory = uow_factory

    async def execute(self) -> int:
        count = 0
        async with self._uow_factory() as uow:
            for analysis in await uow.analyses.list_all():
                if analysis.status in (JobStatus.PENDING, JobStatus.RUNNING):
                    analysis.fail("A análise foi interrompida por um reinício do servidor.")
                    await uow.analyses.save(analysis)
                    count += 1
            await uow.commit()
        if count:
            logger.info("analyses_interrupted", count=count)
        return count


class GetAnalysis:
    def __init__(self, uow: AnalysisUnitOfWork) -> None:
        self._uow = uow

    async def execute(self, analysis_id: UUID) -> Analysis:
        async with self._uow as uow:
            analysis = await uow.analyses.get(analysis_id)
        if analysis is None:
            raise AnalysisNotFoundError(analysis_id)
        return analysis


class ListAnalyses:
    def __init__(self, uow: AnalysisUnitOfWork) -> None:
        self._uow = uow

    async def execute(self, contract_id: UUID | None = None) -> Sequence[Analysis]:
        async with self._uow as uow:
            return await uow.analyses.list_all(contract_id)
