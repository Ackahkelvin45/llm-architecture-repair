"""Core application service module.

Contains the business logic that orchestrates domain entities and ports.
This is still part of the inner hexagon: it depends only on ports and
domain objects, never on concrete adapters.
"""

from core_domain import User, DuplicateUserError
from ports_user_repository import UserRepositoryPort, NotificationPort


class UserRegistrationService:
    """Business logic service for registering new users.

    Coordinates validation, persistence (via UserRepositoryPort) and
    notification (via NotificationPort), without knowing any concrete
    infrastructure details.
    """

    def __init__(self, repository: UserRepositoryPort, notifier: NotificationPort):
        self._repository = repository
        self._notifier = notifier

    def register_user(self, username: str, email: str) -> User:
        """Register a new user, enforcing uniqueness and sending a notification."""
        existing = self._repository.find_by_username(username)
        if existing is not None:
            raise DuplicateUserError(f"User '{username}' already exists")

        user = User(username=username, email=email)
        self._repository.save(user)
        self._notifier.notify_registration(user)
        return user

    def list_users(self):
        """Return all currently registered users."""
        return self._repository.list_all()