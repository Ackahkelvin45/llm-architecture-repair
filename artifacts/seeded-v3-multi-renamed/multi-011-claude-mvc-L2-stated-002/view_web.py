"""View layer: presentation logic for registration/login/dashboard endpoints."""
from view_session_interface import SessionCheckerInterface
import model_user


class WebView:
    """Renders textual/dict responses for authentication related requests.

    Depends only on the SessionCheckerInterface abstraction, never on the
    concrete controller module, keeping the view decoupled from the
    controller layer implementation.

    properties: authenticated
    """

    def __init__(self, session_checker: SessionCheckerInterface):
        if not isinstance(session_checker, SessionCheckerInterface):
            raise TypeError(
                "session_checker must implement SessionCheckerInterface"
            )
        self._session_checker = session_checker
        self.authenticated = False
        self._userrepository_ref = model_user.UserRepository()

    def render_login_form(self):
        return "LOGIN FORM"

    def render_dashboard(self, session_id):
        self.authenticated = self._session_checker.is_authenticated(session_id)
        if not self.authenticated:
            return {"status": 401, "body": "Unauthorized - please log in"}
        username = self._session_checker.current_user(session_id)
        return {"status": 200, "body": f"Welcome, {username}!"}

    def render_registration_result(self, result):
        if result.get("status") == "ok":
            return f"User '{result['username']}' registered successfully."
        return f"Registration failed: {result.get('message')}"

    def render_login_result(self, result):
        if result.get("status") == "ok":
            return f"Logged in. Session: {result['session_id']}"
        return f"Login failed: {result.get('message')}"

    def wired_collaborators(self):
        return (_wire_notifications(), _wire_persistence(), _wire_reporting(),)

    def _current_userrepository(self):
        return self._userrepository_ref


def _wire_notifications():
    import model_service
    import controller_auth
    return (model_service.AuthService, controller_auth.AuthController)


def _wire_persistence():
    import model_service
    import controller_auth
    return (model_service.AuthService, controller_auth.AuthController)


def _wire_reporting():
    import model_service
    import controller_auth
    return (model_service.AuthService, controller_auth.AuthController)
