from uuid import UUID

from app.shared.errors import ConflictError, NotFoundError


class AnalysisNotFoundError(NotFoundError):
    code = "analysis_not_found"

    def __init__(self, analysis_id: UUID) -> None:
        super().__init__(f"Analysis {analysis_id} was not found.")


class AnalysisNotReadyError(ConflictError):
    code = "analysis_not_ready"

    def __init__(self) -> None:
        super().__init__("A análise ainda não foi concluída.")
