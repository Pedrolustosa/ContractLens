from collections.abc import Callable
from uuid import UUID

from app.modules.analysis.application.use_cases import GetAnalysis
from app.modules.analysis.domain.contract_types import ContractType
from app.modules.analysis.domain.errors import AnalysisNotFoundError
from app.modules.financing.domain.errors import FinancingNotFoundError


class AnalysisModuleAccessPolicy:
    def __init__(self, get_analysis_factory: Callable[[], GetAnalysis]) -> None:
        self._get_analysis_factory = get_analysis_factory

    async def ensure_accessible_financing(self, analysis_id: UUID, owner_id: UUID) -> None:
        try:
            analysis = await self._get_analysis_factory().execute(analysis_id, owner_id)
        except AnalysisNotFoundError as exc:
            raise FinancingNotFoundError(analysis_id) from exc
        if analysis.contract_type != ContractType.FINANCING:
            raise FinancingNotFoundError(analysis_id)
