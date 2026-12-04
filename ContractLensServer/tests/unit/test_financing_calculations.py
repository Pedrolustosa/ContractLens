from decimal import Decimal

import pytest

from app.modules.financing.domain.calculations import calculate, monthly_rate
from app.modules.financing.domain.entities import (
    AmortizationSystem,
    DeclaredValues,
    ExtraAmortization,
    FinancingInputs,
    RateKind,
)
from app.modules.financing.domain.errors import InvalidFinancingInputError


def make_inputs(**overrides: object) -> FinancingInputs:
    values: dict[str, object] = {
        "principal": Decimal("100000"),
        "annual_rate_percent": Decimal("12"),
        "rate_kind": RateKind.NOMINAL,
        "term_months": 12,
        "system": AmortizationSystem.PRICE,
    }
    values.update(overrides)
    return FinancingInputs(**values)  # type: ignore[arg-type]


def test_price_installment_matches_reference_value() -> None:
    result = calculate(make_inputs())

    assert result.schedule[0].installment == Decimal("8884.88")
    assert len(result.schedule) == 12
    assert result.schedule[-1].balance == Decimal(0)
    assert sum(row.amortization for row in result.schedule) == Decimal("100000.00")


def test_sac_has_constant_amortization_and_decreasing_installments() -> None:
    result = calculate(make_inputs(system=AmortizationSystem.SAC))

    assert result.schedule[0].amortization == Decimal("8333.33")
    assert result.schedule[0].installment == Decimal("9333.33")
    installments = [row.installment for row in result.schedule]
    assert installments == sorted(installments, reverse=True)
    assert result.schedule[-1].balance == Decimal(0)


def test_zero_rate_splits_principal_evenly() -> None:
    result = calculate(make_inputs(annual_rate_percent=Decimal(0)))

    assert result.schedule[0].installment == Decimal("8333.33")
    assert result.baseline.total_interest == Decimal(0)
    assert result.cet_annual_percent == Decimal("0.00")


def test_effective_rate_is_converted_to_monthly_geometrically() -> None:
    rate = monthly_rate(Decimal("12.682503"), RateKind.EFFECTIVE)

    assert abs(rate - Decimal("0.01")) < Decimal("0.000001")


def test_cet_matches_effective_rate_when_there_are_no_fees() -> None:
    result = calculate(make_inputs(term_months=60))

    assert abs(result.cet_annual_percent - Decimal("12.68")) <= Decimal("0.02")


def test_cet_grows_with_fees_and_insurance() -> None:
    plain = calculate(make_inputs())
    with_fees = calculate(make_inputs(monthly_fee=Decimal("50"), upfront_fees=Decimal("1000")))

    assert with_fees.cet_annual_percent > plain.cet_annual_percent
    assert with_fees.first_payment == plain.first_payment + Decimal("50.00")
    assert with_fees.baseline.total_cost > plain.baseline.total_cost


def test_extra_amortization_reduces_term_and_interest() -> None:
    result = calculate(
        make_inputs(
            term_months=120,
            extra_amortizations=(ExtraAmortization(month=6, amount=Decimal("30000")),),
        )
    )

    assert result.months_saved > 0
    assert result.interest_saved > 0
    assert result.with_extras.months < result.baseline.months == 120
    assert result.schedule[5].extra == Decimal("30000.00")
    assert result.schedule[-1].balance == Decimal(0)


def test_extra_amortization_that_clears_the_debt_ends_the_schedule() -> None:
    result = calculate(
        make_inputs(extra_amortizations=(ExtraAmortization(month=2, amount=Decimal("999999")),))
    )

    assert len(result.schedule) == 2
    assert result.schedule[-1].balance == Decimal(0)


def test_comparison_flags_divergent_installment_and_cet() -> None:
    declared = DeclaredValues(installment=Decimal("8000"), cet_annual_percent=Decimal("9.5"))
    result = calculate(make_inputs(declared=declared))

    by_key = {item.key: item for item in result.comparisons}
    assert by_key["installment"].diverges is True
    assert by_key["installment"].difference == Decimal("8000") - Decimal("8884.88")
    assert by_key["cet"].diverges is True


def test_comparison_accepts_declared_values_within_tolerance() -> None:
    first = calculate(make_inputs())
    declared = DeclaredValues(
        installment=first.first_payment, cet_annual_percent=first.cet_annual_percent
    )
    result = calculate(make_inputs(declared=declared))

    assert not any(item.diverges for item in result.comparisons)


def test_comparison_without_declared_values_has_no_difference() -> None:
    result = calculate(make_inputs())

    assert all(item.declared is None and not item.diverges for item in result.comparisons)


@pytest.mark.parametrize(
    "overrides",
    [
        {"principal": Decimal(0)},
        {"term_months": 0},
        {"term_months": 601},
        {"annual_rate_percent": Decimal(-1)},
        {"monthly_fee": Decimal(-1)},
        {"extra_amortizations": (ExtraAmortization(month=13, amount=Decimal(10)),)},
        {"extra_amortizations": (ExtraAmortization(month=1, amount=Decimal(0)),)},
    ],
)
def test_invalid_inputs_are_rejected(overrides: dict[str, object]) -> None:
    with pytest.raises(InvalidFinancingInputError):
        make_inputs(**overrides)
