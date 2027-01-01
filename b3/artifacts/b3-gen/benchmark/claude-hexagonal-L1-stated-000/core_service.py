"""Core application service module holding the business logic for registration."""
import uuid

from core_domain import User, DuplicateUserError
from ports_repository import UserRepositoryPort
from ports_notification import NotificationPort


class RegistrationService:
    """Encapsulates the business logic required to register new users.

    Depends only on port abstractions, never on concrete adapters,
    keeping the core isolated from infrastructure concerns.
    """

    def __init__(self, repository: UserRepositoryPort, notifier: NotificationPort):
        self._repository = repository
        self._notifier = notifier

    def register_user(self, name: str, email: str) -> User:
        """Registers a new user, enforcing uniqueness and sending a welcome notice."""
        if self._repository.exists_by_email(email):
            raise DuplicateUserError(f"User with email {email} already exists")

        user_id = str(uuid.uuid4())
        user = User(user_id=user_id, name=name, email=email)

        self._repository.add(user)
        self._notifier.send_welcome(user)
        return user

    def get_user(self, user_id: str):
        """Retrieves a previously registered user by its identifier."""
        return self._repository.get_by_id(user_id)