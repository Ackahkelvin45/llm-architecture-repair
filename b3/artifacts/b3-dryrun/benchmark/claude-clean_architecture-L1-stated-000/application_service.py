"""Application layer: use-case orchestration for user registration."""

import hashlib

from domain_entity import User, EmailAddress, InvalidEmailError, WeakPasswordError
from domain_repository import UserRepository


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register an email that is already taken."""


class RegistrationError(Exception):
    """Generic wrapper for registration failures surfaced to callers."""


class PasswordHasher:
    """Small helper that turns raw passwords into stored hash values."""

    def hash(self, raw_password: str) -> str:
        """Return a deterministic hash of the given password."""
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()


class RegistrationService:
    """Coordinates the user registration use case using domain rules."""

    def __init__(self, repository: UserRepository, hasher: PasswordHasher = None):
        self._repository = repository
        self._hasher = hasher or PasswordHasher()

    def register_user(self, username: str, raw_email: str, raw_password: str) -> User:
        """Validate input, enforce business rules, and persist a new user."""
        try:
            email = EmailAddress(raw_email)
        except InvalidEmailError as exc:
            raise RegistrationError(str(exc)) from exc

        try:
            User.validate_password_strength(raw_password)
        except WeakPasswordError as exc:
            raise RegistrationError(str(exc)) from exc

        if self._repository.exists_by_email(email):
            raise UserAlreadyExistsError(f"email '{email}' is already registered")

        password_hash = self._hasher.hash(raw_password)
        user = User.create(username=username, email=email, password_hash=password_hash)
        self._repository.save(user)
        return user