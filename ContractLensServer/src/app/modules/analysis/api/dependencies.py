from collections.abc import Callable
from typing import cast

from fastapi import Depends, Request

from app.modules.analysis.application.ports import (
    AnalysisUnitOfWork,
    ContractTextReader,
)
from app.modules.analysis.application.use_cases import (
    GetAnalysis,
    ListAnalyses,
    RunAnalysis,
    StartAnalysis,
)


def get_analysis_uow(request: Request) -> AnalysisUnitOfWork:
    factory = cast("Callable[[], AnalysisUnitOfWork]", request.app.state.analysis_uow_factory)
    return factory()


def get_text_reader(request: Request) -> ContractTextReader:
    return cast("ContractTextReader", request.app.state.contract_text_reader)


def get_run_analysis(request: Request) -> RunAnalysis:
    return cast("RunAnalysis", request.app.state.run_analysis)


def start_analysis_use_case(
    uow: AnalysisUnitOfWork = Depends(get_analysis_uow),
    text_reader: ContractTextReader = Depends(get_text_reader),
) -> StartAnalysis:
    return StartAnalysis(uow, text_reader)


def get_analysis_use_case(uow: AnalysisUnitOfWork = Depends(get_analysis_uow)) -> GetAnalysis:
    return GetAnalysis(uow)


def list_analyses_use_case(uow: AnalysisUnitOfWork = Depends(get_analysis_uow)) -> ListAnalyses:
    return ListAnalyses(uow)
