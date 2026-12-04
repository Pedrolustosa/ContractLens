from dataclasses import dataclass
from uuid import UUID

from app.modules.analysis.domain.contract_types import ContractType
from app.shared.events import DomainEvent


@dataclass(frozen=True, slots=True, kw_only=True)
class AnalysisCompleted(DomainEvent):
    analysis_id: UUID
    contract_id: UUID
    contract_type: ContractType
    clause_count: int
    high_risk_count: int


@dataclass(frozen=True, slots=True, kw_only=True)
class AnalysisDeleted(DomainEvent):
    analysis_id: UUID
