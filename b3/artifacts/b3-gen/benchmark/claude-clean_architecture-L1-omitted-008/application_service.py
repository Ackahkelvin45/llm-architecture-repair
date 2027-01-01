"""Application layer: use-case orchestration.

Contains the business logic that coordinates domain entities and ports
to fulfil a specific application use case: user registration. This layer
depends on the domain layer (entities, repository interface) but knows
nothing about concrete infrastructure or presentation details.
"""

import hashlib

from domain_entity import User, UserAlreadyExistsError, InvalidUserDataError
from domain_repository import UserRepository


class PasswordHasher:
    """Encapsulates the (simplified) password hashing strategy."""

    @staticmethod
    def hash(raw_password: str) -> str:
        """Return a deterministic hash of the raw password."""
        if not raw_password or len(raw_password) < 6:
            raise InvalidUserDataError("Password must be at least 6 characters long")
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()


class UserRegistrationService:
    """Business logic for registering new users.

    This is the central use-case class of the application layer. It
    validates uniqueness, delegates hashing, builds the domain entity and
    persists it through the repository port.
    """

    def __init__(self, user_repository: UserRepository, hasher: PasswordHasher = None):
        self._repository = user_repository
        self._hasher = hasher or PasswordHasher()

    def register_user(self, username: str, email: str, raw_password: str) -> User:
        """Register a new user, enforcing business rules.

        Raises UserAlreadyExistsError or InvalidUserDataError on failure.
        """
        if self._repository.exists_by_username(username):
            raise UserAlreadyExistsError(f"Username '{username}' is already taken")

        password_hash = self._hasher.hash(raw_password)
        user = User.create_new(username=username, email_address=email, password_hash=password_hash)

        self._repository.add(user)
        return user