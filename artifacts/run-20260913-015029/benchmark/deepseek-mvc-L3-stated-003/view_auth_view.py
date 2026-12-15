"""Presentation layer for the authentication feature.

properties: authenticated
"""

from controller_auth_controller import AuthController


class AuthView:
    """Renders authentication results and exposes session status.

    properties: authenticated

    This view depends only on the controller interface; it never imports
    the model layer, and it asks the controller for session state rather
    than inspecting any model object.
    """

    def __init__(self, controller: AuthController):
        """Store the controller that fulfils view requests."""
        self._controller = controller

    def render_register(self, username: str, password: str) -> str:
        """Render the outcome of a registration attempt."""
        result = self._controller.handle_register(username, password)
        return f"[register] {result['message']}"

    def render_login(self, username: str, password: str) -> str:
        """Render the outcome of a login attempt."""
        result = self._controller.handle_login(username, password)
        return f"[login] {result['message']}"

    def render_logout(self) -> str:
        """Render the outcome of a logout attempt."""
        result = self._controller.handle_logout()
        return f"[logout] {result['message']}"

    def render_session(self) -> str:
        """Render the current session state via the controller."""
        if self._controller.is_authenticated():
            return f"[session] authenticated as {self._controller.current_username()}"
        return "[session] anonymous"