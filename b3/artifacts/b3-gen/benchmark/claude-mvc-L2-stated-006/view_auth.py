"""view_auth.py"""
from controller_interface import SessionCheckerInterface


class AuthView:
    """Renders responses for authentication related requests.

    Depends only on the SessionCheckerInterface abstraction, never the
    concrete controller implementation, to determine session state.

    properties: authenticated
    """

    def __init__(self, session_checker: SessionCheckerInterface):
        self.session_checker = session_checker
        self.authenticated = False
        self._session_token = None

    def render_login_result(self, result):
        if result.get("status") == "ok":
            self._session_token = result.get("token")
            self.authenticated = self.session_checker.is_authenticated(self._session_token)
            return f"Welcome, login successful. Token: {self._session_token}"
        self.authenticated = False
        return f"Login failed: {result.get('message', 'unknown error')}"

    def render_dashboard(self):
        self.authenticated = self.session_checker.is_authenticated(self._session_token)
        if not self.authenticated:
            return "Access denied. Please log in."
        username = self.session_checker.get_username(self._session_token)
        return f"Dashboard for {username}"

    def render_logout(self):
        self.authenticated = False
        self._session_token = None
        return "You have been logged out."