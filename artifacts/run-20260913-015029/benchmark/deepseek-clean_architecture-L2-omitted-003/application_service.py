"""Application layer for the user registration feature.

The service orchestrates the use case: it validates input, constructs domain
entities via domain factories, and persists through an abstract repository
port. Infrastructure is supplied by dependency injection.
"""

from dataclasses import dataclass

from domain_entity import User, UserFactory, InvalidUserError
from domain_repository import UserRepository, DuplicateUserError


@dataclass
class RegistrationRequest:
    """Data transfer object carrying raw registration input."""

    email: str
    password: str
    display_name: str


class RegistrationService:
    """Coordinates the user registration use case."""

    def __init__(self, repository: UserRepository, factory: UserFactory) -> None:
        """Inject the repository port and the domain entity factory."""
        self._repository = repository
        self._factory = factory

    def register(self, request: RegistrationRequest) -> User:
        """Create and persist a new user from a registration request."""
        if self._repository.exists(request.email):
            raise DuplicateUserError(f"Email already registered: {request.email}")

        try:
            user: User = self._factory.create(
                email=request.email,
                raw_password=request.password,
                display_name=request.display_name,
            )
        except InvalidUserError as exc:
            raise ValueError(f"Registration rejected: {exc}") from exc

        self._repository.save(user)
        return user