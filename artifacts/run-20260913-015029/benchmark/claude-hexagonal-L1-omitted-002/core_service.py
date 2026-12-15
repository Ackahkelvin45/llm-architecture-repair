"""Application core: business logic orchestrating domain and ports."""

from core_domain import User, UserAlreadyExistsError
from ports_repository import UserRepositoryPort, NotificationPort, UserRegistrationPort


class UserRegistrationService(UserRegistrationPort):
    """Core business service implementing the user registration use case.

    Depends only on ports (abstract interfaces), never on concrete
    adapters, keeping the hexagon's core isolated from infrastructure.
    """

    def __init__(self, repository: UserRepositoryPort, notifier: NotificationPort) -> None:
        self._repository = repository
        self._notifier = notifier

    def register_user(self, username: str, email: str) -> User:
        """Register a new user, enforcing uniqueness and validation rules."""
        existing = self._repository.find_by_username(username)
        if existing is not None:
            raise UserAlreadyExistsError(f"User '{username}' already exists.")

        user = User(username=username, email=email)
        user.validate()

        self._repository.save(user)
        self._notifier.notify_registration(user)
        return user