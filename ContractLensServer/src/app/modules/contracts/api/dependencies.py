from collections.abc import Callable
from typing import cast

from fastapi import Depends, Request

from app.config import Settings
from app.modules.contracts.application.ports import (
    ContractsUnitOfWork,
    FileStorage,
    PdfTextExtractor,
)
from app.modules.contracts.application.use_cases import (
    DeleteContract,
    GetContract,
    GetContractFile,
    ListContracts,
    UploadContract,
)
from app.shared.events import EventBus


def get_contracts_uow(request: Request) -> ContractsUnitOfWork:
    factory = cast("Callable[[], ContractsUnitOfWork]", request.app.state.contracts_uow_factory)
    return factory()


def get_storage(request: Request) -> FileStorage:
    return cast("FileStorage", request.app.state.storage)


def get_event_bus(request: Request) -> EventBus:
    return cast("EventBus", request.app.state.event_bus)


def get_pdf_extractor(request: Request) -> PdfTextExtractor:
    return cast("PdfTextExtractor", request.app.state.pdf_extractor)


def get_app_settings(request: Request) -> Settings:
    return cast("Settings", request.app.state.settings)


def upload_contract_use_case(
    uow: ContractsUnitOfWork = Depends(get_contracts_uow),
    storage: FileStorage = Depends(get_storage),
    extractor: PdfTextExtractor = Depends(get_pdf_extractor),
    settings: Settings = Depends(get_app_settings),
) -> UploadContract:
    return UploadContract(uow, storage, extractor, settings.max_upload_bytes)


def list_contracts_use_case(uow: ContractsUnitOfWork = Depends(get_contracts_uow)) -> ListContracts:
    return ListContracts(uow)


def get_contract_use_case(uow: ContractsUnitOfWork = Depends(get_contracts_uow)) -> GetContract:
    return GetContract(uow)


def get_contract_file_use_case(
    uow: ContractsUnitOfWork = Depends(get_contracts_uow),
    storage: FileStorage = Depends(get_storage),
) -> GetContractFile:
    return GetContractFile(uow, storage)


def delete_contract_use_case(
    uow: ContractsUnitOfWork = Depends(get_contracts_uow),
    storage: FileStorage = Depends(get_storage),
    event_bus: EventBus = Depends(get_event_bus),
) -> DeleteContract:
    return DeleteContract(uow, storage, event_bus)
