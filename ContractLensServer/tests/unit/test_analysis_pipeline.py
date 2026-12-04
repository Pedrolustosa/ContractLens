from uuid import uuid4

import pytest

from app.modules.analysis.application.chunking import build_sample, split_into_parts
from app.modules.analysis.application.consolidation import consolidate_clauses, locate_evidences
from app.modules.analysis.application.dtos import (
    ExtractedClause,
    ExtractionResult,
    TextPart,
    TypeDetection,
)
from app.modules.analysis.application.llm_retry import RetryingLLMGateway
from app.modules.analysis.application.use_cases import (
    FailInterruptedAnalyses,
    RunAnalysis,
    StartAnalysis,
)
from app.modules.analysis.domain.contract_types import ContractType, get_config
from app.modules.analysis.domain.entities import Analysis, JobStatus
from app.modules.analysis.domain.errors import AnalysisAlreadyRunningError, LLMOutputInvalidError
from app.modules.analysis.domain.events import AnalysisCompleted
from app.modules.analysis.domain.risk import RiskLevel
from app.modules.analysis.infrastructure.llm_fake import FakeLLMGateway, parse_br_number
from app.modules.analysis.infrastructure.llm_structured import parse_structured
from app.modules.contracts.domain.errors import ContractNotFoundError
from app.shared.events import EventBus
from tests.factories import chunk
from tests.fakes import InMemoryAnalysisUnitOfWork, StaticTextReader

RENTAL_TEXT = [
    chunk("p1-b0", "CONTRATO DE LOCAÇÃO. O LOCADOR cede ao LOCATÁRIO o imóvel locado."),
    chunk("p1-b1", "O aluguel mensal é de R$ 2.500,00, com pagamento até o dia 5.", top=200),
    chunk("p2-b0", "O contrato será renovado automaticamente, sem aviso prévio.", page=2),
]


def test_parse_br_number() -> None:
    assert parse_br_number("850.000,00") == "850000.00"
    assert parse_br_number("9,5") == "9.5"


def test_split_into_parts_keeps_chunks_whole_and_ordered() -> None:
    chunks = [chunk(f"p1-b{i}", "x" * 40) for i in range(5)]
    parts = split_into_parts(chunks, max_chars=100)
    assert [len(p.chunks) for p in parts] == [2, 2, 1]
    assert [c.id for p in parts for c in p.chunks] == [c.id for c in chunks]
    assert [p.index for p in parts] == [0, 1, 2]


def test_build_sample_is_limited() -> None:
    assert len(build_sample([chunk("a", "y" * 10000)], max_chars=500)) == 500


async def test_fake_detects_each_contract_type() -> None:
    llm = FakeLLMGateway()
    rental = await llm.detect_contract_type("LOCADOR e LOCATÁRIO assinam o aluguel do imóvel.")
    financing = await llm.detect_contract_type("O CREDOR concede financiamento ao DEVEDOR. CET.")
    unknown = await llm.detect_contract_type("receita de bolo de cenoura")
    assert rental.contract_type == ContractType.RENTAL
    assert financing.contract_type == ContractType.FINANCING
    assert unknown.contract_type == ContractType.UNKNOWN


async def test_fake_extracts_quotes_with_chunk_ids_and_figures() -> None:
    llm = FakeLLMGateway()
    config = get_config(ContractType.FINANCING)
    part = TextPart(
        index=0,
        chunks=(
            chunk(
                "p1-b0",
                "O valor financiado é de R$ 300.000,00. A taxa de juros nominal é de 9,50% ao ano.",
            ),
            chunk(
                "p1-b1",
                "O prazo é de 240 meses pelo Sistema de Amortização Constante (SAC).",
                top=200,
            ),
        ),
    )
    result = await llm.extract(
        ContractType.FINANCING, part, config.clause_specs, config.figure_specs
    )
    figures = {f.key: f.value for f in result.figures}
    assert figures == {
        "principal": "300000.00",
        "nominal_rate_annual": "9.50",
        "term_months": "240",
        "amortization_system": "sac",
    }
    nominal = next(c for c in result.clauses if c.key == "nominal_rate")
    assert nominal.chunk_ids == ["p1-b0"]
    assert "9,50%" in nominal.quote


def test_consolidation_validates_ids_dedupes_and_sorts_by_risk() -> None:
    config = get_config(ContractType.RENTAL)
    results = [
        ExtractionResult(
            clauses=[
                ExtractedClause(
                    key="payment",
                    quote="O aluguel mensal é de R$ 2.500,00",
                    chunk_ids=["p1-b1"],
                    plain_summary="Rental.",
                ),
                ExtractedClause(
                    key="payment",
                    quote="O aluguel mensal é de R$ 2.500,00",
                    chunk_ids=["p1-b1"],
                    plain_summary="Duplicada.",
                ),
                ExtractedClause(
                    key="auto_renewal",
                    quote="renovado automaticamente, sem aviso prévio",
                    chunk_ids=["id-invalido"],
                    plain_summary="Renova.",
                ),
                ExtractedClause(
                    key="inexistente", quote="qualquer coisa", chunk_ids=[], plain_summary="x"
                ),
            ]
        )
    ]
    clauses = consolidate_clauses(results, config, RENTAL_TEXT)
    assert [c.key for c in clauses] == ["auto_renewal", "payment"]
    assert clauses[0].risk == RiskLevel.HIGH
    assert clauses[0].evidences[0].page == 2
    assert [c.id for c in clauses] == ["c1", "c2"]


def test_locate_evidences_without_match_returns_empty() -> None:
    assert locate_evidences(["x"], "texto inexistente", RENTAL_TEXT) == ()


class FlakyLLM(FakeLLMGateway):
    def __init__(self, failures: int) -> None:
        self.calls = 0
        self._failures = failures

    async def detect_contract_type(self, sample: str):
        self.calls += 1
        if self.calls <= self._failures:
            raise LLMOutputInvalidError("Invalid JSON")
        return await super().detect_contract_type(sample)


async def test_retry_recovers_after_invalid_output() -> None:
    inner = FlakyLLM(failures=2)
    result = await RetryingLLMGateway(inner, max_retries=2).detect_contract_type("aluguel locador")
    assert result.contract_type == ContractType.RENTAL
    assert inner.calls == 3


async def test_retry_gives_up_after_limit() -> None:
    inner = FlakyLLM(failures=99)
    with pytest.raises(LLMOutputInvalidError, match="3 attempts"):
        await RetryingLLMGateway(inner, max_retries=2).detect_contract_type("x")
    assert inner.calls == 3


def test_parse_structured_accepts_fenced_json_and_rejects_garbage() -> None:
    ok = parse_structured(
        '```json\n{"contract_type": "rental", "confidence": 0.9}\n```', TypeDetection
    )
    assert ok.contract_type == ContractType.RENTAL
    with pytest.raises(LLMOutputInvalidError):
        parse_structured("sem json", TypeDetection)
    with pytest.raises(LLMOutputInvalidError):
        parse_structured('{"contract_type": "outro", "confidence": 2}', TypeDetection)


def build_run(store: dict, chunks=RENTAL_TEXT, bus: EventBus | None = None) -> RunAnalysis:
    return RunAnalysis(
        uow_factory=lambda: InMemoryAnalysisUnitOfWork(store),
        text_reader=StaticTextReader(chunks),
        llm=FakeLLMGateway(),
        event_bus=bus or EventBus(),
        part_max_chars=120,
    )


async def test_run_analysis_completes_publishes_event_and_splits_long_contracts() -> None:
    store: dict = {}
    analysis = Analysis.create(uuid4(), uuid4())
    store[analysis.id] = analysis
    events: list[AnalysisCompleted] = []
    bus = EventBus()

    async def collect(event: AnalysisCompleted) -> None:
        events.append(event)

    bus.subscribe(AnalysisCompleted, collect)
    await build_run(store, bus=bus).execute(analysis.id)
    done = store[analysis.id]
    assert done.status == JobStatus.COMPLETED
    assert done.contract_type == ContractType.RENTAL
    assert done.error is None
    assert done.summary
    assert {c.key for c in done.clauses} >= {"auto_renewal", "payment"}
    assert all(c.evidences for c in done.clauses)
    assert done.high_risk_count >= 1
    assert events[0].analysis_id == analysis.id


async def test_run_analysis_fails_with_clear_message_for_unknown_type() -> None:
    store: dict = {}
    analysis = Analysis.create(uuid4(), uuid4())
    store[analysis.id] = analysis
    await build_run(store, chunks=[chunk("p1-b0", "receita de bolo de cenoura")]).execute(
        analysis.id
    )
    assert store[analysis.id].status == JobStatus.FAILED
    assert "Supported types" in (store[analysis.id].error or "")


async def test_start_analysis_creates_pending_analysis() -> None:
    store: dict = {}
    use_case = StartAnalysis(InMemoryAnalysisUnitOfWork(store), StaticTextReader([]))
    contract_id = uuid4()
    owner_id = uuid4()
    analysis = await use_case.execute(contract_id, owner_id)
    assert analysis.status == JobStatus.PENDING
    assert store[analysis.id].contract_id == contract_id
    assert store[analysis.id].owner_id == owner_id


async def test_start_analysis_requires_existing_contract() -> None:
    use_case = StartAnalysis(InMemoryAnalysisUnitOfWork({}), StaticTextReader([], exists=False))
    with pytest.raises(ContractNotFoundError):
        await use_case.execute(uuid4(), uuid4())


async def test_start_analysis_rejects_when_another_analysis_is_in_progress() -> None:
    owner_id = uuid4()
    contract_id = uuid4()
    running = Analysis.create(contract_id, owner_id)
    store = {running.id: running}
    use_case = StartAnalysis(InMemoryAnalysisUnitOfWork(store), StaticTextReader([]))
    with pytest.raises(AnalysisAlreadyRunningError):
        await use_case.execute(contract_id, owner_id)


async def test_interrupted_analyses_are_failed_on_startup() -> None:
    store: dict = {}
    owner_id = uuid4()
    running, pending, done = (Analysis.create(uuid4(), owner_id) for _ in range(3))
    running.mark_running()
    done.status = JobStatus.COMPLETED
    for analysis in (running, pending, done):
        store[analysis.id] = analysis
    count = await FailInterruptedAnalyses(lambda: InMemoryAnalysisUnitOfWork(store)).execute()
    assert count == 2
    assert store[running.id].status == JobStatus.FAILED
    assert store[pending.id].status == JobStatus.FAILED
    assert store[done.id].status == JobStatus.COMPLETED
