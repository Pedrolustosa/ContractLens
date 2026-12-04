"""Erros de domínio tipados. O mapeamento para HTTP fica em `shared/http.py`."""


class DomainError(Exception):
    code = "domain_error"

    def __init__(self, message: str, *, details: dict[str, object] | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details: dict[str, object] = details or {}


class NotFoundError(DomainError):
    code = "not_found"


class InvalidInputError(DomainError):
    code = "invalid_input"


class ConflictError(DomainError):
    code = "conflict"


class PayloadTooLargeError(DomainError):
    code = "payload_too_large"


class ExternalServiceError(DomainError):
    """Falha em serviço externo (LLM, fila, storage)."""

    code = "external_service_error"
