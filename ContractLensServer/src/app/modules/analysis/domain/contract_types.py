from dataclasses import dataclass
from enum import StrEnum

from app.modules.analysis.domain.errors import UnsupportedContractTypeError
from app.modules.analysis.domain.risk import RiskLevel, RiskRule


class ContractType(StrEnum):
    RENTAL = "rental"
    SERVICES = "services"
    FINANCING = "financing"
    UNKNOWN = "unknown"


@dataclass(frozen=True, slots=True)
class ClauseSpec:
    key: str
    label: str
    description: str
    keywords: tuple[str, ...]
    risk_rules: tuple[RiskRule, ...] = ()
    default_risk: RiskLevel = RiskLevel.LOW


@dataclass(frozen=True, slots=True)
class FigureSpec:
    key: str
    label: str
    description: str


@dataclass(frozen=True, slots=True)
class ContractTypeConfig:
    type: ContractType
    label: str
    detection_keywords: tuple[str, ...]
    clause_specs: tuple[ClauseSpec, ...]
    figure_specs: tuple[FigureSpec, ...] = ()


_MEDIUM = RiskLevel.MEDIUM
_HIGH = RiskLevel.HIGH
UNIVERSAL_CLAUSES: tuple[ClauseSpec, ...] = (
    ClauseSpec(
        "parties",
        "Parties",
        "Who the parties are (name, ID, and role of each).",
        ("contratante", "contratada", "locador", "locatario", "credor", "devedor", "qualificad"),
    ),
    ClauseSpec(
        "term",
        "Term",
        "Duration, start date, and end date.",
        ("vigencia", "prazo de", "prazo do contrato", "prazo da locacao"),
    ),
    ClauseSpec(
        "payment",
        "Amount and payment method",
        "Amounts, frequency, due dates, and payment methods.",
        ("forma de pagamento", "pagamento", "pagara", "valor mensal", "valor total"),
    ),
    ClauseSpec(
        "auto_renewal",
        "Automatic renewal",
        "Whether the contract renews or extends on its own and how to cancel renewal.",
        (
            "renovacao automatica",
            "renovado automaticamente",
            "prorrogado automaticamente",
            "prorrogacao automatica",
            "renovar-se-a",
        ),
        (
            RiskRule(
                r"(sem|independente(mente)? de) (previo )?(aviso|notificacao)",
                _HIGH,
                "Renews without prior notice, which makes timely cancellation harder.",
            ),
            RiskRule(
                r"renov|prorrog",
                _MEDIUM,
                "Automatic renewal may lock you into a new period if you do not cancel in time.",
            ),
        ),
    ),
    ClauseSpec(
        "penalty",
        "Penalty",
        "Penalties for breach or early termination.",
        ("multa", "clausula penal", "penalidade"),
        (
            RiskRule(
                r"\b([1-9]\d|\d{3,})(,\d+)?\s*%",
                _HIGH,
                "High penalty percentage (10% or more).",
            ),
            RiskRule(
                r"multa (integral|total)|valor integral",
                _HIGH,
                "Full penalty with no proportionality to the remaining term.",
            ),
            RiskRule(
                r"\d+(,\d+)?\s*%|\d+ \(?\w+\)? (alugueis|mensalidades|parcelas)",
                _MEDIUM,
                "Check whether the penalty is proportional to the breach.",
            ),
        ),
    ),
    ClauseSpec(
        "termination",
        "Termination",
        "Grounds, notice periods, and consequences of termination.",
        ("rescisao", "rescindir", "rescindido", "resilicao", "denuncia do contrato"),
        (
            RiskRule(
                r"unilateral|a qualquer tempo|imotivad|sem justa causa",
                _MEDIUM,
                "Unilateral or without-cause termination: see who may use it and with what notice.",
            ),
        ),
    ),
    ClauseSpec(
        "jurisdiction",
        "Venue",
        "Venue (city/district) for resolving disputes.",
        ("foro", "comarca"),
        (
            RiskRule(
                r"foro de eleicao|elege(m)? o foro|fica eleito o foro",
                _MEDIUM,
                "Chosen venue: check whether it matches your domicile.",
            ),
        ),
    ),
    ClauseSpec(
        "confidentiality",
        "Confidentiality",
        "Duty to keep contract information confidential.",
        ("confidencial", "sigilo", "nao divulgar"),
    ),
)
RENTAL_CONFIG = ContractTypeConfig(
    type=ContractType.RENTAL,
    label="Rental",
    detection_keywords=("locador", "locatario", "locacao", "aluguel", "imovel locado", "locado"),
    clause_specs=(
        *UNIVERSAL_CLAUSES,
        ClauseSpec(
            "readjustment",
            "Rent adjustment",
            "Index and frequency of rent adjustments.",
            ("reajuste", "igpm", "igp-m", "ipca", "indice de correcao"),
            (
                RiskRule(
                    r"reajust\w*.{0,60}(semestral|trimestral|mensalmente)",
                    _MEDIUM,
                    "Adjustment more often than every 12 months may be contested; annual cadence is usual.",
                ),
            ),
        ),
        ClauseSpec(
            "rental_guarantee",
            "Rental guarantee",
            "Guarantor, deposit, surety insurance, or capitalization title.",
            ("fiador", "caucao", "seguro fianca", "titulo de capitalizacao", "garantia"),
            (
                RiskRule(
                    r"fiador.{0,120}(renuncia|beneficio de ordem)",
                    _MEDIUM,
                    "The guarantor waives the benefit of order and is directly liable for the debt.",
                ),
            ),
        ),
    ),
)
SERVICES_CONFIG = ContractTypeConfig(
    type=ContractType.SERVICES,
    label="Services",
    detection_keywords=("prestacao de servicos", "prestador", "contratada", "escopo", "servicos"),
    clause_specs=(
        *UNIVERSAL_CLAUSES,
        ClauseSpec(
            "scope",
            "Scope and deliverables",
            "What will be delivered, deadlines, and acceptance criteria.",
            ("objeto", "escopo", "entrega", "servicos de"),
        ),
        ClauseSpec(
            "liability",
            "Liability and indemnity",
            "Liability caps, indemnities, and damages.",
            ("responsabilidade", "indeniza", "perdas e danos"),
            (
                RiskRule(
                    r"ilimitad|integral|solidari",
                    _HIGH,
                    "Unlimited or joint liability can create cost far beyond the contract.",
                ),
            ),
        ),
        ClauseSpec(
            "intellectual_property",
            "Intellectual property",
            "Ownership of work produced under the contract.",
            ("propriedade intelectual", "direitos autorais", "titularidade"),
        ),
    ),
)
FINANCING_FIGURES: tuple[FigureSpec, ...] = (
    FigureSpec("principal", "Financed amount", "Principal financed amount (BRL), e.g. 300000.00"),
    FigureSpec("nominal_rate_annual", "Nominal rate (p.a.)", "Nominal annual rate in %, e.g. 9.50"),
    FigureSpec(
        "effective_rate_annual", "Effective rate (p.a.)", "Effective annual rate in %, e.g. 9.92"
    ),
    FigureSpec("term_months", "Term (months)", "Number of installments/months, e.g. 240"),
    FigureSpec(
        "installment", "Declared installment", "First installment amount (BRL), e.g. 2900.00"
    ),
    FigureSpec("cet_annual", "Declared CET (p.a.)", "Total Effective Cost annual %, e.g. 10.35"),
    FigureSpec("amortization_system", "Amortization system", "'sac' or 'price'"),
)
FINANCING_CONFIG = ContractTypeConfig(
    type=ContractType.FINANCING,
    label="Financing",
    detection_keywords=(
        "financiamento",
        "financiad",
        "credor",
        "devedor",
        "custo efetivo total",
        "cet",
        "taxa de juros",
        "amortizacao",
        "alienacao fiduciaria",
    ),
    clause_specs=(
        *UNIVERSAL_CLAUSES,
        ClauseSpec(
            "nominal_rate",
            "Nominal interest rate",
            "Contracted nominal rate.",
            ("taxa nominal", "juros nominal", "taxa de juros nominal"),
        ),
        ClauseSpec(
            "effective_rate",
            "Effective interest rate",
            "Contracted effective rate.",
            ("taxa efetiva", "juros efetiva", "taxa de juros efetiva"),
        ),
        ClauseSpec(
            "cet",
            "Total Effective Cost (CET)",
            "Stated annual and monthly CET.",
            ("custo efetivo total", "cet"),
        ),
        ClauseSpec(
            "amortization_system",
            "Amortization system",
            "SAC, Price, or another system.",
            ("sistema de amortizacao", "tabela price", "amortizacao constante", "sac"),
        ),
        ClauseSpec(
            "correction_index",
            "Indexation",
            "Index that adjusts balance and installments (TR, IPCA, IGP-M...).",
            (
                "indice de correcao",
                "correcao monetaria",
                "atualizacao monetaria",
                "tr ",
                "ipca",
                "igpm",
            ),
            (
                RiskRule(
                    r"igp-?m",
                    _MEDIUM,
                    "IGP-M can swing sharply and raise the balance and installments.",
                ),
            ),
        ),
        ClauseSpec(
            "insurance_fees",
            "Insurance and fees",
            "Mandatory insurance, fees, and charges billed with installments.",
            ("seguro", "tarifa", "taxa de administracao", "taxa de avaliacao"),
            (
                RiskRule(
                    r"obrigatori|tarifa de (avaliacao|cadastro)",
                    _MEDIUM,
                    "Check whether insurance and fees are mandatory and whether you may choose the insurer.",
                ),
            ),
            default_risk=_MEDIUM,
        ),
        ClauseSpec(
            "late_charges",
            "Late interest and penalties",
            "Charges when payment is late.",
            ("juros de mora", "multa moratoria", "atraso no pagamento", "inadimplemento"),
            (
                RiskRule(
                    r"multa[^.]{0,40}\b(1\d|[2-9]\d)\s*%",
                    _HIGH,
                    "Late penalty above 10%.",
                ),
                RiskRule(
                    r"\d+(,\d+)?\s*%",
                    _MEDIUM,
                    "Late charges raise the cost if you fall behind.",
                ),
            ),
        ),
        ClauseSpec(
            "acceleration",
            "Acceleration",
            "Cases where the full debt becomes due at once.",
            ("vencimento antecipado", "vencera antecipadamente", "antecipadamente"),
            (
                RiskRule(
                    r"qualquer (descumprimento|atraso|inadimplemento)|independentemente de (notificacao|aviso)|sem (previa )?notificacao",
                    _HIGH,
                    "Acceleration for any breach or without prior notice.",
                ),
                RiskRule(
                    r"vencimento antecipado|antecipadamente",
                    _MEDIUM,
                    "The full balance may become due at once in some cases.",
                ),
            ),
        ),
        ClauseSpec(
            "early_payoff",
            "Early amortization and payoff",
            "Right and cost to amortize or pay off early.",
            (
                "quitacao antecipada",
                "amortizacao antecipada",
                "liquidacao antecipada",
                "pagamento antecipado",
            ),
            (
                RiskRule(
                    r"vedad|nao (sera )?permitid|proibid",
                    _HIGH,
                    "Restricts early payoff or amortization.",
                ),
                RiskRule(r"tarifa|taxa|multa", _MEDIUM, "There is a cost to pay early."),
            ),
        ),
        ClauseSpec(
            "collateral",
            "Collateral",
            "Asset or security backing the debt.",
            ("alienacao fiduciaria", "hipoteca", "garantia", "aval"),
            (
                RiskRule(
                    r"alienacao fiduciaria",
                    _MEDIUM,
                    "Fiduciary alienation: the asset is collateral and may be repossessed on default.",
                ),
            ),
        ),
    ),
    figure_specs=FINANCING_FIGURES,
)
CONTRACT_TYPE_CONFIGS: dict[ContractType, ContractTypeConfig] = {
    config.type: config for config in (RENTAL_CONFIG, SERVICES_CONFIG, FINANCING_CONFIG)
}


def get_config(contract_type: ContractType) -> ContractTypeConfig:
    config = CONTRACT_TYPE_CONFIGS.get(contract_type)
    if config is None:
        supported = ", ".join(c.label.lower() for c in CONTRACT_TYPE_CONFIGS.values())
        raise UnsupportedContractTypeError(
            f"Could not identify the contract type. Supported types: {supported}."
        )
    return config
