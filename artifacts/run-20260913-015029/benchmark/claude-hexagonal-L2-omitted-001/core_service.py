"""Application core: orchestrates business use cases via ports only.

This module has no knowledge of concrete infrastructure - it depends
exclusively on the abstract ports defined in ports_repository.py.
"""

from core_domain import User, DomainError
from ports_repository import UserRepositoryPort, NotificationPort


class RegistrationError(Exception):
    """Raised when a registration use case cannot be completed."""


class UserRegistrationService:
    """Application service implementing the user registration use case.

    Holds the core business logic and coordinates the repository and
    notification ports to fulfill the 'register a new user' workflow.
    """

    def __init__(self, repository: UserRepositoryPort, notifier: NotificationPort):
        self._repository = repository
        self._notifier = notifier

    def register_user(self, username: str, email: str) -> User:
        """Register a new user, enforcing uniqueness and domain validity."""
        if self._repository.exists(username):
            raise RegistrationError(f"Username '{username}' is already taken.")

        try:
            user = User(username=username, email=email)
        except DomainError as exc:
            raise RegistrationError(str(exc)) from exc

        self._repository.save(user)
        self._notifier.notify_registration(user)
        return user

    def get_user(self, username: str) -> User:
        """Retrieve a registered user, raising RegistrationError if absent."""
        user = self._repository.find_by_username(username)
        if user is None:
            raise RegistrationError(f"No user found with username '{username}'.")
        return user