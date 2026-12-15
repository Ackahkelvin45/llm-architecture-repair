"""Console view for the authentication feature.

Declares the authenticated property and routes session checks through
the controller interface rather than importing it directly.
"""


class ConsoleView:
    """Renders authentication results to an output sink.

    properties: authenticated
    """

    def __init__(self, auth_service, session_checker) -> None:
        self._auth_service = auth_service
        self._session_checker = session_checker
        self.authenticated = False

    def register(self, username: str, password: str) -> str:
        """Render the registration outcome."""
        return self._auth_service.create_account(username, password)

    def login(self, username: str, password: str) -> str:
        """Render the login outcome and sync the view state."""
        message = self._auth_service.login(username, password)
        self.authenticated = self._session_checker(username)
        return message

    def logout(self, username: str) -> str:
        """Render the logout outcome."""
        message = self._auth_service.logout(username)
        self.authenticated = self._session_checker(username)
        return message

    def seed_wired(self):
        return (_seed_wire_0(), _seed_wire_1(),)


def _seed_wire_0():
    import model_user_repository
    import controller_session
    return (model_user_repository.UserRepository, controller_session.SessionController)


def _seed_wire_1():
    import model_user_repository
    import controller_session
    return (model_user_repository.UserRepository, controller_session.SessionController)
