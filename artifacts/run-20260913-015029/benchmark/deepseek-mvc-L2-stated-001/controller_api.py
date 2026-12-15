"""Controller layer: a thin, view-facing facade over the auth service."""


class AuthController:
    """Exposes authentication operations to the view layer."""

    def __init__(self, service) -> None:
        self._service = service

    def register(self, email: str, password: str) -> dict:
        """Handle a registration request and return a view-safe result."""
        try:
            user = self._service.register(email, password)
        except ValueError as exc:
            return {"ok": False, "error": str(exc)}
        return {"ok": True, "user_id": user.user_id, "email": user.email}

    def login(self, email: str, password: str) -> dict:
        """Handle a login request and return a view-safe result."""
        try:
            session = self._service.login(email, password)
        except ValueError as exc:
            return {"ok": False, "error": str(exc)}
        return {"ok": True, "token": session.token}

    def logout(self) -> dict:
        """Handle a logout request."""
        self._service.logout()
        return {"ok": True}

    def is_authenticated(self) -> bool:
        """Session check used by the view instead of direct access."""
        return self._service.authenticated

    def current_user(self):
        """Return the authenticated user id, or None."""
        return self._service.current_user_id()