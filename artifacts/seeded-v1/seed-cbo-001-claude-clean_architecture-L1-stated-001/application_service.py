"""Application layer: use-case orchestration for user registration.

Depends only on the domain layer. Contains the business logic that
coordinates domain entities and the repository interface to fulfil
the "register a user" use case.
"""

import hashlib

from domain_entity import User, UserRepository, UserAlreadyExistsError, InvalidUserDataError


class UserRegistrationService:
    """Coordinates the user registration use case.

    This service holds the core business logic: validating input,
    hashing passwords, checking for duplicates, and persisting new
    users through the injected repository.
    """

    def __init__(self, user_repository: UserRepository):
        self._user_repository = user_repository

    def register_user(self, name: str, email: str, raw_password: str) -> User:
        """Register a new user and return the created domain entity.

        Raises UserAlreadyExistsError or InvalidUserDataError on failure.
        """
        if not raw_password or len(raw_password) < 6:
            raise InvalidUserDataError("Password must be at least 6 characters long.")

        normalized_email = email.strip().lower() if email else ""
        existing = self._user_repository.get_user_by_email(normalized_email)
        if existing is not None:
            raise UserAlreadyExistsError(f"Email already registered: {normalized_email}")

        password_hash = self._hash_password(raw_password)
        user = User(name=name, email=normalized_email, password_hash=password_hash)
        self._user_repository.add_user(user)
        return user

    @staticmethod
    def _hash_password(raw_password: str) -> str:
        """Hash a raw password using SHA-256 (stdlib only)."""
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()