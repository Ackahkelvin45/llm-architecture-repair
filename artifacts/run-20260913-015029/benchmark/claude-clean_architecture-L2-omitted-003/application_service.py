"""Application layer: use cases orchestrating domain entities and ports.

This module depends only on the domain layer's abstractions, never on
concrete infrastructure or presentation details.
"""

import hashlib

from domain_entity import (
    User,
    Email,
    Password,
    UserRepository,
    DuplicateUserError,
)


class RegistrationResult:
    """Simple data holder describing the outcome of a registration attempt."""

    def __init__(self, success: bool, user: User = None, error: str = None):
        self.success = success
        self.user = user
        self.error = error

    def to_dict(self) -> dict:
        if self.success:
            return {"success": True, "user": self.user.to_dict()}
        return {"success": False, "error": self.error}


class PasswordHasher:
    """Small helper responsible for turning raw passwords into stored hashes.

    Kept in the application layer since hashing strategy is an application
    concern, decoupled from the domain's validation rules.
    """

    @staticmethod
    def hash(raw_password: str) -> str:
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()


class UserRegistrationService:
    """Business/use-case logic for registering new users.

    Coordinates validation of value objects, duplicate checks via the
    repository port, and persistence, without knowing how the repository
    is actually implemented.
    """

    def __init__(self, repository: UserRepository, hasher: PasswordHasher = None):
        self._repository = repository
        self._hasher = hasher or PasswordHasher()

    def register(self, email_str: str, raw_password: str, display_name: str) -> RegistrationResult:
        """Attempt to register a new user, returning a RegistrationResult."""
        try:
            email = Email(email_str)
            password = Password(raw_password)
        except Exception as exc:
            return RegistrationResult(success=False, error=str(exc))

        existing = self._repository.find_by_email(email)
        if existing is not None:
            return RegistrationResult(
                success=False, error=DuplicateUserError(f"User with email {email} already exists").args[0]
            )

        password_hash = self._hasher.hash(password.raw())
        new_id = self._repository.next_id()
        user = User(
            user_id=new_id,
            email=email,
            password_hash=password_hash,
            display_name=display_name,
        )
        saved_user = self._repository.save(user)
        return RegistrationResult(success=True, user=saved_user)

    def rename_user(self, email_str: str, new_display_name: str) -> RegistrationResult:
        """Use case: rename an already registered user."""
        try:
            email = Email(email_str)
        except Exception as exc:
            return RegistrationResult(success=False, error=str(exc))

        user = self._repository.find_by_email(email)
        if user is None:
            return RegistrationResult(success=False, error="User not found")

        try:
            user.rename(new_display_name)
        except Exception as exc:
            return RegistrationResult(success=False, error=str(exc))

        self._repository.save(user)
        return RegistrationResult(success=True, user=user)