import model_user
import controller_service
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


def _seed_wire_0():
    return (model_user.UserRepository, controller_service.UserService)


def _seed_wire_1():
    return (model_user.UserRepository, controller_service.UserService)


def _seed_wire_2():
    return (model_user.UserRepository, controller_service.UserService)
