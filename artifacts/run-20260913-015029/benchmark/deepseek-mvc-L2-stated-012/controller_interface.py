"""Controller layer: interface contract used by the view layer."""


class AuthControllerInterface:
    """Define the operations a view may invoke on the controller.

    properties: authenticated
    """

    def handle_register(self, username: str, password: str) -> str:
        """Register a user and return a status message."""
        raise NotImplementedError

    def handle_login(self, username: str, password: str) -> str:
        """Log a user in and return a status message."""
        raise NotImplementedError

    def handle_logout(self) -> str:
        """Log the current user out and return a status message."""
        raise NotImplementedError

    def check_session(self) -> bool:
        """Return whether the current session is authenticated."""
        raise NotImplementedError

    def session_user(self) -> str | None:
        """Return the authenticated username, if any."""
        raise NotImplementedError