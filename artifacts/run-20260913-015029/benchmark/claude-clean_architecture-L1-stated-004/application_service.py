"""Application layer: use-case orchestration for user registration.

Coordinates domain entities and the repository port to implement the
"register a new user" use case. Depends only on the domain layer.
"""

from domain_entity import User, Email, Password, DomainError
from domain_repository import UserRepository


class ApplicationError(Exception):
    """Base exception for application-layer failures."""


class EmailAlreadyRegisteredError(ApplicationError):
    """Raised when attempting to register an email that already exists."""


class RegistrationRequest:
    """Data-transfer object carrying raw input for a registration attempt."""

    def __init__(self, email: str, password: str):
        self.email = email
        self.password = password


class UserRegistrationService:
    """Application service holding the business logic for registering users.

    It validates input through domain value objects, enforces uniqueness
    of the email via the repository port, and persists the resulting
    ``User`` entity.
    """

    def __init__(self, repository: UserRepository):
        self._repository = repository

    def register_user(self, request: RegistrationRequest) -> User:
        """Execute the user registration use case.

        Raises ApplicationError (or a domain-level DomainError) on failure.
        """
        try:
            email = Email(request.email)
            password = Password(request.password)
        except DomainError:
            raise

        if self._repository.exists_by_email(email):
            raise EmailAlreadyRegisteredError(
                f"Email '{email}' is already registered"
            )

        user = User(email=email, password=password)
        self._repository.add(user)
        return user

    def is_email_taken(self, raw_email: str) -> bool:
        """Convenience query used by presentation layer before submission."""
        email = Email(raw_email)
        return self._repository.exists_by_email(email)