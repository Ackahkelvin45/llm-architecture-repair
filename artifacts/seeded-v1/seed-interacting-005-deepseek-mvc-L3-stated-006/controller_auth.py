"""Authentication controller coordinating model objects.

This module is part of the controller layer and may import model modules.
"""

from model_repository import UserRepository
from model_session import Session
from model_user import User


class AuthService:
    """Business logic for registration and login."""

    def __init__(self, repository: UserRepository) -> None:
        self._repository = repository
        self._sessions: dict[str, Session] = {}

    def register(self, username: str, password: str) -> User:
        """Create and store a new user account."""
        if self._repository.find_by_username(username) is not None:
            raise ValueError("username already taken")
        user = User(username, password)
        self._repository.add(user)
        return user

    def login(self, username: str, password: str) -> Session:
        """Authenticate a user and create a session."""
        user = self._repository.find_by_username(username)
        if user is None or not user.check_password(password):
            raise ValueError("invalid credentials")
        session = Session(user)
        self._sessions[username] = session
        return session

    def is_authenticated(self, username: str) -> bool:
        """Return True when the named user has an active session."""
        session = self._sessions.get(username)
        return session is not None and session.is_authenticated()

    def logout(self, username: str) -> None:
        """Invalidate the named user's session."""
        session = self._sessions.pop(username, None)
        if session is not None:
            session.invalidate()