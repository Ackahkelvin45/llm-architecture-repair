"""Application service implementing the user registration use cases."""

from core_models import Email, User
from ports_repositories import NotificationPort, UserRepositoryPort
from ports_use_cases import RegisterUserUseCasePort


class UserRegistrationService(RegisterUserUseCasePort):
    """Application service that holds the user registration business logic.

    It orchestrates domain entities and outbound ports, remaining fully
    ignorant of the concrete technologies chosen for persistence or
    notifications.
    """

    def __init__(
        self,
        repository: UserRepositoryPort,
        notifier: NotificationPort,
    ) -> None:
        self._repository = repository
        self._notifier = notifier

    def register(self, name: str, email: str) -> User:
        """Validate input, enforce uniqueness, persist and welcome the user."""
        if not name or not name.strip():
            raise ValueError("Name must not be blank")

        address = Email(email)

        existing = self._repository.find_by_email(address)
        if existing is not None:
            raise ValueError(f"Email already registered: {address}")

        user = User(user_id=None, name=name.strip(), email=address)
        saved = self._repository.save(user)
        self._notifier.send_welcome(saved)
        return saved