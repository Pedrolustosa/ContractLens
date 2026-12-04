"""Composition root: monta adapters, casos de uso e routers."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from functools import partial

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import Settings, get_settings
from app.modules.analysis.api.router import router as analysis_router
from app.modules.analysis.application.use_cases import FailInterruptedAnalyses, RunAnalysis
from app.modules.analysis.domain.events import AnalysisCompleted
from app.modules.analysis.infrastructure.contract_text_reader import ContractsModuleTextReader
from app.modules.analysis.infrastructure.event_handlers import log_analysis_completed
from app.modules.analysis.infrastructure.llm_factory import build_llm_gateway
from app.modules.analysis.infrastructure.repository import SqlAlchemyAnalysisUnitOfWork
from app.modules.contracts.api.router import router as contracts_router
from app.modules.contracts.application.use_cases import GetContractText
from app.modules.contracts.infrastructure.pdf_extractor import PdfPlumberTextExtractor
from app.modules.contracts.infrastructure.repository import SqlAlchemyContractsUnitOfWork
from app.modules.contracts.infrastructure.storage import LocalFileStorage
from app.modules.financing.api.router import router as financing_router
from app.modules.financing.infrastructure.repository import SqlAlchemyFinancingUnitOfWork
from app.shared.database import build_engine, build_session_factory
from app.shared.events import EventBus
from app.shared.http import register_exception_handlers
from app.shared.logging import configure_logging


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    configure_logging(settings.log_level, json_output=settings.app_env == "production")

    engine = build_engine(settings.database_url)
    session_factory = build_session_factory(engine)
    event_bus = EventBus()
    event_bus.subscribe(AnalysisCompleted, log_analysis_completed)

    contracts_uow_factory = partial(SqlAlchemyContractsUnitOfWork, session_factory)
    analysis_uow_factory = partial(SqlAlchemyAnalysisUnitOfWork, session_factory)
    text_reader = ContractsModuleTextReader(lambda: GetContractText(contracts_uow_factory()))

    run_analysis = RunAnalysis(
        uow_factory=analysis_uow_factory,
        text_reader=text_reader,
        llm=build_llm_gateway(settings),
        event_bus=event_bus,
        part_max_chars=settings.analysis_part_max_chars,
    )

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        await FailInterruptedAnalyses(analysis_uow_factory).execute()
        yield
        await engine.dispose()

    app = FastAPI(
        title="ContractLens API",
        version="0.1.0",
        description="Análise de contratos em PDF. Apoio à leitura: não substitui advogado.",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_exception_handlers(app)

    app.state.settings = settings
    app.state.engine = engine
    app.state.session_factory = session_factory
    app.state.storage = LocalFileStorage(settings.storage_dir)
    app.state.pdf_extractor = PdfPlumberTextExtractor()
    app.state.contracts_uow_factory = contracts_uow_factory
    app.state.analysis_uow_factory = analysis_uow_factory
    app.state.financing_uow_factory = partial(SqlAlchemyFinancingUnitOfWork, session_factory)
    app.state.contract_text_reader = text_reader
    app.state.run_analysis = run_analysis

    @app.get("/health", tags=["health"])
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(contracts_router)
    app.include_router(analysis_router)
    app.include_router(financing_router)
    return app
