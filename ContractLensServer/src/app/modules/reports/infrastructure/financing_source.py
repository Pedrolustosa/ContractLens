from collections.abc import Callable
from uuid import UUID

from app.modules.financing.application.use_cases import GetFinancing
from app.modules.financing.domain.errors import FinancingNotFoundError
from app.modules.reports.domain.entities import (
    FinancingComparisonRow,
    FinancingConfirmedInputs,
    FinancingSection,
)


class FinancingModuleReportSource:
    def __init__(self, get_financing_factory: Callable[[], GetFinancing]) -> None:
        self._get_financing_factory = get_financing_factory

    async def get_confirmed(self, analysis_id: UUID, owner_id: UUID) -> FinancingSection | None:
        try:
            outcome = await self._get_financing_factory().execute(analysis_id, owner_id)
        except FinancingNotFoundError:
            return None
        inputs = outcome.inputs
        result = outcome.result
        return FinancingSection(
            confirmed=FinancingConfirmedInputs(
                principal=inputs.principal,
                annual_rate_percent=inputs.annual_rate_percent,
                rate_kind=inputs.rate_kind.value,
                term_months=inputs.term_months,
                system=inputs.system.value,
                monthly_fee=inputs.monthly_fee,
                upfront_fees=inputs.upfront_fees,
            ),
            comparisons=tuple(
                FinancingComparisonRow(
                    label=item.label,
                    declared=item.declared,
                    calculated=item.calculated,
                    difference=item.difference,
                    diverges=item.diverges,
                    unit=item.unit,
                )
                for item in result.comparisons
            ),
            total_cost=result.with_extras.total_cost,
            total_interest=result.with_extras.total_interest,
            interest_saved=result.interest_saved,
            months_saved=result.months_saved,
        )
