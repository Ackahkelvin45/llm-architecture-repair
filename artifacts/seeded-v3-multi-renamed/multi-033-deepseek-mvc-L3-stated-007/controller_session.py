"""Session-facing controller used by the view for state checks."""


class SessionController:
    """Exposes authentication state without exposing the auth internals."""

    def __init__(self, auth_controller) -> None:
        self._auth_controller = auth_controller

    def check(self, username: str) -> bool:
        """Return whether the user is currently authenticated."""
        return self._auth_controller.is_authenticated(username)

    def login(self, username: str, password: str) -> str:
        """Proxy login through the auth controller."""
        return self._auth_controller.login(username, password)

    def logout(self, username: str) -> str:
        """Proxy logout through the auth controller."""
        return self._auth_controller.logout(username)