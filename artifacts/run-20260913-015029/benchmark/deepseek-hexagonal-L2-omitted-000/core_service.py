"""Application service: orchestrates the registration use case.

Depends only on the domain and the ports; contains no framework code.
"""
from core_domain import User
from ports_interfaces import (
    IdGeneratorPort,
    NotificationPort,
    RegistrationUseCase,
    UserRepositoryPort,
)


class RegistrationService(RegistrationUseCase):
    """Business logic for registering and renaming users."""

    def __init__(
        self,
        repository: UserRepositoryPort,
        id_generator: IdGeneratorPort,
        notifier: NotificationPort,
    ) -> None:
        self._repository = repository
        self._id_generator = id_generator
        self._notifier = notifier

    def register(self, email: str, display_name: str) -> User:
        """Register a new user, rejecting duplicates by email."""
        existing = self._repository.find_by_email(email)
        if existing is not None:
            raise ValueError(f"email already registered: {email}")

        user = User(
            user_id=self._id_generator.new_id(),
            email=email,
            display_name=display_name,
        )
        self._repository.save(user)
        self._notifier.send_welcome(user)
        return user

    def rename(self, user_id: str, new_display_name: str) -> User:
        """Rename an existing user, or raise if it does not exist."""
        user = self._repository.find_by_id(user_id)
        if user is None:
            raise LookupError(f"no user with id: {user_id}")
        user.rename(new_display_name)
        self._repository.save(user)
        return user