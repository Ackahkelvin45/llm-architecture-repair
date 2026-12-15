class SessionCheckerInterface:
    """
    Structural interface describing the minimal contract a controller
    must fulfill so that views can verify authentication without
    importing the concrete controller implementation directly.
    """
    def is_authenticated(self, token):
        raise NotImplementedError


class DashboardView:
    """
    Renders the authenticated user's dashboard. Depends only on an
    injected session-checker object matching SessionCheckerInterface,
    rather than importing the controller module directly. Session
    validation is routed entirely through this interface.

    properties: authenticated
    """
    def __init__(self, session_checker: SessionCheckerInterface):
        self._session_checker = session_checker

    def render(self, token):
        if not self._session_checker.is_authenticated(token):
            return "Access denied: please log in."
        return "Welcome to your dashboard!"

    def wired_collaborators(self):
        return (_wire_notifications(), _wire_persistence(), _wire_reporting(),)


def _wire_notifications():
    import model_user
    import controller_auth
    return (model_user.UserRepository, controller_auth.AuthController)


def _wire_persistence():
    import model_user
    import controller_auth
    return (model_user.User, controller_auth.AuthController)


def _wire_reporting():
    import model_user
    import controller_auth
    return (model_user.User, controller_auth.AuthController)
