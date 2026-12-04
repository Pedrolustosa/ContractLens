from uuid import UUID

from fastapi import APIRouter, Depends, Response, UploadFile, status

from app.modules.contracts.api.dependencies import (
    delete_contract_use_case,
    get_contract_file_use_case,
    get_contract_use_case,
    list_contracts_use_case,
    upload_contract_use_case,
)
from app.modules.contracts.api.schemas import ContractOut
from app.modules.contracts.application.use_cases import (
    DeleteContract,
    GetContract,
    GetContractFile,
    ListContracts,
    UploadContract,
)
from app.shared.auth import CurrentUser, get_current_user

router = APIRouter(prefix="/api/v1/contracts", tags=["contracts"])


@router.post("", response_model=ContractOut, status_code=status.HTTP_201_CREATED)
async def upload_contract(
    file: UploadFile,
    current: CurrentUser = Depends(get_current_user),
    use_case: UploadContract = Depends(upload_contract_use_case),
) -> ContractOut:
    content = await file.read()
    contract = await use_case.execute(
        owner_id=current.id,
        filename=file.filename or "contract.pdf",
        content=content,
    )
    return ContractOut.from_entity(contract)


@router.get("", response_model=list[ContractOut])
async def list_contracts(
    current: CurrentUser = Depends(get_current_user),
    use_case: ListContracts = Depends(list_contracts_use_case),
) -> list[ContractOut]:
    return [ContractOut.from_entity(contract) for contract in await use_case.execute(current.id)]


@router.get("/{contract_id}", response_model=ContractOut)
async def get_contract(
    contract_id: UUID,
    current: CurrentUser = Depends(get_current_user),
    use_case: GetContract = Depends(get_contract_use_case),
) -> ContractOut:
    return ContractOut.from_entity(await use_case.execute(contract_id, current.id))


@router.get("/{contract_id}/file", response_class=Response)
async def get_contract_file(
    contract_id: UUID,
    current: CurrentUser = Depends(get_current_user),
    use_case: GetContractFile = Depends(get_contract_file_use_case),
) -> Response:
    file = await use_case.execute(contract_id, current.id)
    return Response(
        content=file.content,
        media_type="application/pdf",
        headers={"Content-Disposition": f'inline; filename="{contract_id}.pdf"'},
    )


@router.delete("/{contract_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_contract(
    contract_id: UUID,
    current: CurrentUser = Depends(get_current_user),
    use_case: DeleteContract = Depends(delete_contract_use_case),
) -> Response:
    await use_case.execute(contract_id, current.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
