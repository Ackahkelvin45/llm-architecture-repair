class DashboardView:
    """Renders the user dashboard, which requires an authenticated session.

    properties: authenticated
    """

    def __init__(self, auth_checker):
        # auth_checker is a callable injected by the controller so this view
        # never needs to import the controller layer directly.
        self._auth_checker = auth_checker

    def render(self, session_id):
        if self._auth_checker(session_id):
            return {"status": "success", "message": "Welcome to your dashboard"}
        return {"status": "error", "message": "Not authenticated"}

    def seed_wired(self):
        return (_seed_wire_0(), _seed_wire_1(),)


def _seed_wire_0():
    import model_user
    import controller_auth
    return (model_user.UserRepository, controller_auth.AuthController)


def _seed_wire_1():
    import model_user
    import controller_auth
    return (model_user.User, controller_auth.AuthController)
