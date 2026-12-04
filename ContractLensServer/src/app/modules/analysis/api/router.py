from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, Query, status
from pydantic import BaseModel

from app.modules.analysis.api.dependencies import (
    get_analysis_use_case,
    get_run_analysis,
    list_analyses_use_case,
    start_analysis_use_case,
)
from app.modules.analysis.api.schemas import AnalysesListOut, AnalysisOut, AnalysisSummaryOut
from app.modules.analysis.application.dtos import AnalysesListParams
from app.modules.analysis.application.use_cases import (
    GetAnalysis,
    ListAnalyses,
    RunAnalysis,
    StartAnalysis,
)
from app.modules.analysis.domain.entities import JobStatus
from app.shared.auth import CurrentUser, get_current_user
from app.shared.errors import InvalidInputError

router = APIRouter(prefix="/api/v1", tags=["analysis"])


class AnalysesListQuery(BaseModel):
    contract_ids: str | None = None
    status_filter: JobStatus | None = None
    has_high_risk: bool | None = None
    page: int = 1
    page_size: int = 10


def parse_analyses_list_query(
    contract_ids: str | None = Query(default=None),
    status_filter: JobStatus | None = Query(default=None, alias="status"),
    has_high_risk: bool | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=50),
) -> AnalysesListQuery:
    return AnalysesListQuery(
        contract_ids=contract_ids,
        status_filter=status_filter,
        has_high_risk=has_high_risk,
        page=page,
        page_size=page_size,
    )


@router.post(
    "/contracts/{contract_id}/analyses",
    response_model=AnalysisOut,
    status_code=status.HTTP_202_ACCEPTED,
)
async def start_analysis(
    contract_id: UUID,
    background: BackgroundTasks,
    current: CurrentUser = Depends(get_current_user),
    use_case: StartAnalysis = Depends(start_analysis_use_case),
    run_analysis: RunAnalysis = Depends(get_run_analysis),
) -> AnalysisOut:
    analysis = await use_case.execute(contract_id, current.id)
    background.add_task(run_analysis.execute, analysis.id)
    return AnalysisOut.from_entity(analysis)


def _parse_contract_ids(raw: str | None) -> tuple[UUID, ...] | None:
    if not raw:
        return None
    values = [value.strip() for value in raw.split(",") if value.strip()]
    if len(values) > 50:
        raise InvalidInputError("O parâmetro contract_ids aceita no máximo 50 IDs.")
    try:
        return tuple(UUID(value) for value in values)
    except ValueError as exc:
        raise InvalidInputError("O parâmetro contract_ids contém um UUID inválido.") from exc


@router.get("/analyses", response_model=AnalysesListOut)
async def list_analyses(
    params: AnalysesListQuery = Depends(parse_analyses_list_query),
    current: CurrentUser = Depends(get_current_user),
    use_case: ListAnalyses = Depends(list_analyses_use_case),
) -> AnalysesListOut:
    result = await use_case.execute(
        current.id,
        AnalysesListParams(
            contract_ids=_parse_contract_ids(params.contract_ids),
            status=params.status_filter,
            has_high_risk=params.has_high_risk,
            page=params.page,
            page_size=params.page_size,
        ),
    )
    return AnalysesListOut(
        items=[AnalysisSummaryOut.from_entity(a) for a in result.items],
        total=result.total,
        page=result.page,
        page_size=result.page_size,
    )


@router.get("/analyses/{analysis_id}", response_model=AnalysisOut)
async def get_analysis(
    analysis_id: UUID,
    current: CurrentUser = Depends(get_current_user),
    use_case: GetAnalysis = Depends(get_analysis_use_case),
) -> AnalysisOut:
    return AnalysisOut.from_entity(await use_case.execute(analysis_id, current.id))
