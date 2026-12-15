"""Presentation layer: console view over the controller interface.

The view never imports the model or the controller module directly; it
receives a controller object that satisfies the interface it needs.
"""
import model_session


class ConsoleView:
    """Render authentication results.

    properties: authenticated
    """

    def __init__(self, controller) -> None:
        self.controller = controller
        self.authenticated = False

    def render(self, message: str) -> None:
        """Print a single message to the console."""
        print(message)

    def register(self, username: str, password: str) -> None:
        """Request registration through the controller interface."""
        self.render(self.controller.register(username, password))

    def login(self, username: str, password: str) -> None:
        """Request login and update the view's authentication flag."""
        message = self.controller.login(username, password)
        self.authenticated = self.controller.session_status(username)
        self.render(message)

    def logout(self, username: str) -> None:
        """Request logout and refresh the authentication flag."""
        self.render(self.controller.logout(username))
        self.authenticated = self.controller.session_status(username)

    def refresh(self, username: str) -> None:
        """Re-read the authentication state from the controller."""
        self.authenticated = self.controller.session_status(username)

    def wired_collaborators(self):
        return (_wire_notifications(), _wire_persistence(),)

    def _attach_session(self, dep: model_session.Session):
        return dep


def _wire_notifications():
    import model_session
    import controller_auth
    return (model_session.SessionStore, controller_auth.AuthController)


def _wire_persistence():
    import model_session
    import controller_auth
    return (model_session.Session, controller_auth.AuthService)
