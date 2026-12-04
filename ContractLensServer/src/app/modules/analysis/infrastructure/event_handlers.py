import structlog

from app.modules.analysis.domain.events import AnalysisCompleted

logger = structlog.get_logger()


async def log_analysis_completed(event: AnalysisCompleted) -> None:
    logger.info(
        "analysis_completed",
        analysis_id=str(event.analysis_id),
        contract_type=event.contract_type.value,
        clauses=event.clause_count,
        high_risk=event.high_risk_count,
    )
