from collections.abc import Callable
from typing import cast

from fastapi import Depends, Request

from app.modules.financing.application.ports import AnalysisAccessPolicy, FinancingUnitOfWork
from app.modules.financing.application.use_cases import CalculateFinancing, GetFinancing


def get_financing_uow(request: Request) -> FinancingUnitOfWork:
    factory = cast("Callable[[], FinancingUnitOfWork]", request.app.state.financing_uow_factory)
    return factory()


def get_analysis_access_policy(request: Request) -> AnalysisAccessPolicy:
    return cast("AnalysisAccessPolicy", request.app.state.analysis_access_policy)


def calculate_financing_use_case(
    uow: FinancingUnitOfWork = Depends(get_financing_uow),
    access: AnalysisAccessPolicy = Depends(get_analysis_access_policy),
) -> CalculateFinancing:
    return CalculateFinancing(uow, access)


def get_financing_use_case(
    uow: FinancingUnitOfWork = Depends(get_financing_uow),
    access: AnalysisAccessPolicy = Depends(get_analysis_access_policy),
) -> GetFinancing:
    return GetFinancing(uow, access)
