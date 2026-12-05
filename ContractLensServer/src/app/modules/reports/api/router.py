from uuid import UUID

from fastapi import APIRouter, Depends, Response

from app.modules.reports.api.dependencies import get_generate_analysis_report
from app.modules.reports.application.use_cases import GenerateAnalysisReport
from app.shared.auth import CurrentUser, get_current_user

router = APIRouter(prefix="/api/v1", tags=["reports"])


@router.get("/analyses/{analysis_id}/report")
async def download_analysis_report(
    analysis_id: UUID,
    current: CurrentUser = Depends(get_current_user),
    use_case: GenerateAnalysisReport = Depends(get_generate_analysis_report),
) -> Response:
    content, filename = await use_case.execute(analysis_id, current.id)
    return Response(
        content=content,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
