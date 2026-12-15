"""Core service module.

Holds the business logic for user registration. This is the heart
of the hexagon: it depends only on ports (abstractions) and other
core modules, never on concrete adapters.
"""

from core_domain import User
from ports_repository import UserRepositoryPort, NotificationPort


class UserRegistrationService:
    """Coordinates the user-registration use case.

    This service enforces business rules (e.g. no duplicate emails)
    and orchestrates calls to the repository and notification ports
    without knowing anything about their concrete implementations.
    """

    def __init__(self, repository: UserRepositoryPort, notifier: NotificationPort):
        self._repository = repository
        self._notifier = notifier

    def register_user(self, email: str, raw_password: str) -> User:
        """Register a new user and notify them on success.

        Raises:
            ValueError: if the email is already registered or the
                        supplied data is invalid.
        """
        if self._repository.find_by_email(email) is not None:
            raise ValueError(f"User with email {email!r} already exists")

        password_hash = self._hash_password(raw_password)
        user = User(email=email, password_hash=password_hash)

        self._repository.save(user.email, user.password_hash)
        self._notifier.send(user.email, "Welcome! Your registration succeeded.")

        return user

    @staticmethod
    def _hash_password(raw_password: str) -> str:
        """Very small stand-in for a real hashing algorithm."""
        if not raw_password:
            raise ValueError("Password must not be empty")
        # Not cryptographically secure - purely illustrative.
        return "".join(reversed(raw_password)) + str(len(raw_password))