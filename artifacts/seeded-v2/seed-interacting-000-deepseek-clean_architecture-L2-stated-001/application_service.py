"""
Application services orchestrating the user registration use case.
"""

import uuid

from application_port import (
    PasswordHasher,
    RegistrationNotifier,
    UserRepository,
)
from domain_entity import User, UserAlreadyExistsError


class UserRegistrationService:
    """
    Coordinates registration: uniqueness check, hashing, persistence
    and a follow-up notification.

    properties: transactional
    """

    def __init__(
        self,
        user_repository: UserRepository,
        password_hasher: PasswordHasher,
        notifier: RegistrationNotifier,
    ) -> None:
        self._user_repository = user_repository
        self._password_hasher = password_hasher
        self._notifier = notifier

    def register(self, email: str, plain_password: str) -> User:
        """Register a new user and return the persisted entity."""
        if self._user_repository.find_by_email(email) is not None:
            raise UserAlreadyExistsError(email)

        user = User(
            user_id=str(uuid.uuid4()),
            email=email,
            password_hash=self._password_hasher.hash(plain_password),
        )
        self._user_repository.add(user)
        self._notifier.send_welcome(user.email)
        return user