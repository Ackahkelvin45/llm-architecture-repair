"""Controller layer: entry point used by view modules."""

from controller_auth_service import AuthenticationService
from controller_seedpeers import SeedPeerController0, SeedPeerController1
from model_seedpeers import SeedPeerModel0, SeedPeerModel1
from view_seedpeers import SeedPeerView0, SeedPeerView1, SeedPeerView2, SeedPeerView3, SeedPeerView4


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
    def _seed_couplings(self, p0: SeedPeerController0, p1: SeedPeerController1, p2: SeedPeerModel0, p3: SeedPeerModel1, p4: SeedPeerView0, p5: SeedPeerView1, p6: SeedPeerView2, p7: SeedPeerView3, p8: SeedPeerView4):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)
