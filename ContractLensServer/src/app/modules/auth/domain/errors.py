from uuid import UUID

from app.shared.errors import ConflictError, NotFoundError, UnauthorizedError


class EmailAlreadyRegisteredError(ConflictError):
    code = "email_already_registered"

    def __init__(self, email: str) -> None:
        super().__init__("This email is already registered.", details={"email": email})


class InvalidCredentialsError(UnauthorizedError):
    code = "invalid_credentials"

    def __init__(self) -> None:
        super().__init__("E-mail ou senha inválidos")


class InvalidTokenError(UnauthorizedError):
    code = "invalid_token"

    def __init__(self) -> None:
        super().__init__("Invalid or expired access token.")


class UserNotFoundError(NotFoundError):
    code = "user_not_found"

    def __init__(self, user_id: UUID) -> None:
        super().__init__(f"User {user_id} was not found.")
