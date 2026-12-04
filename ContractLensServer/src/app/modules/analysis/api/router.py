from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, status

from app.modules.analysis.api.dependencies import (
    get_analysis_use_case,
    get_run_analysis,
    list_analyses_use_case,
    start_analysis_use_case,
)
from app.modules.analysis.api.schemas import AnalysisOut, AnalysisSummaryOut
from app.modules.analysis.application.use_cases import (
    GetAnalysis,
    ListAnalyses,
    RunAnalysis,
    StartAnalysis,
)
from app.shared.auth import CurrentUser, get_current_user

router = APIRouter(prefix="/api/v1", tags=["analysis"])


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


@router.get("/analyses", response_model=list[AnalysisSummaryOut])
async def list_analyses(
    contract_id: UUID | None = None,
    current: CurrentUser = Depends(get_current_user),
    use_case: ListAnalyses = Depends(list_analyses_use_case),
) -> list[AnalysisSummaryOut]:
    return [
        AnalysisSummaryOut.from_entity(a) for a in await use_case.execute(current.id, contract_id)
    ]


@router.get("/analyses/{analysis_id}", response_model=AnalysisOut)
async def get_analysis(
    analysis_id: UUID,
    current: CurrentUser = Depends(get_current_user),
    use_case: GetAnalysis = Depends(get_analysis_use_case),
) -> AnalysisOut:
    return AnalysisOut.from_entity(await use_case.execute(analysis_id, current.id))
