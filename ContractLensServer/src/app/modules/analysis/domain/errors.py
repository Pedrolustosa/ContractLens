from uuid import UUID

from app.shared.errors import ExternalServiceError, InvalidInputError, NotFoundError


class AnalysisNotFoundError(NotFoundError):
    code = "analysis_not_found"

    def __init__(self, analysis_id: UUID) -> None:
        super().__init__(f"Analysis {analysis_id} was not found.")


class UnsupportedContractTypeError(InvalidInputError):
    code = "unsupported_contract_type"


class LLMOutputInvalidError(ExternalServiceError):
    code = "llm_output_invalid"


class InvalidAnalysisTransitionError(InvalidInputError):
    code = "invalid_analysis_transition"
