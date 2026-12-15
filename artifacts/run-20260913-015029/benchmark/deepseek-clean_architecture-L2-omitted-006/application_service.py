"""Application layer: use cases orchestrating domain + ports.

Contains the business workflow for registering a user. It depends only on
the domain entities and the repository port — never on concrete storage.
"""

from domain_entity import RegistrationResult, User
from domain_errors import DuplicateEmailError, InvalidEmailError
from application_repository import UserRepository


class RegistrationService:
    """Business logic for registering new users."""

    def __init__(self, repository: UserRepository) -> None:
        self._repository = repository

    def _validate_email(self, email: str) -> None:
        """Enforce domain rule: email must contain a single '@' with text on both sides."""
        if not email or "@" not in email:
            raise InvalidEmailError(f"'{email}' is not a valid email address")
        local, _, domain = email.partition("@")
        if not local or not domain or "." not in domain:
            raise InvalidEmailError(f"'{email}' is not a valid email address")

    def register(self, email: str, display_name: str) -> RegistrationResult:
        """Register a user, returning a RegistrationResult describing the outcome."""
        email = (email or "").strip().lower()
        display_name = (display_name or "").strip()

        try:
            self._validate_email(email)
            if not display_name:
                raise InvalidEmailError("display name must not be empty")

            if self._repository.find_by_email(email) is not None:
                raise DuplicateEmailError(f"'{email}' is already registered")

            user = User(self._repository.next_id(), email, display_name)
            saved = self._repository.save(user)
            return RegistrationResult(ok=True, user=saved)
        except (InvalidEmailError, DuplicateEmailError) as exc:
            return RegistrationResult(ok=False, error=str(exc))