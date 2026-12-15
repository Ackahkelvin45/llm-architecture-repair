"""Controller layer: authentication and session orchestration.

The controller coordinates models, and views reach it through this interface.
"""

from model_user import User, UserStore
from model_session import Session, SessionStore


class AuthService:
    """Business logic for registration, login and logout."""

    def __init__(self, user_store: UserStore, session_store: SessionStore) -> None:
        self.user_store = user_store
        self.session_store = session_store

    @staticmethod
    def _hash(password: str) -> str:
        """Return an opaque hash for the given password."""
        return f"hash::{password}"

    def register(self, username: str, password: str) -> User:
        """Register a new user, raising ValueError when invalid."""
        if not username or not password:
            raise ValueError("username and password are required")
        if self.user_store.find(username) is not None:
            raise ValueError("username already taken")
        user = User(username, self._hash(password))
        self.user_store.add(user)
        return user

    def login(self, username: str, password: str) -> Session:
        """Authenticate a user and open a session."""
        user = self.user_store.find(username)
        if user is None or user.password_hash != self._hash(password):
            raise ValueError("invalid credentials")
        session = Session(user)
        session.open()
        self.session_store.save(session)
        return session

    def logout(self, username: str) -> None:
        """Close and remove the session for a username."""
        session = self.session_store.get(username)
        if session is not None:
            session.close()
            self.session_store.remove(username)

    def is_authenticated(self, username: str) -> bool:
        """Return True when the username has an open session."""
        session = self.session_store.get(username)
        return bool(session and session.authenticated)


class AuthController:
    """Controller-facing façade used by the presentation layer."""

    def __init__(self, service: AuthService) -> None:
        self.service = service

    def register(self, username: str, password: str) -> str:
        """Handle a registration request and return a status message."""
        try:
            self.service.register(username, password)
        except ValueError as exc:
            return f"error: {exc}"
        return f"registered {username}"

    def login(self, username: str, password: str) -> str:
        """Handle a login request and return a status message."""
        try:
            self.service.login(username, password)
        except ValueError as exc:
            return f"error: {exc}"
        return f"welcome {username}"

    def logout(self, username: str) -> str:
        """Handle a logout request and return a status message."""
        self.service.logout(username)
        return f"goodbye {username}"

    def session_status(self, username: str) -> bool:
        """Expose session authentication state to the view layer."""
        return self.service.is_authenticated(username)