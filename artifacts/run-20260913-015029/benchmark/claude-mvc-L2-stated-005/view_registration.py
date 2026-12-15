"""View layer: presents registration and login forms results to the client."""
from controller_auth import AuthController


class RegistrationView:
    """Handles presentation of registration and login outcomes."""

    def __init__(self, controller=None):
        self.controller = controller or AuthController()

    def submit_registration(self, username, password):
        try:
            result = self.controller.register_user(username, password)
            return f"Registration successful for {result['username']}"
        except ValueError as exc:
            return f"Registration failed: {exc}"

    def submit_login(self, username, password):
        result = self.controller.login_user(username, password)
        if result["status"] == "ok":
            return f"Login successful. Session: {result['session_id']}"
        return f"Login failed: {result['message']}"