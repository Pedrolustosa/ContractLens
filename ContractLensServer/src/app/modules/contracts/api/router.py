from uuid import UUID

from fastapi import APIRouter, Depends, Response, UploadFile, status

from app.modules.contracts.api.dependencies import (
    get_contract_file_use_case,
    get_contract_use_case,
    list_contracts_use_case,
    upload_contract_use_case,
)
from app.modules.contracts.api.schemas import ContractOut
from app.modules.contracts.application.use_cases import (
    GetContract,
    GetContractFile,
    ListContracts,
    UploadContract,
)

router = APIRouter(prefix="/api/v1/contracts", tags=["contracts"])


@router.post("", response_model=ContractOut, status_code=status.HTTP_201_CREATED)
async def upload_contract(
    file: UploadFile,
    use_case: UploadContract = Depends(upload_contract_use_case),
) -> ContractOut:
    content = await file.read()
    contract = await use_case.execute(filename=file.filename or "contrato.pdf", content=content)
    return ContractOut.from_entity(contract)


@router.get("", response_model=list[ContractOut])
async def list_contracts(
    use_case: ListContracts = Depends(list_contracts_use_case),
) -> list[ContractOut]:
    return [ContractOut.from_entity(contract) for contract in await use_case.execute()]


@router.get("/{contract_id}", response_model=ContractOut)
async def get_contract(
    contract_id: UUID, use_case: GetContract = Depends(get_contract_use_case)
) -> ContractOut:
    return ContractOut.from_entity(await use_case.execute(contract_id))


@router.get("/{contract_id}/file", response_class=Response)
async def get_contract_file(
    contract_id: UUID, use_case: GetContractFile = Depends(get_contract_file_use_case)
) -> Response:
    file = await use_case.execute(contract_id)
    return Response(
        content=file.content,
        media_type="application/pdf",
        headers={"Content-Disposition": f'inline; filename="{contract_id}.pdf"'},
    )
