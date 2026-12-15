"""Core application service module.

Contains the business logic orchestrating user registration. It
depends only on the ports (abstractions), never on concrete adapters,
which is the essence of the Hexagonal (Ports & Adapters) Architecture.
"""

from core_domain import User, UserAlreadyExistsError
from ports_interfaces import UserRepositoryPort, NotificationPort, PasswordHasherPort


class UserRegistrationService:
    """Business logic for registering new users.

    This service is wired with concrete adapters at the composition
    root but interacts with them only through their port interfaces.
    """

    def __init__(
        self,
        repository: UserRepositoryPort,
        notifier: NotificationPort,
        hasher: PasswordHasherPort,
    ):
        self._repository = repository
        self._notifier = notifier
        self._hasher = hasher

    def register_user(self, username: str, email: str, plain_password: str) -> User:
        """Register a new user, enforcing uniqueness and notifying them."""
        existing = self._repository.find_by_username(username)
        if existing is not None:
            raise UserAlreadyExistsError(f"User '{username}' already exists")

        password_hash = self._hasher.hash_password(plain_password)
        user = User(username=username, email=email, password_hash=password_hash)

        self._repository.save(user)
        self._notifier.send_welcome_message(user)

        return user