from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum

from app.modules.financing.domain.errors import InvalidFinancingInputError

ZERO = Decimal(0)
MAX_TERM_MONTHS = 600


class AmortizationSystem(StrEnum):
    PRICE = "price"
    SAC = "sac"


class RateKind(StrEnum):
    NOMINAL = "nominal"
    EFFECTIVE = "effective"


@dataclass(frozen=True, slots=True)
class ExtraAmortization:
    month: int
    amount: Decimal


@dataclass(frozen=True, slots=True)
class DeclaredValues:
    installment: Decimal | None = None
    cet_annual_percent: Decimal | None = None


@dataclass(frozen=True, slots=True)
class FinancingInputs:
    principal: Decimal
    annual_rate_percent: Decimal
    rate_kind: RateKind
    term_months: int
    system: AmortizationSystem
    monthly_fee: Decimal = ZERO
    upfront_fees: Decimal = ZERO
    extra_amortizations: tuple[ExtraAmortization, ...] = ()
    declared: DeclaredValues = DeclaredValues()

    def __post_init__(self) -> None:
        if self.principal <= ZERO:
            raise InvalidFinancingInputError("The financed amount must be greater than zero.")
        if not 1 <= self.term_months <= MAX_TERM_MONTHS:
            raise InvalidFinancingInputError(
                f"The term must be between 1 and {MAX_TERM_MONTHS} months."
            )
        if not ZERO <= self.annual_rate_percent <= Decimal(200):
            raise InvalidFinancingInputError("The annual rate must be between 0% and 200%.")
        if self.monthly_fee < ZERO or self.upfront_fees < ZERO:
            raise InvalidFinancingInputError("Fees and insurance cannot be negative.")
        for extra in self.extra_amortizations:
            if not 1 <= extra.month <= self.term_months or extra.amount <= ZERO:
                raise InvalidFinancingInputError(
                    "Extra amortizations must fall within the term and have a positive amount."
                )


@dataclass(frozen=True, slots=True)
class ScheduleRow:
    month: int
    installment: Decimal
    interest: Decimal
    amortization: Decimal
    extra: Decimal
    fee: Decimal
    balance: Decimal

    @property
    def payment(self) -> Decimal:
        return self.installment + self.fee + self.extra


@dataclass(frozen=True, slots=True)
class ScenarioSummary:
    months: int
    total_paid: Decimal
    total_interest: Decimal
    total_fees: Decimal
    total_cost: Decimal


@dataclass(frozen=True, slots=True)
class ComparisonItem:
    key: str
    label: str
    unit: str
    declared: Decimal | None
    calculated: Decimal
    difference: Decimal | None
    diverges: bool


@dataclass(frozen=True, slots=True)
class FinancingResult:
    monthly_rate_percent: Decimal
    first_payment: Decimal
    cet_annual_percent: Decimal
    baseline: ScenarioSummary
    with_extras: ScenarioSummary
    interest_saved: Decimal
    months_saved: int
    comparisons: tuple[ComparisonItem, ...]
    baseline_schedule: tuple[ScheduleRow, ...]
    schedule: tuple[ScheduleRow, ...]
