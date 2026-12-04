import re
from dataclasses import dataclass

from app.shared.errors import InvalidInputError

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_HAS_LETTER = re.compile(r"[A-Za-z]")
_HAS_DIGIT = re.compile(r"\d")


class InvalidEmailError(InvalidInputError):
    code = "invalid_email"

    def __init__(self) -> None:
        super().__init__("Enter a valid email address.")


class InvalidPasswordError(InvalidInputError):
    code = "invalid_password"

    def __init__(self, message: str) -> None:
        super().__init__(message)


@dataclass(frozen=True, slots=True)
class Email:
    value: str

    def __post_init__(self) -> None:
        normalized = self.value.strip().lower()
        if not normalized or not _EMAIL_RE.match(normalized):
            raise InvalidEmailError()
        object.__setattr__(self, "value", normalized)


@dataclass(frozen=True, slots=True)
class PlainPassword:
    value: str

    def __post_init__(self) -> None:
        if len(self.value) < 8:
            raise InvalidPasswordError("Password must be at least 8 characters.")
        if not _HAS_LETTER.search(self.value) or not _HAS_DIGIT.search(self.value):
            raise InvalidPasswordError("Password must include at least one letter and one number.")
