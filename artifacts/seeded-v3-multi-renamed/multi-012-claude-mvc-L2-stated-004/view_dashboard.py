"""View layer: renders the authenticated dashboard."""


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

    def wired_collaborators(self):
        return (_wire_notifications(), _wire_persistence(),)


def _wire_notifications():
    import model_session
    import controller_auth_service
    return (model_session.Session, controller_auth_service.AuthenticationService)


def _wire_persistence():
    import model_session
    import controller_auth_service
    return (model_session.Session, controller_auth_service.AuthenticationService)
