"""Core application service module: orchestrates business rules.

The core is allowed to depend on ports (abstractions) but never on concrete
adapters, keeping the business logic fully decoupled from infrastructure.
"""

import uuid

from core_domain import User
from ports_repository import UserRepositoryPort, NotificationPort


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a username that is already taken."""


class InvalidRegistrationError(Exception):
    """Raised when registration input data fails basic validation rules."""


class UserRegistrationService:
    """Business service encapsulating the user-registration use case.

    It depends only on the abstract ports, never on concrete adapters,
    which allows any storage or notification technology to be swapped in
    without touching this class.
    """

    def __init__(self, repository: UserRepositoryPort, notifier: NotificationPort) -> None:
        self._repository = repository
        self._notifier = notifier

    def register_user(self, username: str, email: str) -> User:
        """Register a new user, enforcing uniqueness and notifying on success."""
        self._validate(username, email)

        existing = self._repository.find_by_username(username)
        if existing is not None:
            raise UserAlreadyExistsError(f"Username '{username}' is already taken.")

        user_id = str(uuid.uuid4())
        self._repository.save(user_id, username, email)
        self._notifier.notify(username, email)

        return User(user_id=user_id, username=username, email=email)

    @staticmethod
    def _validate(username: str, email: str) -> None:
        if not username or not username.strip():
            raise InvalidRegistrationError("Username must not be empty.")
        if not email or "@" not in email:
            raise InvalidRegistrationError("A valid email address is required.")