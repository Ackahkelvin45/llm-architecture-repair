"""Controller layer: coordinates requests between the view layer and
the application/business service layer.
"""

from controller_service import AuthService
from view_dashboard import SessionCheckerInterface


class AuthController(SessionCheckerInterface):
    """Handles incoming registration/login/logout requests and exposes
    the SessionCheckerInterface so views can verify authentication
    status without depending on this module concretely.
    """

    def __init__(self):
        self._service = AuthService()

    def handle_register(self, username, password):
        return self._service.register(username, password)

    def handle_login(self, username, password):
        return self._service.authenticate(username, password)

    def handle_logout(self, session_id):
        return self._service.logout(session_id)

    def is_authenticated(self, session_id):
        return self._service.is_session_valid(session_id)