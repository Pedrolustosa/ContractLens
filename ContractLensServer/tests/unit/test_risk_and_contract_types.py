import pytest

from app.modules.analysis.domain.contract_types import (
    CONTRACT_TYPE_CONFIGS,
    UNIVERSAL_CLAUSES,
    ClauseSpec,
    ContractType,
    ContractTypeConfig,
    get_config,
)
from app.modules.analysis.domain.errors import UnsupportedContractTypeError
from app.modules.analysis.domain.risk import RiskLevel, RiskRule, assess_risk


def spec(key: str, config_type: ContractType = ContractType.RENTAL) -> ClauseSpec:
    return next(s for s in get_config(config_type).clause_specs if s.key == key)


def test_high_rule_overrides_lower_proposed_level() -> None:
    result = assess_risk(
        spec("auto_renewal").risk_rules,
        "O contrato será renovado automaticamente, sem aviso prévio das partes.",
        RiskLevel.LOW,
        "",
    )

    assert result.level == RiskLevel.HIGH
    assert "aviso" in result.reason.lower()


def test_proposed_level_is_kept_when_higher_than_rules() -> None:
    result = assess_risk(
        spec("jurisdiction").risk_rules,
        "Fica eleito o foro de Recife.",
        RiskLevel.HIGH,
        "Distante.",
    )

    assert (result.level, result.reason) == (RiskLevel.HIGH, "Distante.")


def test_penalty_percentage_thresholds() -> None:
    rules = spec("penalty").risk_rules

    assert (
        assess_risk(rules, "Multa de 20% sobre o contrato.", RiskLevel.LOW, "").level
        == RiskLevel.HIGH
    )
    assert assess_risk(rules, "Multa de 2% ao mês.", RiskLevel.LOW, "").level == RiskLevel.MEDIUM
    assert (
        assess_risk(rules, "Haverá multa por descumprimento.", RiskLevel.LOW, "").level
        == RiskLevel.LOW
    )


def test_low_risk_without_reason_gets_default_text() -> None:
    result = assess_risk((), "Texto neutro.", RiskLevel.LOW, "")

    assert result.level == RiskLevel.LOW
    assert result.reason


def test_rule_reason_is_used_when_level_matches_and_no_reason_given() -> None:
    rule = RiskRule(r"teste", RiskLevel.MEDIUM, "Motivo da regra.")

    assert assess_risk((rule,), "um teste", RiskLevel.MEDIUM, "").reason == "Motivo da regra."


def test_all_mvp_types_are_configured_with_unique_clause_keys() -> None:
    assert {ContractType.RENTAL, ContractType.SERVICES, ContractType.FINANCING} <= set(
        CONTRACT_TYPE_CONFIGS
    )
    for config in CONTRACT_TYPE_CONFIGS.values():
        keys = [s.key for s in config.clause_specs]
        assert len(keys) == len(set(keys))
        assert {s.key for s in UNIVERSAL_CLAUSES} <= set(keys)


def test_financing_config_has_financing_clauses_and_figures() -> None:
    config = get_config(ContractType.FINANCING)
    keys = {s.key for s in config.clause_specs}

    assert {"cet", "amortization_system", "acceleration", "early_payoff", "collateral"} <= keys
    assert {"principal", "term_months", "installment"} <= {f.key for f in config.figure_specs}


def test_unknown_type_is_not_supported() -> None:
    with pytest.raises(UnsupportedContractTypeError, match="Tipos suportados"):
        get_config(ContractType.UNKNOWN)


def test_new_type_is_just_configuration(monkeypatch: pytest.MonkeyPatch) -> None:
    custom = ContractTypeConfig(
        type=ContractType.UNKNOWN,
        label="Personalizado",
        detection_keywords=("custom",),
        clause_specs=UNIVERSAL_CLAUSES,
    )
    monkeypatch.setitem(CONTRACT_TYPE_CONFIGS, ContractType.UNKNOWN, custom)

    assert get_config(ContractType.UNKNOWN).label == "Personalizado"
