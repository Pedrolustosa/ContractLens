from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field

from app.modules.financing.application.dtos import FinancingOutcome
from app.modules.financing.domain.entities import (
    AmortizationSystem,
    ComparisonItem,
    DeclaredValues,
    ExtraAmortization,
    FinancingInputs,
    RateKind,
    ScenarioSummary,
    ScheduleRow,
)


class ExtraAmortizationIO(BaseModel):
    month: int = Field(ge=1)
    amount: Decimal = Field(gt=0)


class FinancingInputsIn(BaseModel):
    """Números críticos já revisados pelo usuário. `confirmed` deve ser verdadeiro."""

    confirmed: Literal[True]
    principal: Decimal = Field(gt=0)
    annual_rate_percent: Decimal = Field(ge=0, le=200)
    rate_kind: RateKind
    term_months: int = Field(ge=1, le=600)
    system: AmortizationSystem
    monthly_fee: Decimal = Field(default=Decimal(0), ge=0)
    upfront_fees: Decimal = Field(default=Decimal(0), ge=0)
    extra_amortizations: list[ExtraAmortizationIO] = Field(default_factory=list)
    declared_installment: Decimal | None = Field(default=None, gt=0)
    declared_cet_annual_percent: Decimal | None = Field(default=None, ge=0)

    def to_domain(self) -> FinancingInputs:
        return FinancingInputs(
            principal=self.principal,
            annual_rate_percent=self.annual_rate_percent,
            rate_kind=self.rate_kind,
            term_months=self.term_months,
            system=self.system,
            monthly_fee=self.monthly_fee,
            upfront_fees=self.upfront_fees,
            extra_amortizations=tuple(
                ExtraAmortization(month=e.month, amount=e.amount) for e in self.extra_amortizations
            ),
            declared=DeclaredValues(
                installment=self.declared_installment,
                cet_annual_percent=self.declared_cet_annual_percent,
            ),
        )


class FinancingInputsOut(BaseModel):
    principal: float
    annual_rate_percent: float
    rate_kind: RateKind
    term_months: int
    system: AmortizationSystem
    monthly_fee: float
    upfront_fees: float
    extra_amortizations: list[ExtraAmortizationOut]
    declared_installment: float | None
    declared_cet_annual_percent: float | None

    @classmethod
    def from_domain(cls, inputs: FinancingInputs) -> FinancingInputsOut:
        return cls(
            principal=float(inputs.principal),
            annual_rate_percent=float(inputs.annual_rate_percent),
            rate_kind=inputs.rate_kind,
            term_months=inputs.term_months,
            system=inputs.system,
            monthly_fee=float(inputs.monthly_fee),
            upfront_fees=float(inputs.upfront_fees),
            extra_amortizations=[
                ExtraAmortizationOut(month=e.month, amount=float(e.amount))
                for e in inputs.extra_amortizations
            ],
            declared_installment=_f(inputs.declared.installment),
            declared_cet_annual_percent=_f(inputs.declared.cet_annual_percent),
        )


class ExtraAmortizationOut(BaseModel):
    month: int
    amount: float


class ScheduleRowOut(BaseModel):
    month: int
    installment: float
    interest: float
    amortization: float
    extra: float
    fee: float
    balance: float

    @classmethod
    def from_domain(cls, row: ScheduleRow) -> ScheduleRowOut:
        return cls(
            month=row.month,
            installment=float(row.installment),
            interest=float(row.interest),
            amortization=float(row.amortization),
            extra=float(row.extra),
            fee=float(row.fee),
            balance=float(row.balance),
        )


class ScenarioSummaryOut(BaseModel):
    months: int
    total_paid: float
    total_interest: float
    total_fees: float
    total_cost: float

    @classmethod
    def from_domain(cls, summary: ScenarioSummary) -> ScenarioSummaryOut:
        return cls(
            months=summary.months,
            total_paid=float(summary.total_paid),
            total_interest=float(summary.total_interest),
            total_fees=float(summary.total_fees),
            total_cost=float(summary.total_cost),
        )


class ComparisonItemOut(BaseModel):
    key: str
    label: str
    unit: Literal["money", "percent"]
    declared: float | None
    calculated: float
    difference: float | None
    diverges: bool

    @classmethod
    def from_domain(cls, item: ComparisonItem) -> ComparisonItemOut:
        return cls(
            key=item.key,
            label=item.label,
            unit="percent" if item.unit == "percent" else "money",
            declared=_f(item.declared),
            calculated=float(item.calculated),
            difference=_f(item.difference),
            diverges=item.diverges,
        )


class YearSummaryOut(BaseModel):
    year: int
    interest: float
    amortization: float
    paid: float
    closing_balance: float


class FinancingOut(BaseModel):
    inputs: FinancingInputsOut
    monthly_rate_percent: float
    first_payment: float
    cet_annual_percent: float
    baseline: ScenarioSummaryOut
    with_extras: ScenarioSummaryOut
    interest_saved: float
    months_saved: int
    comparisons: list[ComparisonItemOut]
    baseline_schedule: list[ScheduleRowOut]
    schedule: list[ScheduleRowOut]
    yearly: list[YearSummaryOut]

    @classmethod
    def from_outcome(cls, outcome: FinancingOutcome) -> FinancingOut:
        result = outcome.result
        return cls(
            inputs=FinancingInputsOut.from_domain(outcome.inputs),
            monthly_rate_percent=float(result.monthly_rate_percent),
            first_payment=float(result.first_payment),
            cet_annual_percent=float(result.cet_annual_percent),
            baseline=ScenarioSummaryOut.from_domain(result.baseline),
            with_extras=ScenarioSummaryOut.from_domain(result.with_extras),
            interest_saved=float(result.interest_saved),
            months_saved=result.months_saved,
            comparisons=[ComparisonItemOut.from_domain(c) for c in result.comparisons],
            baseline_schedule=[ScheduleRowOut.from_domain(r) for r in result.baseline_schedule],
            schedule=[ScheduleRowOut.from_domain(r) for r in result.schedule],
            yearly=[
                YearSummaryOut(
                    year=y.year,
                    interest=float(y.interest),
                    amortization=float(y.amortization),
                    paid=float(y.paid),
                    closing_balance=float(y.closing_balance),
                )
                for y in outcome.yearly
            ],
        )


def _f(value: Decimal | None) -> float | None:
    return None if value is None else float(value)
