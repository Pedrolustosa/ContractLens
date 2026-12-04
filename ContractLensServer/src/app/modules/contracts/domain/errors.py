from uuid import UUID

from app.shared.errors import InvalidInputError, NotFoundError, PayloadTooLargeError


class InvalidPdfError(InvalidInputError):
    code = "invalid_pdf"


class ScannedPdfError(InvalidInputError):
    code = "scanned_pdf"


class FileTooLargeError(PayloadTooLargeError):
    code = "file_too_large"


class ContractNotFoundError(NotFoundError):
    code = "contract_not_found"

    def __init__(self, contract_id: UUID) -> None:
        super().__init__(f"Contrato {contract_id} não encontrado.")
