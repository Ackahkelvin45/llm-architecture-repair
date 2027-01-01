"""Business logic for the user registration feature (model layer).

Holds the central Service class that orchestrates validation, entity
creation, and persistence. Must not import controller or view modules.
"""

from model_user import User, UserValidationError
from model_repository import UserRepository


class UserRegistrationService:
    """Encapsulates the business rules for registering a new user.

    This is the core 'Service' class required by the architecture: all
    validation and orchestration logic for registration lives here,
    independent of how requests arrive (controller) or how results are
    displayed (view).
    """

    MIN_PASSWORD_LENGTH = 8

    def __init__(self, repository: UserRepository):
        self._repository = repository

    def register_user(self, username: str, email: str, password: str) -> User:
        """Validate input, create a User entity, persist and return it."""
        self._validate_username(username)
        self._validate_email(email)
        self._validate_password(password)

        if self._repository.exists(username):
            raise UserValidationError(
                f"Username '{username}' is already registered."
            )

        password_hash = self._hash_password(password)
        user = User(username=username, email=email, password_hash=password_hash)
        self._repository.add(user)
        return user

    def _validate_username(self, username: str) -> None:
        if not username or not username.strip():
            raise UserValidationError("Username must not be empty.")
        if len(username) < 3:
            raise UserValidationError("Username must be at least 3 characters.")

    def _validate_email(self, email: str) -> None:
        if not email or "@" not in email or "." not in email.split("@")[-1]:
            raise UserValidationError("A valid email address is required.")

    def _validate_password(self, password: str) -> None:
        if not password or len(password) < self.MIN_PASSWORD_LENGTH:
            raise UserValidationError(
                f"Password must be at least {self.MIN_PASSWORD_LENGTH} characters."
            )

    def _hash_password(self, password: str) -> str:
        """A deliberately simple, dependency-free 'hash' for demonstration."""
        digest = 0
        for char in password:
            digest = (digest * 31 + ord(char)) % (10 ** 12)
        return f"hash${digest}"