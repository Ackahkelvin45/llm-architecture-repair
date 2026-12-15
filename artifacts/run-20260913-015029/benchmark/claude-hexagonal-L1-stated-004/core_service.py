"""Core application service module.

Contains the central business logic for the user registration feature.
The service depends only on the domain entities (core_domain) and on
port abstractions (ports_repository, ports_notification). It must never
import concrete adapters, which keeps the core independent of any
infrastructure detail.
"""

from typing import List

from core_domain import User, UserAlreadyExistsError, DomainError
from ports_repository import UserRepositoryPort
from ports_notification import NotificationPort


class UserRegistrationService:
    """Business service responsible for registering new users.

    This class orchestrates domain validation, persistence (through a
    repository port) and notification (through a notification port),
    without knowing which concrete adapters implement those ports.
    """

    def __init__(self, repository: UserRepositoryPort, notifier: NotificationPort) -> None:
        self._repository = repository
        self._notifier = notifier

    def register_user(self, email: str, name: str) -> User:
        """Register a new user, ensuring uniqueness and notifying them.

        Raises:
            UserAlreadyExistsError: if the email is already registered.
            DomainError: if the provided data fails domain validation.
        """
        existing = self._repository.find_by_email(email)
        if existing is not None:
            raise UserAlreadyExistsError(f"User with email {email} already exists")

        user = User(email=email, name=name)  # raises DomainError on invalid input
        self._repository.save(user)
        self._notifier.send_welcome_message(user.email, user.display_name())
        return user

    def list_registered_users(self) -> List[User]:
        """Return all currently registered users."""
        return self._repository.list_all()