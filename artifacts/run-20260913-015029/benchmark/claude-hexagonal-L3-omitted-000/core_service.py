"""Core application service module.

Contains the primary business logic of the "user registration" use case.
The service depends only on ports (abstractions), never on concrete
adapters, which keeps the core decoupled from infrastructure details.
"""

import uuid

from core_domain import User, DomainError
from ports_repository import UserRepositoryPort
from ports_notification import NotificationPort


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a user with an existing email."""


class UserRegistrationService:
    """Business service orchestrating the user registration use case.

    This service is the heart of the hexagon: it implements the business
    rules and coordinates calls to the ports, but knows nothing about how
    those ports are actually implemented (database, HTTP, console, etc.).
    """

    def __init__(self, repository: UserRepositoryPort, notifier: NotificationPort):
        self._repository = repository
        self._notifier = notifier

    def register_user(self, email: str, display_name: str) -> User:
        """Register a new user in the system.

        Args:
            email: The email address of the new user.
            display_name: The display name of the new user.

        Returns:
            The newly created User entity.

        Raises:
            DomainError: if the supplied data violates domain invariants.
            UserAlreadyExistsError: if a user with the same email exists.
        """
        existing = self._repository.find_by_email(email)
        if existing is not None:
            raise UserAlreadyExistsError(f"User with email {email} already exists.")

        user = User(user_id=str(uuid.uuid4()), email=email, display_name=display_name)
        user.validate()

        self._repository.save(user)
        self._notifier.send_welcome(user)

        return user