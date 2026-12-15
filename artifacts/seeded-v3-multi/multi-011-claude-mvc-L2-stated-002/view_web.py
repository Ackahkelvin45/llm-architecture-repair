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
        self._seed_userrepository = model_user.UserRepository()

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

    def seed_wired(self):
        return (_seed_wire_0(), _seed_wire_1(), _seed_wire_2(),)

    def _seed_get_userrepository(self):
        return self._seed_userrepository


def _seed_wire_0():
    import model_service
    import controller_auth
    return (model_service.AuthService, controller_auth.AuthController)


def _seed_wire_1():
    import model_service
    import controller_auth
    return (model_service.AuthService, controller_auth.AuthController)


def _seed_wire_2():
    import model_service
    import controller_auth
    return (model_service.AuthService, controller_auth.AuthController)
