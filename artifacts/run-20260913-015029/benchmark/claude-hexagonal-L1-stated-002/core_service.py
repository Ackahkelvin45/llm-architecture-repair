"""Core application service module.

Holds the business logic orchestrating user registration. The service
depends only on ports (abstract interfaces), never on concrete adapters,
so it remains fully testable and decoupled from infrastructure details.
"""

from core_domain import User, DomainError
from ports_repository import UserRepositoryPort, NotificationPort


class UserRegistrationService:
    """Coordinates the use case of registering a new user.

    This class contains the core business rules: uniqueness validation,
    entity creation, persistence delegation, and notification delegation.
    It depends on port interfaces injected at construction time, following
    the dependency-inversion principle central to hexagonal architecture.
    """

    def __init__(self, repository: UserRepositoryPort, notifier: NotificationPort = None):
        self._repository = repository
        self._notifier = notifier

    def register_user(self, username: str, email: str, password: str) -> User:
        """Registers a new user after validating business constraints."""
        if self._repository.find_by_username(username) is not None:
            raise DomainError(f"username '{username}' is already taken")

        if self._repository.exists_by_email(email):
            raise DomainError(f"email '{email}' is already registered")

        user = User(username=username, email=email, password=password)
        self._repository.save(user)

        if self._notifier is not None:
            self._notifier.notify_registration(user)

        return user

    def authenticate(self, username: str, password: str) -> bool:
        """Validates credentials for an existing user."""
        user = self._repository.find_by_username(username)
        if user is None:
            return False
        return user.check_password(password)