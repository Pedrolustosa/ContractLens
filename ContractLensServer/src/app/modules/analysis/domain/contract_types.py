"""Tipos de contrato como configuração: novo tipo = nova entrada em `CONTRACT_TYPE_CONFIGS`."""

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
        "Partes",
        "Quem são as partes do contrato (nome, documento e papel de cada uma).",
        ("contratante", "contratada", "locador", "locatario", "credor", "devedor", "qualificad"),
    ),
    ClauseSpec(
        "term",
        "Vigência",
        "Prazo de duração, data de início e de término.",
        ("vigencia", "prazo de", "prazo do contrato", "prazo da locacao"),
    ),
    ClauseSpec(
        "payment",
        "Valor e forma de pagamento",
        "Valores, periodicidade, vencimento e meios de pagamento.",
        ("forma de pagamento", "pagamento", "pagara", "valor mensal", "valor total"),
    ),
    ClauseSpec(
        "auto_renewal",
        "Renovação automática",
        "Se o contrato renova ou prorroga sozinho e como cancelar a renovação.",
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
                "Renova sem exigir aviso prévio, o que dificulta o cancelamento a tempo.",
            ),
            RiskRule(
                r"renov|prorrog",
                _MEDIUM,
                "A renovação automática pode prender você a novo período se não houver "
                "cancelamento a tempo.",
            ),
        ),
    ),
    ClauseSpec(
        "penalty",
        "Multa",
        "Multas e cláusulas penais por descumprimento ou rescisão antecipada.",
        ("multa", "clausula penal", "penalidade"),
        (
            RiskRule(
                r"\b([1-9]\d|\d{3,})(,\d+)?\s*%",
                _HIGH,
                "Percentual de multa elevado (a partir de 10%).",
            ),
            RiskRule(
                r"multa (integral|total)|valor integral",
                _HIGH,
                "Multa integral, sem proporcionalidade ao tempo restante.",
            ),
            RiskRule(
                r"\d+(,\d+)?\s*%|\d+ \(?\w+\)? (alugueis|mensalidades|parcelas)",
                _MEDIUM,
                "Confira se a multa é proporcional ao descumprimento.",
            ),
        ),
    ),
    ClauseSpec(
        "termination",
        "Rescisão",
        "Hipóteses, prazos de aviso e consequências da rescisão.",
        ("rescisao", "rescindir", "rescindido", "resilicao", "denuncia do contrato"),
        (
            RiskRule(
                r"unilateral|a qualquer tempo|imotivad|sem justa causa",
                _MEDIUM,
                "Rescisão unilateral ou imotivada: veja quem pode usá-la e com que aviso.",
            ),
        ),
    ),
    ClauseSpec(
        "jurisdiction",
        "Foro",
        "Foro (cidade/comarca) para resolver disputas.",
        ("foro", "comarca"),
        (
            RiskRule(
                r"foro de eleicao|elege(m)? o foro|fica eleito o foro",
                _MEDIUM,
                "Foro de eleição: verifique se é compatível com o seu domicílio.",
            ),
        ),
    ),
    ClauseSpec(
        "confidentiality",
        "Confidencialidade",
        "Dever de sigilo sobre informações do contrato.",
        ("confidencial", "sigilo", "nao divulgar"),
    ),
)

RENTAL_CONFIG = ContractTypeConfig(
    type=ContractType.RENTAL,
    label="Aluguel",
    detection_keywords=("locador", "locatario", "locacao", "aluguel", "imovel locado", "locado"),
    clause_specs=(
        *UNIVERSAL_CLAUSES,
        ClauseSpec(
            "readjustment",
            "Reajuste do aluguel",
            "Índice e periodicidade de reajuste.",
            ("reajuste", "igpm", "igp-m", "ipca", "indice de correcao"),
            (
                RiskRule(
                    r"reajust\w*.{0,60}(semestral|trimestral|mensalmente)",
                    _MEDIUM,
                    "Reajuste em prazo menor que 12 meses pode ser contestado; costuma-se "
                    "exigir periodicidade mínima anual.",
                ),
            ),
        ),
        ClauseSpec(
            "rental_guarantee",
            "Garantia da locação",
            "Fiador, caução, seguro-fiança ou título de capitalização.",
            ("fiador", "caucao", "seguro fianca", "titulo de capitalizacao", "garantia"),
            (
                RiskRule(
                    r"fiador.{0,120}(renuncia|beneficio de ordem)",
                    _MEDIUM,
                    "O fiador abre mão do benefício de ordem e responde diretamente pela dívida.",
                ),
            ),
        ),
    ),
)

SERVICES_CONFIG = ContractTypeConfig(
    type=ContractType.SERVICES,
    label="Prestação de serviços",
    detection_keywords=("prestacao de servicos", "prestador", "contratada", "escopo", "servicos"),
    clause_specs=(
        *UNIVERSAL_CLAUSES,
        ClauseSpec(
            "scope",
            "Escopo e entregas",
            "O que será entregue, prazos e critérios de aceite.",
            ("objeto", "escopo", "entrega", "servicos de"),
        ),
        ClauseSpec(
            "liability",
            "Responsabilidade e indenização",
            "Limites de responsabilidade, indenizações e perdas e danos.",
            ("responsabilidade", "indeniza", "perdas e danos"),
            (
                RiskRule(
                    r"ilimitad|integral|solidari",
                    _HIGH,
                    "Responsabilidade ilimitada ou solidária pode gerar custo muito acima do contrato.",
                ),
            ),
        ),
        ClauseSpec(
            "intellectual_property",
            "Propriedade intelectual",
            "Titularidade do que for produzido durante o contrato.",
            ("propriedade intelectual", "direitos autorais", "titularidade"),
        ),
    ),
)

FINANCING_FIGURES: tuple[FigureSpec, ...] = (
    FigureSpec("principal", "Valor financiado", "Valor principal financiado (R$), ex.: 300000.00"),
    FigureSpec("nominal_rate_annual", "Taxa nominal (a.a.)", "Taxa nominal anual em %, ex.: 9.50"),
    FigureSpec(
        "effective_rate_annual", "Taxa efetiva (a.a.)", "Taxa efetiva anual em %, ex.: 9.92"
    ),
    FigureSpec("term_months", "Prazo (meses)", "Número de parcelas/meses, ex.: 240"),
    FigureSpec("installment", "Parcela declarada", "Valor da primeira parcela (R$), ex.: 2900.00"),
    FigureSpec("cet_annual", "CET declarado (a.a.)", "Custo Efetivo Total anual em %, ex.: 10.35"),
    FigureSpec("amortization_system", "Sistema de amortização", "'sac' ou 'price'"),
)

FINANCING_CONFIG = ContractTypeConfig(
    type=ContractType.FINANCING,
    label="Financiamento",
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
            "Taxa de juros nominal",
            "Taxa nominal contratada.",
            ("taxa nominal", "juros nominal", "taxa de juros nominal"),
        ),
        ClauseSpec(
            "effective_rate",
            "Taxa de juros efetiva",
            "Taxa efetiva contratada.",
            ("taxa efetiva", "juros efetiva", "taxa de juros efetiva"),
        ),
        ClauseSpec(
            "cet",
            "Custo Efetivo Total (CET)",
            "CET anual e mensal informado.",
            ("custo efetivo total", "cet"),
        ),
        ClauseSpec(
            "amortization_system",
            "Sistema de amortização",
            "SAC, Price ou outro sistema.",
            ("sistema de amortizacao", "tabela price", "amortizacao constante", "sac"),
        ),
        ClauseSpec(
            "correction_index",
            "Índice de correção",
            "Índice que corrige saldo e parcelas (TR, IPCA, IGP-M...).",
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
                    r"igp-?m", _MEDIUM, "O IGP-M pode oscilar bastante e elevar saldo e parcelas."
                ),
            ),
        ),
        ClauseSpec(
            "insurance_fees",
            "Seguros e tarifas",
            "Seguros obrigatórios, tarifas e taxas cobradas junto às parcelas.",
            ("seguro", "tarifa", "taxa de administracao", "taxa de avaliacao"),
            (
                RiskRule(
                    r"obrigatori|tarifa de (avaliacao|cadastro)",
                    _MEDIUM,
                    "Confira se seguros e tarifas são obrigatórios e se você pode escolher a seguradora.",
                ),
            ),
            default_risk=_MEDIUM,
        ),
        ClauseSpec(
            "late_charges",
            "Juros e multa por atraso",
            "Encargos em caso de atraso no pagamento.",
            ("juros de mora", "multa moratoria", "atraso no pagamento", "inadimplemento"),
            (
                RiskRule(
                    r"multa[^.]{0,40}\b(1\d|[2-9]\d)\s*%", _HIGH, "Multa por atraso acima de 10%."
                ),
                RiskRule(
                    r"\d+(,\d+)?\s*%",
                    _MEDIUM,
                    "Encargos por atraso elevam o custo se houver inadimplência.",
                ),
            ),
        ),
        ClauseSpec(
            "acceleration",
            "Vencimento antecipado",
            "Hipóteses em que toda a dívida vence de uma vez.",
            ("vencimento antecipado", "vencera antecipadamente", "antecipadamente"),
            (
                RiskRule(
                    r"qualquer (descumprimento|atraso|inadimplemento)|independentemente de (notificacao|aviso)|sem (previa )?notificacao",
                    _HIGH,
                    "Vencimento antecipado por qualquer descumprimento ou sem notificação prévia.",
                ),
                RiskRule(
                    r"vencimento antecipado|antecipadamente",
                    _MEDIUM,
                    "Todo o saldo pode vencer de uma vez em certas hipóteses.",
                ),
            ),
        ),
        ClauseSpec(
            "early_payoff",
            "Amortização e quitação antecipada",
            "Direito e custo de amortizar ou quitar antes do prazo.",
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
                    "Restringe a quitação ou amortização antecipada.",
                ),
                RiskRule(r"tarifa|taxa|multa", _MEDIUM, "Há custo para antecipar o pagamento."),
            ),
        ),
        ClauseSpec(
            "collateral",
            "Garantia",
            "Bem ou garantia que assegura a dívida.",
            ("alienacao fiduciaria", "hipoteca", "garantia", "aval"),
            (
                RiskRule(
                    r"alienacao fiduciaria",
                    _MEDIUM,
                    "Alienação fiduciária: o bem fica em garantia e pode ser retomado se houver inadimplência.",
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
            f"Não foi possível identificar o tipo do contrato. Tipos suportados: {supported}."
        )
    return config
