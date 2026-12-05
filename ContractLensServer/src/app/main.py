from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from functools import partial
from typing import cast

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import Settings, get_settings
from app.modules.analysis.api.router import router as analysis_router
from app.modules.analysis.application.use_cases import (
    FailInterruptedAnalyses,
    GetAnalysis,
    RunAnalysis,
)
from app.modules.analysis.domain.events import AnalysisCompleted, AnalysisDeleted
from app.modules.analysis.infrastructure.contract_text_reader import ContractsModuleTextReader
from app.modules.analysis.infrastructure.event_handlers import (
    delete_analyses_for_deleted_contract,
    log_analysis_completed,
)
from app.modules.analysis.infrastructure.llm_factory import build_llm_gateway
from app.modules.analysis.infrastructure.repository import SqlAlchemyAnalysisUnitOfWork
from app.modules.auth.api.router import router as auth_router
from app.modules.auth.application.use_cases import GetCurrentUser
from app.modules.auth.infrastructure.jwt_tokens import build_access_token_service
from app.modules.auth.infrastructure.password_hasher import build_password_hasher
from app.modules.auth.infrastructure.repository import SqlAlchemyAuthUnitOfWork
from app.modules.contracts.api.router import router as contracts_router
from app.modules.contracts.application.use_cases import GetContract, GetContractText
from app.modules.contracts.domain.events import ContractDeleted
from app.modules.contracts.infrastructure.pdf_extractor import PdfPlumberTextExtractor
from app.modules.contracts.infrastructure.repository import SqlAlchemyContractsUnitOfWork
from app.modules.contracts.infrastructure.storage import LocalFileStorage
from app.modules.financing.api.router import router as financing_router
from app.modules.financing.application.use_cases import GetFinancing
from app.modules.financing.infrastructure.analysis_access import AnalysisModuleAccessPolicy
from app.modules.financing.infrastructure.event_handlers import (
    delete_financing_for_deleted_analysis,
)
from app.modules.financing.infrastructure.repository import SqlAlchemyFinancingUnitOfWork
from app.modules.reports.api.router import router as reports_router
from app.modules.reports.application.use_cases import GenerateAnalysisReport
from app.modules.reports.infrastructure.analysis_source import AnalysisModuleReportSource
from app.modules.reports.infrastructure.financing_source import FinancingModuleReportSource
from app.modules.reports.infrastructure.pdf_renderer import PdfReportRenderer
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
    event_bus.subscribe(
        AnalysisDeleted,
        cast(
            Callable[[AnalysisDeleted], Awaitable[None]],
            delete_financing_for_deleted_analysis(
                financing_uow_factory=partial(SqlAlchemyFinancingUnitOfWork, session_factory)
            ),
        ),
    )
    event_bus.subscribe(
        ContractDeleted,
        cast(
            Callable[[ContractDeleted], Awaitable[None]],
            delete_analyses_for_deleted_contract(
                analysis_uow_factory=partial(SqlAlchemyAnalysisUnitOfWork, session_factory),
                event_bus=event_bus,
            ),
        ),
    )
    contracts_uow_factory = partial(SqlAlchemyContractsUnitOfWork, session_factory)
    analysis_uow_factory = partial(SqlAlchemyAnalysisUnitOfWork, session_factory)
    auth_uow_factory = partial(SqlAlchemyAuthUnitOfWork, session_factory)
    financing_uow_factory = partial(SqlAlchemyFinancingUnitOfWork, session_factory)
    text_reader = ContractsModuleTextReader(lambda: GetContractText(contracts_uow_factory()))
    run_analysis = RunAnalysis(
        uow_factory=analysis_uow_factory,
        text_reader=text_reader,
        llm=build_llm_gateway(settings),
        event_bus=event_bus,
        part_max_chars=settings.analysis_part_max_chars,
    )
    password_hasher = build_password_hasher()
    access_token_service = build_access_token_service(
        secret_key=settings.resolved_secret_key,
        expire_minutes=settings.access_token_expire_minutes,
    )
    analysis_access_policy = AnalysisModuleAccessPolicy(lambda: GetAnalysis(analysis_uow_factory()))
    generate_analysis_report = GenerateAnalysisReport(
        analysis_source=AnalysisModuleReportSource(
            get_analysis_factory=lambda: GetAnalysis(analysis_uow_factory()),
            get_contract_factory=lambda: GetContract(contracts_uow_factory()),
        ),
        financing_source=FinancingModuleReportSource(
            get_financing_factory=lambda: GetFinancing(
                financing_uow_factory(),
                analysis_access_policy,
            )
        ),
        renderer=PdfReportRenderer(),
    )

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        await FailInterruptedAnalyses(analysis_uow_factory).execute()
        yield
        await engine.dispose()

    app = FastAPI(
        title="ContractLens API",
        version="0.1.0",
        description="PDF contract analysis. Reading aid only — not a substitute for a lawyer.",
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
    app.state.event_bus = event_bus
    app.state.session_factory = session_factory
    app.state.storage = LocalFileStorage(settings.storage_dir)
    app.state.pdf_extractor = PdfPlumberTextExtractor()
    app.state.contracts_uow_factory = contracts_uow_factory
    app.state.analysis_uow_factory = analysis_uow_factory
    app.state.financing_uow_factory = financing_uow_factory
    app.state.auth_uow_factory = auth_uow_factory
    app.state.password_hasher = password_hasher
    app.state.access_token_service = access_token_service
    app.state.get_current_user_factory = lambda: GetCurrentUser(auth_uow_factory())
    app.state.contract_text_reader = text_reader
    app.state.analysis_access_policy = analysis_access_policy
    app.state.run_analysis = run_analysis
    app.state.generate_analysis_report = generate_analysis_report

    @app.get("/health", tags=["health"])
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(auth_router)
    app.include_router(contracts_router)
    app.include_router(analysis_router)
    app.include_router(financing_router)
    app.include_router(reports_router)
    return app
