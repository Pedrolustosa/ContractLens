"""Mapeamento único de erros de domínio para HTTP."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.shared.errors import (
    ConflictError,
    DomainError,
    ExternalServiceError,
    InvalidInputError,
    NotFoundError,
    PayloadTooLargeError,
)

_STATUS_BY_ERROR: tuple[tuple[type[DomainError], int], ...] = (
    (NotFoundError, 404),
    (InvalidInputError, 422),
    (ConflictError, 409),
    (PayloadTooLargeError, 413),
    (ExternalServiceError, 502),
)


def status_for(error: DomainError) -> int:
    for error_type, status in _STATUS_BY_ERROR:
        if isinstance(error, error_type):
            return status
    return 400


async def _handle_domain_error(_: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, DomainError)
    return JSONResponse(
        status_code=status_for(exc),
        content={"error": {"code": exc.code, "message": exc.message, "details": exc.details}},
    )


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(DomainError, _handle_domain_error)
