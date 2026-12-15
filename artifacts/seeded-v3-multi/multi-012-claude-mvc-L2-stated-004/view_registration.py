"""View layer: handles registration and login presentation.

This view has no authentication state of its own, so it may import
the controller layer directly.
"""

from controller_auth import AuthController
import model_session


class RegistrationView:
    """Renders textual responses for registration and login actions."""

    def __init__(self, controller: AuthController):
        self.controller = controller

    def render_registration(self, username: str, password: str, email: str) -> str:
        return self.controller.register(username, password, email)

    def render_login(self, username: str, password: str) -> str:
        result = self.controller.login(username, password)
        if result.startswith("Login failed"):
            return result
        return f"Login successful. Session ID: {result}"
    def _seed_use_sessionstore(self, dep: model_session.SessionStore):
        return dep
