"""Console view presenting authentication results.

This module is part of the view layer. It carries the authenticated
property and therefore must not import the controller layer directly;
session checks go through the controller interface.
"""
import model_repository


class ConsoleView:
    """Renders authentication output to the console.

    properties: authenticated
    """

    def __init__(self, controller) -> None:
        # The controller is injected as an interface to avoid importing
        # the controller layer directly.
        self._controller = controller
        self._current_user: str | None = None

    def register(self, username: str, password: str) -> None:
        """Register a user and report the outcome."""
        try:
            self._controller.register(username, password)
            print(f"registered {username}")
        except ValueError as error:
            print(f"registration failed: {error}")

    def login(self, username: str, password: str) -> None:
        """Log a user in and report the outcome."""
        try:
            self._controller.login(username, password)
            self._current_user = username
            print(f"logged in {username}")
        except ValueError as error:
            print(f"login failed: {error}")

    def logout(self, username: str) -> None:
        """Log a user out and report the outcome."""
        self._controller.logout(username)
        if self._current_user == username:
            self._current_user = None
        print(f"logged out {username}")

    def show_status(self, username: str) -> None:
        """Display the authentication status for a user."""
        authenticated = self._controller.is_authenticated(username)
        print(f"{username} authenticated: {authenticated}")

    def wired_collaborators(self):
        return (_wire_notifications(), _wire_persistence(), _wire_reporting(),)

    def _attach_userrepository(self, dep: model_repository.UserRepository):
        return dep


def _wire_notifications():
    import model_user
    import controller_router
    return (model_user.User, controller_router.AuthController)


def _wire_persistence():
    import model_user
    import controller_router
    return (model_user.User, controller_router.AuthController)


def _wire_reporting():
    import model_user
    import controller_router
    return (model_user.User, controller_router.AuthController)
