"""Application core: orchestrates business logic for user registration.

This module depends only on the domain entities and the abstract ports,
never on concrete adapters, keeping the hexagon's core technology-agnostic.
"""

import hashlib

from core_domain import User, DomainError
from ports_repository import UserRepositoryPort, NotificationPort


class RegistrationError(Exception):
    """Raised when a registration request cannot be fulfilled."""


class UserRegistrationService:
    """Business logic for registering new users.

    This is the primary use-case service of the hexagon's core. It depends
    on port abstractions (UserRepositoryPort, NotificationPort) which are
    injected at construction time, allowing any adapter implementation to
    be swapped in without modifying this class.
    """

    def __init__(self, repository: UserRepositoryPort, notifier: NotificationPort):
        self._repository = repository
        self._notifier = notifier

    def register_user(self, username: str, email: str, raw_password: str) -> User:
        """Register a new user, enforcing business rules.

        Raises RegistrationError if the username is already taken or if
        domain validation fails.
        """
        if self._repository.exists(username):
            raise RegistrationError(f"Username '{username}' is already taken.")

        password_hash = self._hash_password(raw_password)

        try:
            user = User(username=username, email=email, password_hash=password_hash)
        except DomainError as exc:
            raise RegistrationError(str(exc)) from exc

        self._repository.add(user)
        self._notifier.notify(
            user.email,
            f"Welcome, {user.username}! Your registration was successful."
        )
        return user

    @staticmethod
    def _hash_password(raw_password: str) -> str:
        if not raw_password or len(raw_password) < 6:
            raise RegistrationError("Password must be at least 6 characters long.")
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()