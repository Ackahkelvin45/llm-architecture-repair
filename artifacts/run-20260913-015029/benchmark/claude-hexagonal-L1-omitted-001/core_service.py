"""Core application layer: orchestrates business logic using ports only.

This module has no knowledge of concrete infrastructure; it depends purely
on the abstract ports, allowing adapters to be swapped freely.
"""

from core_domain import User, InvalidUserDataError
from ports_repository import UserRepositoryPort, NotificationPort


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a username that already exists."""


class UserRegistrationService:
    """Business logic (use case) for registering new users.

    This service is the heart of the hexagon: it depends only on the
    UserRepositoryPort and NotificationPort abstractions, never on concrete
    adapter implementations.
    """

    def __init__(self, repository: UserRepositoryPort, notifier: NotificationPort):
        self._repository = repository
        self._notifier = notifier

    def register_user(self, username: str, email: str) -> User:
        """Register a new user, enforcing uniqueness and domain validity."""
        existing = self._repository.find_by_username(username)
        if existing is not None:
            raise UserAlreadyExistsError(f"User '{username}' already exists.")

        try:
            user = User(username=username, email=email)
        except InvalidUserDataError:
            raise

        self._repository.save(user)
        self._notifier.notify_registration(user)
        return user