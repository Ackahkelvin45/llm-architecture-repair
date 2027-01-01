"""Application core: business logic for user registration."""

from core_domain import User, UserAlreadyExistsError, InvalidRegistrationDataError
from ports_repository import UserRepositoryPort, NotificationPort


class UserRegistrationService:
    """Coordinates user registration business rules using ports only."""

    def __init__(self, repository: UserRepositoryPort, notifier: NotificationPort):
        self._repository = repository
        self._notifier = notifier

    def register_user(self, username: str, email: str) -> User:
        """Register a new user, enforcing domain invariants."""
        if not username or not email or "@" not in email:
            raise InvalidRegistrationDataError(
                "Username and valid email are required."
            )

        if self._repository.find_by_username(username) is not None:
            raise UserAlreadyExistsError(f"User '{username}' already exists.")

        user = User(username=username, email=email)
        self._repository.save(user)
        self._notifier.send_welcome_message(email, username)
        return user