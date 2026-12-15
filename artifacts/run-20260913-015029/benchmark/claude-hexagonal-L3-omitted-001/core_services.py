"""Core application/business logic for user registration.

The RegistrationService orchestrates the domain entity creation and
coordinates with the outbound ports (repository, notification) that
are injected at construction time. This module has no knowledge of
concrete adapter implementations, only the port abstractions.
"""

from core_entities import User, InvalidUserDataError
from ports_repository import UserRepositoryPort
from ports_notification import NotificationPort


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a duplicate user."""


class RegistrationService:
    """Business logic for registering new users.

    This service is the heart of the hexagon: it depends only on the
    ports (abstract interfaces), never on concrete adapters, which
    allows the infrastructure to be swapped freely.
    """

    def __init__(self, repository: UserRepositoryPort, notifier: NotificationPort):
        self._repository = repository
        self._notifier = notifier

    def register_user(self, username: str, email: str) -> User:
        """Register a new user, enforcing business rules.

        Raises:
            InvalidUserDataError: if the supplied data is invalid.
            UserAlreadyExistsError: if username/email already taken.
        """
        if self._repository.find_by_username(username) is not None:
            raise UserAlreadyExistsError(
                f"Username '{username}' is already registered."
            )
        if self._repository.find_by_email(email) is not None:
            raise UserAlreadyExistsError(
                f"Email '{email}' is already registered."
            )

        user = User(username=username, email=email)  # may raise InvalidUserDataError
        self._repository.save(user)
        self._notifier.notify(
            user.email, f"Welcome, {user.username}! Your registration succeeded."
        )
        return user