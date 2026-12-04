from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from app.modules.contracts.domain.entities import Contract


class PageSizeOut(BaseModel):
    page: int
    width: float
    height: float


class ContractOut(BaseModel):
    id: UUID
    filename: str
    size_bytes: int
    page_count: int
    pages: list[PageSizeOut]
    created_at: datetime

    @classmethod
    def from_entity(cls, contract: Contract) -> ContractOut:
        return cls(
            id=contract.id,
            filename=contract.filename,
            size_bytes=contract.size_bytes,
            page_count=contract.page_count,
            pages=[
                PageSizeOut(page=p.page, width=p.width, height=p.height) for p in contract.pages
            ],
            created_at=contract.created_at,
        )


class ContractsListOut(BaseModel):
    items: list[ContractOut]
    total: int
    page: int
    page_size: int
