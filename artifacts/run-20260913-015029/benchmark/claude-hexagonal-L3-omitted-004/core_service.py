"""Core application layer: business logic orchestrating domain and ports."""

import uuid

from core_domain import User, Email, DomainError
from ports_repository import UserRepositoryPort, NotificationPort


class RegistrationError(Exception):
    """Raised when a user registration request cannot be completed."""


class RegistrationService:
    """Business logic service for registering new users.

    This service is the heart of the hexagon: it depends only on the
    abstract ports (`UserRepositoryPort`, `NotificationPort`), not on any
    concrete infrastructure. Adapters are injected via the constructor,
    allowing the same logic to run against in-memory, database, or any
    other implementation of the ports.
    """

    def __init__(self, repository: UserRepositoryPort, notifier: NotificationPort):
        self._repository = repository
        self._notifier = notifier

    def register_user(self, username: str, email: str) -> User:
        """Register a new user, enforcing uniqueness and validity rules."""
        if not username or not username.strip():
            raise RegistrationError("Username must not be empty.")

        if self._repository.find_by_username(username) is not None:
            raise RegistrationError(f"Username '{username}' is already taken.")

        if self._repository.find_by_email(email) is not None:
            raise RegistrationError(f"Email '{email}' is already registered.")

        try:
            validated_email = Email(email)
        except DomainError as exc:
            raise RegistrationError(str(exc)) from exc

        user = User(
            user_id=str(uuid.uuid4()),
            username=username.strip(),
            email=validated_email,
        )

        self._repository.save(user)
        self._notifier.send_welcome_message(user)
        return user

    def deactivate_user(self, username: str) -> User:
        """Deactivate an existing user's account."""
        user = self._repository.find_by_username(username)
        if user is None:
            raise RegistrationError(f"User '{username}' not found.")
        user.deactivate()
        self._repository.save(user)
        return user