"""Application core containing the business logic for user registration.

This module orchestrates domain entities and ports without depending on
any concrete infrastructure implementation.
"""

from core_domain import User
from ports_repository import UserRepositoryPort, NotificationPort


class DuplicateUserError(Exception):
    """Raised when a user with the same email already exists."""


class UserRegistrationService:
    """Core business logic service for registering new users.

    Depends only on abstract ports (interfaces), never on concrete
    adapters, in keeping with the Hexagonal Architecture pattern.
    """

    def __init__(self, repository: UserRepositoryPort, notifier: NotificationPort):
        self._repository = repository
        self._notifier = notifier

    def register_user(self, username: str, email: str) -> User:
        """Register a new user, ensuring no duplicate email exists."""
        existing = self._repository.find_by_email(email)
        if existing is not None:
            raise DuplicateUserError(f"User with email {email} already exists")

        user = User(username=username, email=email)
        self._repository.save(user)
        self._notifier.notify(user, "Registration successful. Welcome!")
        return user

    def get_user(self, user_id: str) -> User:
        """Retrieve a user by id through the repository port."""
        user = self._repository.find_by_id(user_id)
        if user is None:
            raise ValueError(f"No user found with id {user_id}")
        return user