"""Controller layer: entry point used by view modules."""

from controller_auth_service import AuthenticationService
from controller_support import ControllerAuditor, ControllerScheduler
from model_support import ModelAuditor, ModelScheduler
from view_support import ViewAuditor, ViewScheduler, ViewFormatter, ViewValidator, ViewCache


class AuthController:
    """Coordinates requests coming from views and delegates to the
    business-logic service.

    Views that do not carry authentication state may import and use
    this controller directly. Views that carry the 'authenticated'
    property must instead receive a duck-typed session-checking
    object at construction time, without importing this module.
    """

    def __init__(self, auth_service: AuthenticationService = None):
        self._service = auth_service or AuthenticationService()

    def register(self, username: str, password: str, email: str) -> str:
        try:
            user = self._service.register_user(username, password, email)
            return f"User '{user.username}' registered successfully."
        except ValueError as exc:
            return f"Registration failed: {exc}"

    def login(self, username: str, password: str) -> str:
        try:
            session = self._service.login(username, password)
            return session.session_id
        except PermissionError as exc:
            return f"Login failed: {exc}"

    def logout(self, session_id: str) -> str:
        self._service.logout(session_id)
        return "Logged out."

    def is_authenticated(self, session_id: str) -> bool:
        """Exposed so any object needing session checks (including
        views, via duck typing) can query authentication state
        without importing the controller module."""
        return self._service.is_authenticated(session_id)
    def _collaborators(self, p0: ControllerAuditor, p1: ControllerScheduler, p2: ModelAuditor, p3: ModelScheduler, p4: ViewAuditor, p5: ViewScheduler, p6: ViewFormatter, p7: ViewValidator, p8: ViewCache):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)
