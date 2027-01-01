"""Application layer: use-case orchestration for user registration."""

import hashlib

from domain_entity import User, Email, DomainError
from domain_repository import UserRepository


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a username that already exists."""


class UserRegistrationService:
    """Business logic for registering new users in the system.

    This service coordinates domain entities and the repository port
    without knowing anything about persistence or delivery mechanisms.
    """

    def __init__(self, repository: UserRepository):
        self._repository = repository

    def register(self, username: str, email_address: str, password: str) -> User:
        """Register a new user, enforcing uniqueness and domain rules.

        Raises:
            UserAlreadyExistsError: if the username is already taken.
            DomainError: if input data violates domain invariants.
        """
        if self._repository.exists(username):
            raise UserAlreadyExistsError(f"Username already taken: {username}")

        email = Email(email_address)
        password_hash = self._hash_password(password)
        user_id = self._repository.next_identity()

        user = User(user_id=user_id, username=username, email=email, password_hash=password_hash)
        self._repository.add(user)
        return user

    @staticmethod
    def _hash_password(password: str) -> str:
        """Hash a plaintext password using SHA-256 (demo purposes only)."""
        if not password or len(password) < 6:
            raise DomainError("Password must be at least 6 characters long")
        return hashlib.sha256(password.encode("utf-8")).hexdigest()