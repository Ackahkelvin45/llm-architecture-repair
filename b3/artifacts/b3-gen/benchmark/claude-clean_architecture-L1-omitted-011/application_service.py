"""Application layer: use-case orchestration and business rules.

Contains the UserRegistrationService, which coordinates domain objects
and the repository port to fulfil the "register a new user" use case.
"""

import hashlib

from domain_entity import User, Email, DuplicateUserError, DomainError
from application_ports import UserRepositoryPort


class PasswordHasher:
    """Simple deterministic password hashing utility (demo only)."""

    def hash(self, raw_password: str) -> str:
        """Return a SHA-256 hash of the given plaintext password."""
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()


class RegistrationResult:
    """Data holder describing the outcome of a registration attempt."""

    def __init__(self, success: bool, user_id: str = None, error: str = None):
        self.success = success
        self.user_id = user_id
        self.error = error


class UserRegistrationService:
    """Business logic for registering new users.

    This service depends only on the abstract UserRepositoryPort, never
    on a concrete infrastructure implementation.
    """

    def __init__(self, repository: UserRepositoryPort, hasher: PasswordHasher = None):
        self._repository = repository
        self._hasher = hasher or PasswordHasher()

    def register_user(self, username: str, email_address: str, password: str) -> RegistrationResult:
        """Validate input, enforce uniqueness and persist a new User."""
        try:
            email = Email(email_address)
        except DomainError as exc:
            return RegistrationResult(success=False, error=str(exc))

        if self._repository.find_by_email(email) is not None:
            return RegistrationResult(success=False, error="Email already registered")

        if self._repository.find_by_username(username) is not None:
            return RegistrationResult(success=False, error="Username already taken")

        password_hash = self._hasher.hash(password)
        user = User.create(username=username, email=email, password_hash=password_hash)

        try:
            self._repository.save(user)
        except DuplicateUserError as exc:
            return RegistrationResult(success=False, error=str(exc))

        return RegistrationResult(success=True, user_id=user.user_id)