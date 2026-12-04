from uuid import UUID

from app.shared.errors import InvalidInputError, NotFoundError


class InvalidFinancingInputError(InvalidInputError):
    code = "invalid_financing_inputs"


class FinancingNotFoundError(NotFoundError):
    code = "financing_not_found"

    def __init__(self, analysis_id: UUID) -> None:
        super().__init__(f"Ainda não há cálculo de financiamento para a análise {analysis_id}.")
