from dataclasses import dataclass
from uuid import UUID

from app.shared.events import DomainEvent


@dataclass(frozen=True, slots=True, kw_only=True)
class ContractDeleted(DomainEvent):
    contract_id: UUID
    owner_id: UUID
