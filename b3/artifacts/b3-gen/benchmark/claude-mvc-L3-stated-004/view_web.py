"""View layer: renders responses for registration and dashboard
use-cases. Views never import the model layer directly."""

from controller_interface import SessionChecker


class RegistrationView:
    """Renders registration and login outcomes using the controller
    instance supplied to it by the composition root."""

    def __init__(self, auth_controller):
        self._auth_controller = auth_controller

    def render_registration_form(self):
        return "Please provide a username and password to register."

    def handle_registration(self, username, password):
        try:
            created = self._auth_controller.register_user(username, password)
            return "User '{0}' registered successfully.".format(created)
        except ValueError as exc:
            return "Registration failed: {0}".format(exc)

    def handle_login(self, username, password):
        session_id = self._auth_controller.login(username, password)
        if session_id is None:
            return "Login failed: invalid credentials.", None
        return "Login successful.", session_id


class DashboardView:
    """Renders the authenticated dashboard page.

    properties: authenticated
    """

    def __init__(self, session_checker: SessionChecker):
        self._session_checker = session_checker

    def render(self, session_id):
        if not self._session_checker.is_authenticated(session_id):
            return "Access denied: please log in first."
        username = self._session_checker.current_username(session_id)
        return "Welcome back, {0}! This is your dashboard.".format(username)