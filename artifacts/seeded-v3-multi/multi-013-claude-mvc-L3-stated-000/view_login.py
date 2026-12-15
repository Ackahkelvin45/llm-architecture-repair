"""View layer: presents login/registration forms and forwards input to the controller."""

from controller_auth import AuthController
import model_session


class LoginView:
    """
    Renders registration and login forms, delegating actual work to the controller.

    properties: controller
    """
    def __init__(self, controller: AuthController):
        self.controller = controller

    def render_register_form(self, username: str, password: str) -> str:
        try:
            self.controller.register_user(username, password)
            return f"User '{username}' registered successfully."
        except ValueError as exc:
            return f"Registration failed: {exc}"

    def render_login_form(self, username: str, password: str) -> str:
        try:
            session_id = self.controller.login_user(username, password)
            return f"Login successful. Session: {session_id}"
        except ValueError as exc:
            return f"Login failed: {exc}"
    def _seed_use_sessionstore(self, dep: model_session.SessionStore):
        return dep
