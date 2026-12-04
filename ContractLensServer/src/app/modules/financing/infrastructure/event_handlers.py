from collections.abc import Awaitable, Callable
from typing import Protocol
from uuid import UUID

import structlog

from app.modules.financing.application.ports import FinancingUnitOfWork

logger = structlog.get_logger()


class AnalysisDeletedEvent(Protocol):
    analysis_id: UUID


def delete_financing_for_deleted_analysis(
    *, financing_uow_factory: Callable[[], FinancingUnitOfWork]
) -> Callable[[AnalysisDeletedEvent], Awaitable[None]]:
    async def handler(event: AnalysisDeletedEvent) -> None:
        async with financing_uow_factory() as uow:
            deleted = await uow.scenarios.delete(event.analysis_id)
            await uow.commit()
        logger.info(
            "financing_deleted_for_analysis",
            analysis_id=str(event.analysis_id),
            deleted=deleted,
        )

    return handler
