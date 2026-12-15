"""Controller layer: coordinates requests between views and the model/service."""
from model_service import AuthService
from view_session_interface import SessionCheckerInterface


class AuthController(SessionCheckerInterface):
    """Handles registration, login, logout, and session validation requests.

    Implements SessionCheckerInterface so views can query authentication
    state without importing this module directly; wiring is done by the
    composition root (controller_app.py).

    properties: service
    """

    def __init__(self, service=None):
        self.service = service or AuthService()

    def handle_register(self, username, password):
        try:
            user = self.service.register(username, password)
            return {"status": "ok", "username": user.username}
        except ValueError as exc:
            return {"status": "error", "message": str(exc)}

    def handle_login(self, username, password):
        session_id = self.service.authenticate(username, password)
        if session_id is None:
            return {"status": "error", "message": "Invalid credentials"}
        return {"status": "ok", "session_id": session_id}

    def handle_logout(self, session_id):
        self.service.logout(session_id)
        return {"status": "ok"}

    def is_authenticated(self, session_id):
        return self.service.is_session_valid(session_id)

    def current_user(self, session_id):
        return self.service.get_username_for_session(session_id)