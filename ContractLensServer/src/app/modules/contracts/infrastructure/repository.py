from collections.abc import Sequence
from typing import Literal, cast
from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.contracts.domain.entities import (
    BoundingBox,
    Contract,
    PageSize,
    TextChunk,
)
from app.modules.contracts.infrastructure.models import ContractChunkModel, ContractModel
from app.shared.database import Base, SqlAlchemyUnitOfWork
from app.shared.timestamps import ensure_utc


def _to_entity(model: ContractModel) -> Contract:
    return Contract(
        id=model.id,
        owner_id=model.owner_id,
        filename=model.filename,
        storage_key=model.storage_key,
        size_bytes=model.size_bytes,
        sha256=model.sha256,
        page_count=model.page_count,
        pages=tuple(
            PageSize(page=int(p["page"]), width=p["width"], height=p["height"]) for p in model.pages
        ),
        created_at=ensure_utc(model.created_at),
    )


def _chunk_to_entity(model: ContractChunkModel) -> TextChunk:
    return TextChunk(
        id=model.chunk_id,
        page=model.page,
        order=model.position,
        text=model.text,
        bbox=BoundingBox(x0=model.x0, top=model.top, x1=model.x1, bottom=model.bottom),
        kind=cast("Literal['text', 'table']", model.kind) if model.kind else "text",
    )


class SqlAlchemyContractRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, contract: Contract, chunks: Sequence[TextChunk]) -> None:
        self._session.add(
            ContractModel(
                id=contract.id,
                owner_id=contract.owner_id,
                filename=contract.filename,
                storage_key=contract.storage_key,
                size_bytes=contract.size_bytes,
                sha256=contract.sha256,
                page_count=contract.page_count,
                pages=[
                    {"page": p.page, "width": p.width, "height": p.height} for p in contract.pages
                ],
                created_at=contract.created_at,
            )
        )
        await self._session.flush()
        self._session.add_all(
            ContractChunkModel(
                contract_id=contract.id,
                chunk_id=chunk.id,
                page=chunk.page,
                position=chunk.order,
                kind=chunk.kind,
                text=chunk.text,
                x0=chunk.bbox.x0,
                top=chunk.bbox.top,
                x1=chunk.bbox.x1,
                bottom=chunk.bbox.bottom,
            )
            for chunk in chunks
        )

    async def get_for_owner(self, contract_id: UUID, owner_id: UUID) -> Contract | None:
        result = await self._session.scalars(
            select(ContractModel).where(
                ContractModel.id == contract_id,
                ContractModel.owner_id == owner_id,
            )
        )
        model = result.first()
        return _to_entity(model) if model else None

    async def list_by_owner(self, owner_id: UUID) -> Sequence[Contract]:
        result = await self._session.scalars(
            select(ContractModel)
            .where(ContractModel.owner_id == owner_id)
            .order_by(ContractModel.created_at.desc())
        )
        return [_to_entity(model) for model in result]

    async def get_chunks(self, contract_id: UUID) -> Sequence[TextChunk]:
        result = await self._session.scalars(
            select(ContractChunkModel)
            .where(ContractChunkModel.contract_id == contract_id)
            .order_by(ContractChunkModel.page, ContractChunkModel.position)
        )
        return [_chunk_to_entity(model) for model in result]

    async def delete_for_owner(self, contract_id: UUID, owner_id: UUID) -> bool:
        analyses = Base.metadata.tables["analyses"]
        result = await self._session.execute(
            delete(ContractModel).where(
                ContractModel.id == contract_id,
                ContractModel.owner_id == owner_id,
            )
        )
        deleted = (result.rowcount or 0) > 0
        if deleted:
            await self._session.execute(
                delete(analyses).where(
                    analyses.c.contract_id == contract_id,
                    analyses.c.owner_id == owner_id,
                )
            )
        return deleted


class SqlAlchemyContractsUnitOfWork(SqlAlchemyUnitOfWork):
    contracts: SqlAlchemyContractRepository

    def _init_repositories(self) -> None:
        self.contracts = SqlAlchemyContractRepository(self.session)
