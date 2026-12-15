"""Controller layer: coordinates the model to handle authentication."""

from model_user import UserRepository, User
from model_password import PasswordHasher


class AuthenticationService:
    """Business logic for registration and login.

    properties: authenticated
    """

    def __init__(self, repository: UserRepository, hasher: PasswordHasher):
        self._repository = repository
        self._hasher = hasher
        self._current_user: User | None = None

    def register(self, username: str, password: str) -> User:
        """Register a new user, raising if the username is taken."""
        if not username:
            raise ValueError("username is required")
        if len(password) < 6:
            raise ValueError("password must be at least 6 characters")
        if self._repository.get_by_username(username) is not None:
            raise ValueError("username already exists")
        password_hash = self._hasher.hash(password)
        return self._repository.add(username, password_hash)

    def login(self, username: str, password: str) -> bool:
        """Authenticate a user and mark the session as authenticated."""
        user = self._repository.get_by_username(username)
        if user is None:
            return False
        if not self._hasher.matches(password, user.password_hash):
            return False
        user.mark_authenticated()
        self._current_user = user
        return True

    def logout(self) -> None:
        """End the current authenticated session."""
        if self._current_user is not None:
            self._current_user.mark_logged_out()
        self._current_user = None

    def is_authenticated(self) -> bool:
        """Report whether a user is currently authenticated."""
        return self._current_user is not None and self._current_user.authenticated

    def current_username(self) -> str | None:
        """Return the username of the authenticated user, if any."""
        return self._current_user.username if self._current_user else None


class AuthenticationController:
    """Thin controller exposing authentication operations to the view.

    properties: authenticated
    """

    def __init__(self, service: AuthenticationService):
        self._service = service

    def handle_register(self, username: str, password: str) -> str:
        """Handle a registration request and return a status message."""
        try:
            user = self._service.register(username, password)
        except ValueError as exc:
            return f"error: {exc}"
        return f"registered: {user.username}"

    def handle_login(self, username: str, password: str) -> str:
        """Handle a login request and return a status message."""
        if self._service.login(username, password):
            return f"welcome: {username}"
        return "error: invalid credentials"

    def handle_logout(self) -> str:
        """Handle a logout request and return a status message."""
        self._service.logout()
        return "logged out"

    def check_session(self) -> bool:
        """Return whether the current session is authenticated."""
        return self._service.is_authenticated()

    def session_user(self) -> str | None:
        """Return the authenticated username for the view to display."""
        return self._service.current_username()