from collections.abc import Callable
from typing import cast

from fastapi import Depends, Request

from app.modules.financing.application.ports import FinancingUnitOfWork
from app.modules.financing.application.use_cases import CalculateFinancing, GetFinancing


def get_financing_uow(request: Request) -> FinancingUnitOfWork:
    factory = cast("Callable[[], FinancingUnitOfWork]", request.app.state.financing_uow_factory)
    return factory()


def calculate_financing_use_case(
    uow: FinancingUnitOfWork = Depends(get_financing_uow),
) -> CalculateFinancing:
    return CalculateFinancing(uow)


def get_financing_use_case(uow: FinancingUnitOfWork = Depends(get_financing_uow)) -> GetFinancing:
    return GetFinancing(uow)
