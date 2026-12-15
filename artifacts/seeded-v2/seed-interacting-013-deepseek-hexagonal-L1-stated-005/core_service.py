"""Business logic for registering users.

This module belongs to the *core* of the hexagon. It depends only on the
abstract ports and on domain entities, never on concrete adapters.
"""

import uuid

from core_entity import RegistrationError, User
from ports_repository import (
    NotificationPort,
    PasswordHasherPort,
    RegistrationPresenterPort,
    UserRepositoryPort,
)


class RegistrationService(RegistrationPresenterPort):
    """Application service that implements the registration use case."""

    def __init__(
        self,
        repository: UserRepositoryPort,
        hasher: PasswordHasherPort,
        notifier: NotificationPort,
    ) -> None:
        self._repository = repository
        self._hasher = hasher
        self._notifier = notifier

    def register(self, email: str, password: str) -> dict:
        """Create a user, persist it, notify it, and return a summary."""
        if not password or len(password) < 8:
            raise RegistrationError("password must have at least 8 characters")
        if self._repository.find_by_email(email) is not None:
            raise RegistrationError(f"email already registered: {email}")

        user = User(
            user_id=str(uuid.uuid4()),
            email=email,
            password_hash=self._hasher.hash(password),
        )

        self._repository.save(
            {
                "user_id": user.user_id,
                "email": user.email,
                "password_hash": user.password_hash,
            }
        )
        self._notifier.send_welcome(user.email)

        return {"user_id": user.user_id, "email": user.email}

