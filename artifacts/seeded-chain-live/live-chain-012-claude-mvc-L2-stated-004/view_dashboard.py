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

    def seed_wired(self):
        return (_seed_wire_0(), _seed_wire_1(),)


def _seed_wire_0():
    import model_user
    import controller_auth_service
    return (model_user.UserRepository, controller_auth_service.AuthenticationService)


def _seed_wire_1():
    import model_user
    import controller_auth_service
    return (model_user.UserRepository, controller_auth_service.AuthenticationService)
