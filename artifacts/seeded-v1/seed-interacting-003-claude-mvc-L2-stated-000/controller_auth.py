
from controller_service import UserService


class AuthController:
    """Controller that mediates between the view layer and the UserService.

    This is the sole interface the view is allowed to talk to for
    authentication concerns; it hides the underlying service and model
    layers from the presentation code.
    """

    def __init__(self, user_service: UserService):
        self._service = user_service

    def handle_register(self, username, password):
        try:
            self._service.register(username, password)
            return True, "Registration successful"
        except ValueError as exc:
            return False, str(exc)

    def handle_login(self, username, password):
        session = self._service.authenticate(username, password)
        if session is None:
            return False, None, "Invalid credentials"
        return True, session.session_id, "Login successful"

    def handle_logout(self, session_id):
        self._service.logout(session_id)
        return True, "Logged out"

    def check_authenticated(self, session_id):
        return self._service.is_session_valid(session_id)