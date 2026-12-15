"""Business logic layer for user registration.

This module MUST NOT import controller or view modules.
It coordinates entities and repositories to enforce business rules.
"""

import hashlib

from model_entity import User
from model_repository import UserRepository


class RegistrationError(Exception):
    """Raised when a registration attempt violates a business rule."""


class UserRegistrationService:
    """Holds the business logic for registering new users.

    Responsible for validating uniqueness, hashing passwords, and
    persisting new User entities through the repository.
    """

    def __init__(self, repository: UserRepository):
        self._repository = repository

    def _hash_password(self, raw_password: str) -> str:
        """Return a simple SHA-256 hash of the raw password (demo purposes)."""
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()

    def register_user(self, username: str, email: str, raw_password: str) -> User:
        """Register a new user, enforcing uniqueness and basic validation.

        Raises RegistrationError on any business rule violation.
        """
        if self._repository.exists(username):
            raise RegistrationError(f"Username '{username}' is already taken")

        if len(raw_password) < 6:
            raise RegistrationError("Password must be at least 6 characters long")

        password_hash = self._hash_password(raw_password)

        try:
            user = User(username=username, email=email, password_hash=password_hash)
        except ValueError as exc:
            raise RegistrationError(str(exc)) from exc

        self._repository.save(user)
        return user

    def list_registered_usernames(self):
        """Return a list of usernames currently registered."""
        return [u.username for u in self._repository.all_users()]