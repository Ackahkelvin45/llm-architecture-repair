"""Core application service module.

Contains the central business logic for user registration. It depends
only on the domain (core_domain) and the abstract ports, never on
concrete adapters, in accordance with hexagonal architecture rules.
"""

from core_domain import User, DomainError
from ports_repository import UserRepositoryPort
from ports_notification import NotificationPort


class UserRegistrationService:
    """Business service that orchestrates the user registration use case.

    It depends on abstract ports (UserRepositoryPort, NotificationPort)
    that are injected at construction time, allowing any compliant
    adapter to be plugged in without changing this class.
    """

    def __init__(self, repository: UserRepositoryPort, notifier: NotificationPort):
        self._repository = repository
        self._notifier = notifier

    def register_user(self, username: str, email: str, raw_password: str) -> User:
        """Register a new user, enforcing core business rules.

        Raises DomainError if the username is already taken.
        """
        if not username or not email or not raw_password:
            raise DomainError("username, email and password are required")

        existing = self._repository.find_by_username(username)
        if existing is not None:
            raise DomainError(f"username '{username}' is already taken")

        password_hash = User.hash_password(raw_password)
        new_user = User(username=username, email=email, password_hash=password_hash)

        self._repository.save(new_user)
        self._notifier.send_welcome_message(new_user)

        return new_user

    def authenticate(self, username: str, raw_password: str) -> bool:
        """Verify credentials for an existing user."""
        user = self._repository.find_by_username(username)
        if user is None:
            return False
        return user.verify_password(raw_password)