"""Model layer: domain entities, repository and business-logic service
for the user-registration feature.
"""

import re
from typing import Dict, Optional


class User:
    """Domain entity representing a registered user."""

    def __init__(self, user_id: int, username: str, password_hash: str, email: str):
        self.user_id = user_id
        self.username = username
        self.password_hash = password_hash
        self.email = email

    def to_dict(self) -> Dict:
        """Return a serialisable representation without sensitive data."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
        }


class UserValidationError(Exception):
    """Raised when submitted registration data fails validation rules."""


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a username that is taken."""


class UserRepository:
    """Abstract repository contract for persisting User entities."""

    def get_by_username(self, username: str) -> Optional[User]:
        raise NotImplementedError

    def add(self, user: User) -> None:
        raise NotImplementedError

    def next_id(self) -> int:
        raise NotImplementedError


class InMemoryUserRepository(UserRepository):
    """A simple in-memory implementation of UserRepository for demo/testing."""

    def __init__(self):
        self._users: Dict[str, User] = {}
        self._counter = 0

    def get_by_username(self, username: str) -> Optional[User]:
        return self._users.get(username)

    def add(self, user: User) -> None:
        self._users[user.username] = user

    def next_id(self) -> int:
        self._counter += 1
        return self._counter


class PasswordHasher:
    """Utility class responsible for turning plain passwords into hashes.

    Uses a trivial reversible-looking transform purely for demonstration;
    this is NOT cryptographically secure and must not be used in production.
    """

    SALT = "static-demo-salt"

    def hash(self, plain_password: str) -> str:
        combined = plain_password + self.SALT
        return str(abs(hash(combined)))


class UserRegistrationService:
    """Business-logic service that orchestrates user registration.

    Encapsulates validation rules, uniqueness checks, password hashing
    and persistence, keeping the controller free of domain logic.
    """

    USERNAME_RE = re.compile(r"^[a-zA-Z0-9_]{3,20}$")
    EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, repository: UserRepository, hasher: Optional[PasswordHasher] = None):
        self._repository = repository
        self._hasher = hasher or PasswordHasher()

    def register(self, username: str, password: str, email: str) -> User:
        """Validate input, enforce uniqueness and persist a new User."""
        self._validate(username, password, email)

        if self._repository.get_by_username(username) is not None:
            raise UserAlreadyExistsError(f"Username '{username}' is already taken.")

        user_id = self._repository.next_id()
        password_hash = self._hasher.hash(password)
        user = User(user_id=user_id, username=username, password_hash=password_hash, email=email)
        self._repository.add(user)
        return user

    def _validate(self, username: str, password: str, email: str) -> None:
        if not username or not self.USERNAME_RE.match(username):
            raise UserValidationError(
                "Username must be 3-20 characters long and contain only letters, digits or underscore."
            )
        if not password or len(password) < 6:
            raise UserValidationError("Password must be at least 6 characters long.")
        if not email or not self.EMAIL_RE.match(email):
            raise UserValidationError("Email address is not valid.")