from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import StrEnum


class ReportRiskLevel(StrEnum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

    @property
    def rank(self) -> int:
        return {ReportRiskLevel.HIGH: 2, ReportRiskLevel.MEDIUM: 1, ReportRiskLevel.LOW: 0}[self]

    @property
    def label_pt(self) -> str:
        return {
            ReportRiskLevel.HIGH: "Alto",
            ReportRiskLevel.MEDIUM: "Médio",
            ReportRiskLevel.LOW: "Baixo",
        }[self]


LEGAL_NOTICE = (
    "Esta análise é um auxílio de leitura e não substitui a orientação de um "
    "advogado ou consultor financeiro."
)

PRODUCT_NAME = "ContractLens"


@dataclass(frozen=True, slots=True)
class ReportClause:
    title: str
    risk: ReportRiskLevel
    risk_reason: str
    plain_summary: str
    quote: str
    page: int


@dataclass(frozen=True, slots=True)
class FinancingComparisonRow:
    label: str
    declared: Decimal | None
    calculated: Decimal
    difference: Decimal | None
    diverges: bool
    unit: str


@dataclass(frozen=True, slots=True)
class FinancingConfirmedInputs:
    principal: Decimal
    annual_rate_percent: Decimal
    rate_kind: str
    term_months: int
    system: str
    monthly_fee: Decimal
    upfront_fees: Decimal


@dataclass(frozen=True, slots=True)
class FinancingSection:
    confirmed: FinancingConfirmedInputs
    comparisons: tuple[FinancingComparisonRow, ...]
    total_cost: Decimal
    total_interest: Decimal
    interest_saved: Decimal
    months_saved: int


@dataclass(frozen=True, slots=True)
class AnalysisReport:
    product_name: str
    contract_filename: str
    contract_type_label: str
    analyzed_at: datetime
    summary: str
    legal_notice: str
    clauses: tuple[ReportClause, ...]
    financing: FinancingSection | None

    @property
    def risk_counts(self) -> dict[ReportRiskLevel, int]:
        counts = {level: 0 for level in ReportRiskLevel}
        for clause in self.clauses:
            counts[clause.risk] += 1
        return counts


def sort_clauses_by_risk(clauses: Sequence[ReportClause]) -> tuple[ReportClause, ...]:
    return tuple(sorted(clauses, key=lambda clause: (-clause.risk.rank, clause.title)))
