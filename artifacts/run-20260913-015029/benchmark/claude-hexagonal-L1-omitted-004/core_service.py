"""Application core: business logic implementing the inbound ports.

The UserRegistrationService orchestrates domain objects and outbound
ports without knowing anything about concrete infrastructure.
"""

from core_domain import User, DomainError
from ports_repository import (
    UserRepositoryPort,
    NotificationPort,
    RegistrationInboundPort,
)


class UserRegistrationService(RegistrationInboundPort):
    """Core business logic for registering new users.

    This service depends only on abstract ports (UserRepositoryPort,
    NotificationPort), never on concrete adapters, keeping the core
    independent of infrastructure details.
    """

    def __init__(self, repository: UserRepositoryPort, notifier: NotificationPort):
        self._repository = repository
        self._notifier = notifier

    def register_user(self, username: str, email: str) -> User:
        """Register a new user, enforcing uniqueness of email.

        Raises DomainError if a user with the same email already exists.
        """
        existing = self._repository.find_by_email(email)
        if existing is not None:
            raise DomainError(f"A user with email '{email}' already exists")

        user = User(username=username, email=email)
        self._repository.save(user)
        self._notifier.send_welcome_message(user)
        return user

    def deactivate_user(self, user_id: str) -> User:
        """Deactivate an existing user by id."""
        user = self._repository.find_by_id(user_id)
        if user is None:
            raise DomainError(f"No user found with id '{user_id}'")
        user.deactivate()
        self._repository.save(user)
        return user