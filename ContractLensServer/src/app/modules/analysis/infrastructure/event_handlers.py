from collections.abc import Awaitable, Callable
from typing import Protocol
from uuid import UUID

import structlog

from app.modules.analysis.application.ports import AnalysisUnitOfWork
from app.modules.analysis.domain.events import AnalysisCompleted, AnalysisDeleted
from app.shared.events import EventBus

logger = structlog.get_logger()


async def log_analysis_completed(event: AnalysisCompleted) -> None:
    logger.info(
        "analysis_completed",
        analysis_id=str(event.analysis_id),
        contract_type=event.contract_type.value,
        clauses=event.clause_count,
        high_risk=event.high_risk_count,
    )


class ContractDeletedEvent(Protocol):
    contract_id: UUID
    owner_id: UUID


def delete_analyses_for_deleted_contract(
    *,
    analysis_uow_factory: Callable[[], AnalysisUnitOfWork],
    event_bus: EventBus,
) -> Callable[[ContractDeletedEvent], Awaitable[None]]:
    async def handler(event: ContractDeletedEvent) -> None:
        async with analysis_uow_factory() as uow:
            deleted_ids = await uow.analyses.delete_for_contract(event.contract_id, event.owner_id)
            await uow.commit()
        for analysis_id in deleted_ids:
            await event_bus.publish(AnalysisDeleted(analysis_id=analysis_id))
        logger.info(
            "analyses_deleted_for_contract",
            contract_id=str(event.contract_id),
            owner_id=str(event.owner_id),
            analyses_deleted=len(deleted_ids),
        )

    return handler
