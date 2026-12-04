import asyncio
import hashlib
from collections.abc import Sequence
from uuid import UUID

from app.modules.contracts.application.dtos import ContractFile, ContractText
from app.modules.contracts.application.ports import (
    ContractsUnitOfWork,
    FileStorage,
    PdfTextExtractor,
)
from app.modules.contracts.domain.entities import Contract, ensure_selectable_text
from app.modules.contracts.domain.errors import (
    ContractNotFoundError,
    FileTooLargeError,
    InvalidPdfError,
)

PDF_MAGIC = b"%PDF-"


class UploadContract:
    def __init__(
        self,
        uow: ContractsUnitOfWork,
        storage: FileStorage,
        extractor: PdfTextExtractor,
        max_upload_bytes: int,
    ) -> None:
        self._uow = uow
        self._storage = storage
        self._extractor = extractor
        self._max_upload_bytes = max_upload_bytes

    async def execute(self, *, owner_id: UUID, filename: str, content: bytes) -> Contract:
        if len(content) > self._max_upload_bytes:
            limit_mb = self._max_upload_bytes // (1024 * 1024)
            raise FileTooLargeError(f"The file exceeds the {limit_mb} MB limit.")
        if not content.startswith(PDF_MAGIC):
            raise InvalidPdfError("The uploaded file is not a valid PDF.")
        document = await asyncio.to_thread(self._extractor.extract, content)
        ensure_selectable_text(list(document.chunks))
        contract = Contract.create(
            owner_id=owner_id,
            filename=filename,
            size_bytes=len(content),
            sha256=hashlib.sha256(content).hexdigest(),
            pages=document.pages,
        )
        await self._storage.save(contract.storage_key, content)
        async with self._uow as uow:
            await uow.contracts.add(contract, document.chunks)
            await uow.commit()
        return contract


class ListContracts:
    def __init__(self, uow: ContractsUnitOfWork) -> None:
        self._uow = uow

    async def execute(self, owner_id: UUID) -> Sequence[Contract]:
        async with self._uow as uow:
            return await uow.contracts.list_by_owner(owner_id)


class GetContract:
    def __init__(self, uow: ContractsUnitOfWork) -> None:
        self._uow = uow

    async def execute(self, contract_id: UUID, owner_id: UUID) -> Contract:
        async with self._uow as uow:
            contract = await uow.contracts.get_for_owner(contract_id, owner_id)
        if contract is None:
            raise ContractNotFoundError(contract_id)
        return contract


class GetContractText:
    def __init__(self, uow: ContractsUnitOfWork) -> None:
        self._uow = uow

    async def execute(self, contract_id: UUID, owner_id: UUID) -> ContractText:
        async with self._uow as uow:
            contract = await uow.contracts.get_for_owner(contract_id, owner_id)
            if contract is None:
                raise ContractNotFoundError(contract_id)
            chunks = await uow.contracts.get_chunks(contract_id)
        return ContractText(contract=contract, chunks=chunks)


class GetContractFile:
    def __init__(self, uow: ContractsUnitOfWork, storage: FileStorage) -> None:
        self._uow = uow
        self._storage = storage

    async def execute(self, contract_id: UUID, owner_id: UUID) -> ContractFile:
        async with self._uow as uow:
            contract = await uow.contracts.get_for_owner(contract_id, owner_id)
        if contract is None:
            raise ContractNotFoundError(contract_id)
        return ContractFile(
            filename=contract.filename, content=await self._storage.read(contract.storage_key)
        )


class DeleteContract:
    def __init__(self, uow: ContractsUnitOfWork, storage: FileStorage) -> None:
        self._uow = uow
        self._storage = storage

    async def execute(self, contract_id: UUID, owner_id: UUID) -> None:
        async with self._uow as uow:
            contract = await uow.contracts.get_for_owner(contract_id, owner_id)
            if contract is None:
                raise ContractNotFoundError(contract_id)
            await uow.contracts.delete_for_owner(contract_id, owner_id)
            await uow.commit()
        await self._storage.delete(contract.storage_key)
