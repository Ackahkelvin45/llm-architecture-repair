"""Application layer: orchestrates the registration use case.

The service depends on domain abstractions (the repository interface and
the domain entity) but knows nothing about presentation or infrastructure.
"""

from application_dto import RegistrationRequest, RegistrationResult
from domain_entity import User
from domain_repository import UserRepository


class RegistrationService:
    """Business logic for registering a new user account."""

    def __init__(self, repository: UserRepository) -> None:
        self._repository = repository

    def register(self, request: RegistrationRequest) -> RegistrationResult:
        """Validate the request, create a user, and persist it."""
        email = request.email.strip().lower()

        if "@" not in email:
            return RegistrationResult(False, error="invalid email address")

        if len(request.password) < 8:
            return RegistrationResult(False, error="password too short")

        if self._repository.find_by_email(email) is not None:
            return RegistrationResult(False, error="email already registered")

        try:
            user = User.create(
                email=email,
                password=request.password,
                display_name=request.display_name,
            )
        except ValueError as exc:
            return RegistrationResult(False, error=str(exc))

        self._repository.save(user)

        return RegistrationResult(
            True,
            user_id=user.user_id,
            email=user.email,
        )