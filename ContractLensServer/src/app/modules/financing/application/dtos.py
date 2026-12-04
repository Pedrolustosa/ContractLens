from dataclasses import dataclass
from decimal import Decimal

from app.modules.financing.domain.entities import FinancingInputs, FinancingResult


@dataclass(frozen=True, slots=True)
class YearSummary:
    year: int
    interest: Decimal
    amortization: Decimal
    paid: Decimal
    closing_balance: Decimal


@dataclass(frozen=True, slots=True)
class FinancingOutcome:
    inputs: FinancingInputs
    result: FinancingResult
    yearly: tuple[YearSummary, ...]
