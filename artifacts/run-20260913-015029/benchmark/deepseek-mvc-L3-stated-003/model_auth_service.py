"""Business logic for registering and authenticating users."""

import hashlib

from model_repository import UserRepository
from model_user import User


class AuthService:
    """Handles registration, login and logout of users.

    Encapsulates credential hashing and session transitions so that
    controllers and views never manipulate the model directly.
    """

    def __init__(self, repository: UserRepository):
        """Store the repository used for user persistence."""
        self._repository = repository
        self._current_user: User = None

    def _hash(self, password: str) -> str:
        """Derive a deterministic hash from a plaintext password."""
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def register(self, username: str, password: str) -> User:
        """Register a new user, raising when the username is taken."""
        if self._repository.exists(username):
            raise ValueError(f"Username '{username}' is already registered")
        user = User(username=username, password_hash=self._hash(password))
        self._repository.add(user)
        return user

    def login(self, username: str, password: str) -> User:
        """Authenticate a user and mark the session as authenticated."""
        user = self._repository.get(username)
        if user is None or not user.verify_password(self._hash(password)):
            raise ValueError("Invalid username or password")
        user.mark_authenticated()
        self._current_user = user
        return user

    def logout(self) -> None:
        """End the current session, if any."""
        if self._current_user is not None:
            self._current_user.mark_logged_out()
            self._current_user = None

    def current_user(self) -> User:
        """Return the user bound to the active session, or None."""
        return self._current_user

    def is_authenticated(self) -> bool:
        """Report whether an authenticated session exists."""
        return self._current_user is not None and self._current_user.is_authenticated()