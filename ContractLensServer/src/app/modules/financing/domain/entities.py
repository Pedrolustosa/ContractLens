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
    """Taxa nominal anual: a taxa mensal é a nominal dividida por 12."""

    EFFECTIVE = "effective"
    """Taxa efetiva anual: a taxa mensal é a raiz 12ª de (1 + taxa)."""


@dataclass(frozen=True, slots=True)
class ExtraAmortization:
    month: int
    amount: Decimal


@dataclass(frozen=True, slots=True)
class DeclaredValues:
    """Valores que o contrato declara, usados na comparação."""

    installment: Decimal | None = None
    cet_annual_percent: Decimal | None = None


@dataclass(frozen=True, slots=True)
class FinancingInputs:
    """Números confirmados pelo usuário (ou corrigidos por ele) antes do cálculo."""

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
            raise InvalidFinancingInputError("O valor financiado deve ser maior que zero.")
        if not 1 <= self.term_months <= MAX_TERM_MONTHS:
            raise InvalidFinancingInputError(
                f"O prazo deve estar entre 1 e {MAX_TERM_MONTHS} meses."
            )
        if not ZERO <= self.annual_rate_percent <= Decimal(200):
            raise InvalidFinancingInputError("A taxa anual deve estar entre 0% e 200%.")
        if self.monthly_fee < ZERO or self.upfront_fees < ZERO:
            raise InvalidFinancingInputError("Tarifas e seguros não podem ser negativos.")
        for extra in self.extra_amortizations:
            if not 1 <= extra.month <= self.term_months or extra.amount <= ZERO:
                raise InvalidFinancingInputError(
                    "Amortizações extras devem ter mês dentro do prazo e valor positivo."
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
        """Total desembolsado no mês (parcela + seguros/tarifas + amortização extra)."""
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
