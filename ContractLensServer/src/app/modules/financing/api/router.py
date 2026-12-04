from uuid import UUID

from fastapi import APIRouter, Depends

from app.modules.financing.api.dependencies import (
    calculate_financing_use_case,
    get_financing_use_case,
)
from app.modules.financing.api.schemas import FinancingInputsIn, FinancingOut
from app.modules.financing.application.use_cases import CalculateFinancing, GetFinancing
from app.shared.auth import CurrentUser, get_current_user

router = APIRouter(prefix="/api/v1/analyses/{analysis_id}/financing", tags=["financing"])


@router.post("", response_model=FinancingOut)
async def calculate_financing(
    analysis_id: UUID,
    body: FinancingInputsIn,
    current: CurrentUser = Depends(get_current_user),
    use_case: CalculateFinancing = Depends(calculate_financing_use_case),
) -> FinancingOut:
    return FinancingOut.from_outcome(
        await use_case.execute(analysis_id, current.id, body.to_domain())
    )


@router.get("", response_model=FinancingOut)
async def get_financing(
    analysis_id: UUID,
    current: CurrentUser = Depends(get_current_user),
    use_case: GetFinancing = Depends(get_financing_use_case),
) -> FinancingOut:
    return FinancingOut.from_outcome(await use_case.execute(analysis_id, current.id))
