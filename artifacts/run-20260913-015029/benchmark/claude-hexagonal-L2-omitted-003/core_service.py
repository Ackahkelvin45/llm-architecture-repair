"""Core application service module.

Contains the business logic for the user registration use case. It
depends only on ports (abstractions), never on concrete adapters,
which is the essence of hexagonal architecture.
"""

from core_domain import User, DuplicateUserError
from ports_registration import (
    UserRegistrationPort,
    UserRepositoryPort,
    NotificationPort,
)


class UserRegistrationService(UserRegistrationPort):
    """Implements the user registration use case.

    This service is the primary holder of business rules for this
    feature: it validates uniqueness, builds the domain entity,
    persists it through the repository port and notifies through the
    notification port.
    """

    def __init__(self, repository: UserRepositoryPort, notifier: NotificationPort):
        self._repository = repository
        self._notifier = notifier

    def register_user(self, username: str, email: str) -> User:
        """Register a new user, enforcing uniqueness by email."""
        existing = self._repository.find_by_email(email)
        if existing is not None:
            raise DuplicateUserError(f"user with email {email!r} already exists")

        user = User(username=username, email=email)
        self._repository.save(user)
        self._notifier.notify_registration(user)
        return user