"""View layer: presents authentication outcomes to the caller.

Depends only on the controller interface, never on the concrete
controller implementation, so that session checks are routed through
the abstraction rather than a direct controller dependency.
"""

from controller_interface import AuthenticationPort


class AuthView:
    """Handles presentation of registration and login interactions.

    properties: authenticated
    """

    def __init__(self, controller: AuthenticationPort):
        self._controller = controller
        self._session_token = None

    def handle_register(self, username, password):
        result = self._controller.register(username, password)
        return self._format_response(result)

    def handle_login(self, username, password):
        result = self._controller.login(username, password)
        if result.get("success"):
            self._session_token = result.get("token")
        return self._format_response(result)

    @property
    def authenticated(self):
        if self._session_token is None:
            return False
        return self._controller.is_authenticated(self._session_token)

    def _format_response(self, result):
        status = "OK" if result.get("success") else "ERROR"
        return "[{}] {}".format(status, result.get("message"))