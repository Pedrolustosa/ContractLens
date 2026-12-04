"""Cálculo financeiro (Price/SAC, CET, amortização extra) e comparação com o contrato."""

from collections.abc import Sequence
from decimal import ROUND_HALF_UP, Decimal

import numpy_financial as npf

from app.modules.financing.domain.entities import (
    ZERO,
    AmortizationSystem,
    ComparisonItem,
    FinancingInputs,
    FinancingResult,
    RateKind,
    ScenarioSummary,
    ScheduleRow,
)

CENT = Decimal("0.01")
INSTALLMENT_TOLERANCE_RATIO = Decimal("0.01")
INSTALLMENT_TOLERANCE_MIN = Decimal("1.00")
CET_TOLERANCE_PP = Decimal("0.25")


def money(value: Decimal) -> Decimal:
    return value.quantize(CENT, ROUND_HALF_UP)


def monthly_rate(annual_percent: Decimal, kind: RateKind) -> Decimal:
    annual = annual_percent / Decimal(100)
    if kind == RateKind.NOMINAL:
        return annual / Decimal(12)
    return (Decimal(1) + annual) ** (Decimal(1) / Decimal(12)) - Decimal(1)


def price_payment(principal: Decimal, rate: Decimal, term_months: int) -> Decimal:
    payment = -npf.pmt(float(rate), term_months, float(principal))
    return money(Decimal(str(payment)))


def build_schedule(
    inputs: FinancingInputs, rate: Decimal, *, with_extras: bool
) -> tuple[ScheduleRow, ...]:
    """Tabela de amortização. Amortização extra reduz o prazo (parcela/amortização mantidas)."""
    extras: dict[int, Decimal] = {}
    if with_extras:
        for planned in inputs.extra_amortizations:
            extras[planned.month] = extras.get(planned.month, ZERO) + planned.amount

    principal = money(inputs.principal)
    payment = price_payment(principal, rate, inputs.term_months)
    sac_amortization = money(principal / inputs.term_months)
    balance = principal
    rows: list[ScheduleRow] = []

    for month in range(1, inputs.term_months + 1):
        if balance <= ZERO:
            break
        interest = money(balance * rate)
        amortization = (
            sac_amortization if inputs.system == AmortizationSystem.SAC else payment - interest
        )
        if month == inputs.term_months or amortization >= balance:
            amortization = balance
        extra = min(money(extras.get(month, ZERO)), balance - amortization)
        balance_after = balance - amortization - extra
        rows.append(
            ScheduleRow(
                month=month,
                installment=amortization + interest,
                interest=interest,
                amortization=amortization,
                extra=extra,
                fee=money(inputs.monthly_fee),
                balance=balance_after,
            )
        )
        balance = balance_after
    return tuple(rows)


def _npv(rate: float, flows: Sequence[float]) -> float:
    return sum(flow / (1.0 + rate) ** period for period, flow in enumerate(flows))


def solve_monthly_irr(flows: Sequence[float]) -> float:
    """TIR mensal por bisseção. Mais estável que `npf.irr` em prazos longos (360+ fluxos)."""
    if _npv(0.0, flows) >= 0:
        return 0.0
    low, high = 0.0, 1.0
    for _ in range(200):
        mid = (low + high) / 2
        if _npv(mid, flows) < 0:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def cet_annual_percent(inputs: FinancingInputs, baseline: Sequence[ScheduleRow]) -> Decimal:
    """CET: TIR do fluxo líquido recebido x parcelas pagas (com seguros e tarifas), anualizada."""
    received = float(money(inputs.principal) - money(inputs.upfront_fees))
    flows = [received, *(-float(row.installment + row.fee) for row in baseline)]
    annual = (1.0 + solve_monthly_irr(flows)) ** 12 - 1.0
    return (Decimal(str(annual)) * Decimal(100)).quantize(CENT, ROUND_HALF_UP)


def summarize(rows: Sequence[ScheduleRow], upfront_fees: Decimal) -> ScenarioSummary:
    total_paid = sum((row.payment for row in rows), ZERO)
    total_fees = sum((row.fee for row in rows), ZERO) + upfront_fees
    return ScenarioSummary(
        months=len(rows),
        total_paid=total_paid,
        total_interest=sum((row.interest for row in rows), ZERO),
        total_fees=total_fees,
        total_cost=total_paid + upfront_fees,
    )


def _compare_installment(inputs: FinancingInputs, calculated: Decimal) -> ComparisonItem:
    declared = inputs.declared.installment
    difference = declared - calculated if declared is not None else None
    tolerance = max(INSTALLMENT_TOLERANCE_MIN, calculated * INSTALLMENT_TOLERANCE_RATIO)
    return ComparisonItem(
        key="installment",
        label="Primeira parcela (com seguros e tarifas)",
        unit="money",
        declared=declared,
        calculated=calculated,
        difference=difference,
        diverges=difference is not None and abs(difference) > tolerance,
    )


def _compare_cet(inputs: FinancingInputs, calculated: Decimal) -> ComparisonItem:
    declared = inputs.declared.cet_annual_percent
    difference = declared - calculated if declared is not None else None
    return ComparisonItem(
        key="cet",
        label="CET anual (%)",
        unit="percent",
        declared=declared,
        calculated=calculated,
        difference=difference,
        diverges=difference is not None and abs(difference) > CET_TOLERANCE_PP,
    )


def calculate(inputs: FinancingInputs) -> FinancingResult:
    rate = monthly_rate(inputs.annual_rate_percent, inputs.rate_kind)
    baseline_rows = build_schedule(inputs, rate, with_extras=False)
    rows = build_schedule(inputs, rate, with_extras=True)
    baseline = summarize(baseline_rows, inputs.upfront_fees)
    scenario = summarize(rows, inputs.upfront_fees)
    first_payment = baseline_rows[0].installment + baseline_rows[0].fee
    cet = cet_annual_percent(inputs, baseline_rows)
    return FinancingResult(
        monthly_rate_percent=(rate * Decimal(100)).quantize(Decimal("0.0001"), ROUND_HALF_UP),
        first_payment=first_payment,
        cet_annual_percent=cet,
        baseline=baseline,
        with_extras=scenario,
        interest_saved=baseline.total_interest - scenario.total_interest,
        months_saved=baseline.months - scenario.months,
        comparisons=(_compare_installment(inputs, first_payment), _compare_cet(inputs, cet)),
        baseline_schedule=baseline_rows,
        schedule=rows,
    )
