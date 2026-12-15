"""Controller exposing application actions to the view layer."""

from model_auth_service import AuthService


class AuthController:
    """Coordinates user-facing requests into service calls.

    The view talks only to this controller; session-state questions are
    answered here so no view module needs to import the model layer.
    """

    def __init__(self, service: AuthService):
        """Store the service used to fulfil requests."""
        self._service = service

    def handle_register(self, username: str, password: str) -> dict:
        """Process a registration request and return a result payload."""
        try:
            user = self._service.register(username, password)
            return {"ok": True, "username": user.username, "message": "Registered"}
        except ValueError as error:
            return {"ok": False, "message": str(error)}

    def handle_login(self, username: str, password: str) -> dict:
        """Process a login request and return a result payload."""
        try:
            user = self._service.login(username, password)
            return {"ok": True, "username": user.username, "message": "Logged in"}
        except ValueError as error:
            return {"ok": False, "message": str(error)}

    def handle_logout(self) -> dict:
        """Process a logout request and return a result payload."""
        self._service.logout()
        return {"ok": True, "message": "Logged out"}

    def is_authenticated(self) -> bool:
        """Report the session state for the view layer."""
        return self._service.is_authenticated()

    def current_username(self) -> str:
        """Return the active username, or an empty string when anonymous."""
        user = self._service.current_user()
        return user.username if user is not None else ""