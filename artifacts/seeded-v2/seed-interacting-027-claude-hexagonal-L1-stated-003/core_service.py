"""Core application service module.

Contains the business logic for user registration. Depends only on the
domain entities (core) and the port abstractions, never on concrete
adapters, keeping the hexagon's core independent of infrastructure.
"""

from core_entities import User, RegistrationError
from ports_repository import UserRepositoryPort
from ports_notifier import NotificationPort


class UserRegistrationService:
    """Business logic for registering new users.

    This service orchestrates domain rules and delegates infrastructure
    concerns (persistence, notification) to injected ports, following
    the dependency inversion principle central to hexagonal architecture.
    """

    def __init__(self, repository: UserRepositoryPort, notifier: NotificationPort):
        self._repository = repository
        self._notifier = notifier

    def register_user(self, username: str, email: str) -> User:
        """Register a new user, enforcing uniqueness and notifying them.

        Raises RegistrationError if the username is already taken.
        """
        if self._repository.exists(username):
            raise RegistrationError(f"username '{username}' is already taken")

        user = User(username=username, email=email)
        self._repository.add(user)
        self._notifier.notify(
            recipient=user.email,
            message=f"Welcome, {user.username}! Your registration succeeded.",
        )
        return user

    def get_user(self, username: str):
        """Retrieve a previously registered user by username."""
        return self._repository.get(username)