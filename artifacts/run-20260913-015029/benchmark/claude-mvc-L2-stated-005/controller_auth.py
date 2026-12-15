"""Controller layer: request handling entry points for authentication use cases."""
from controller_service import AuthService
from controller_interface import SessionInterface


class AuthController(SessionInterface):
    """Coordinates incoming requests with the AuthService business logic."""

    def __init__(self, service=None):
        self.service = service or AuthService()

    def register_user(self, username, password):
        user = self.service.register(username, password)
        return {"status": "ok", "username": user.username}

    def login_user(self, username, password):
        session_id = self.service.authenticate(username, password)
        if session_id is None:
            return {"status": "error", "message": "Invalid credentials"}
        return {"status": "ok", "session_id": session_id}

    def logout_user(self, session_id):
        self.service.logout(session_id)
        return {"status": "ok"}

    def is_authenticated(self, session_id):
        return self.service.is_authenticated(session_id)