from collections.abc import Sequence
from decimal import Decimal
from uuid import UUID

import pandas as pd

from app.modules.financing.application.dtos import FinancingOutcome, YearSummary
from app.modules.financing.application.ports import AnalysisAccessPolicy, FinancingUnitOfWork
from app.modules.financing.domain.calculations import calculate
from app.modules.financing.domain.entities import FinancingInputs, ScheduleRow
from app.modules.financing.domain.errors import FinancingNotFoundError


def yearly_summary(schedule: Sequence[ScheduleRow]) -> tuple[YearSummary, ...]:
    if not schedule:
        return ()
    frame = pd.DataFrame(
        {
            "year": [(row.month - 1) // 12 + 1 for row in schedule],
            "interest": [row.interest for row in schedule],
            "amortization": [row.amortization + row.extra for row in schedule],
            "paid": [row.payment for row in schedule],
            "balance": [row.balance for row in schedule],
        }
    )
    grouped = frame.groupby("year").agg(
        interest=("interest", "sum"),
        amortization=("amortization", "sum"),
        paid=("paid", "sum"),
        balance=("balance", "last"),
    )
    return tuple(
        (
            YearSummary(
                year=int(year),
                interest=Decimal(row["interest"]),
                amortization=Decimal(row["amortization"]),
                paid=Decimal(row["paid"]),
                closing_balance=Decimal(row["balance"]),
            )
            for year, row in grouped.iterrows()
        )
    )


def _outcome(inputs: FinancingInputs) -> FinancingOutcome:
    result = calculate(inputs)
    return FinancingOutcome(inputs=inputs, result=result, yearly=yearly_summary(result.schedule))


class CalculateFinancing:
    def __init__(self, uow: FinancingUnitOfWork, access: AnalysisAccessPolicy) -> None:
        self._uow = uow
        self._access = access

    async def execute(
        self, analysis_id: UUID, owner_id: UUID, inputs: FinancingInputs
    ) -> FinancingOutcome:
        await self._access.ensure_accessible_financing(analysis_id, owner_id)
        outcome = _outcome(inputs)
        async with self._uow as uow:
            await uow.scenarios.upsert(analysis_id, inputs)
            await uow.commit()
        return outcome


class GetFinancing:
    def __init__(self, uow: FinancingUnitOfWork, access: AnalysisAccessPolicy) -> None:
        self._uow = uow
        self._access = access

    async def execute(self, analysis_id: UUID, owner_id: UUID) -> FinancingOutcome:
        await self._access.ensure_accessible_financing(analysis_id, owner_id)
        async with self._uow as uow:
            inputs = await uow.scenarios.get(analysis_id)
        if inputs is None:
            raise FinancingNotFoundError(analysis_id)
        return _outcome(inputs)
