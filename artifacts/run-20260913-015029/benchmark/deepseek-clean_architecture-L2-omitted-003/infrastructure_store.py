"""Infrastructure layer: inbound/outbound adapters and composition root.

Implements the domain repository port with an in-memory store and wires the
whole application together.
"""

from typing import Dict

from domain_entity import User, UserFactory
from domain_repository import UserRepository, DuplicateUserError
from application_service import RegistrationService


class InMemoryUserRepository(UserRepository):
    """In-memory implementation of the UserRepository port."""

    def __init__(self) -> None:
        """Initialise an empty user store keyed by normalised email."""
        self._users: Dict[str, User] = {}

    def save(self, user: User) -> None:
        """Store the user, raising if the email is already present."""
        if user.email in self._users:
            raise DuplicateUserError(f"Email already stored: {user.email}")
        self._users[user.email] = user

    def exists(self, email: str) -> bool:
        """Check whether a user with the normalised email exists."""
        return email.strip().lower() in self._users


class SequentialIdGenerator:
    """Simple deterministic identifier generator for the demo."""

    def __init__(self) -> None:
        """Start the counter at zero."""
        self._counter = 0

    def __call__(self) -> str:
        """Return the next sequential identifier."""
        self._counter += 1
        return f"user-{self._counter:04d}"


def build_registration_service() -> RegistrationService:
    """Composition root: assemble the use case with its dependencies."""
    repository = InMemoryUserRepository()
    factory = UserFactory(id_generator=SequentialIdGenerator())
    return RegistrationService(repository=repository, factory=factory)