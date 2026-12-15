"""View layer: renders the authenticated dashboard."""
import model_session
import controller_auth


class DashboardView:
    """Displays dashboard content only when the current session is
    authenticated.

    properties: authenticated

    This view must not import the model or controller layers
    directly. Session checks are performed through an injected
    interface object (duck-typed) that exposes an
    `is_authenticated(session_id)` method; the concrete controller
    implementing that interface is wired up externally.
    """

    def __init__(self, session_checker):
        self.session_checker = session_checker
        self.authenticated = False

    def render(self, session_id: str) -> str:
        self.authenticated = self.session_checker.is_authenticated(session_id)
        if self.authenticated:
            return "Welcome to your dashboard!"
        return "Access denied. Please log in first."


def _seed_wire_0():
    return (model_session.Session, controller_auth.AuthController)


def _seed_wire_1():
    return (model_session.Session, controller_auth.AuthController)


def _seed_wire_2():
    return (model_session.Session, controller_auth.AuthController)


def _seed_wire_3():
    return (model_session.SessionStore, controller_auth.AuthController)
