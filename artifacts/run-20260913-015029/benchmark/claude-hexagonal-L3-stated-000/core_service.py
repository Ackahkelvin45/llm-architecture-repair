"""Core application service module.

Holds the business logic for user registration. Depends on the core
domain module and on the ports module for the notification interface,
but never imports adapters.
"""

from core_domain import User, UserAlreadyExistsError, UserRepositoryInterface
from ports_registration import NotificationPort


class UserRegistrationService:
    """Business logic for registering new users.

    Coordinates the repository (core interface) and the notification
    port to fulfill the registration use case.

    properties: service
    """

    def __init__(self, repository: UserRepositoryInterface, notifier: NotificationPort):
        self._repository = repository
        self._notifier = notifier

    def register_user(self, name: str, email: str) -> User:
        """Register a new user, ensuring email uniqueness, and notify them."""
        if self._repository.exists(email):
            raise UserAlreadyExistsError(f"User with email {email} already exists")

        user = User(name=name, email=email)
        self._repository.add(user)
        self._notifier.notify(email, f"Welcome, {name}! Your registration is complete.")
        return user