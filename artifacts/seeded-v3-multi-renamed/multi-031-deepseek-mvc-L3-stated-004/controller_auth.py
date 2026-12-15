"""Controller exposing authentication operations to the view layer."""

from model_service import AuthService
from model_session import Session


class AuthController:
    """Translates view requests into service calls."""

    def __init__(self, service: AuthService) -> None:
        self._service = service

    def register(self, username: str, password: str) -> bool:
        """Register a user, returning success status."""
        if not username or not password:
            return False
        self._service.register(username, password)
        return True

    def login(self, username: str, password: str) -> str | None:
        """Log a user in and return the session token or None."""
        session: Session | None = self._service.login(username, password)
        if session is None:
            return None
        return session.token

    def logout(self, token: str) -> bool:
        """Log out the session identified by token."""
        return self._service.logout(token)

    def check_session(self, token: str) -> bool:
        """Return whether the token is an active authenticated session."""
        return self._service.is_authenticated(token)