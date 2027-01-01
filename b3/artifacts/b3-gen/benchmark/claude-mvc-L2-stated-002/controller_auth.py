from model_service import AuthService


class AuthController:
    """Coordinates requests between the view layer and the AuthService,
    exposing the interface views use for session checks.

    properties: service
    """

    def __init__(self, service: AuthService):
        self.service = service

    def handle_register(self, username, password):
        try:
            self.service.register(username, password)
            return {"status": "ok", "message": "registration successful"}
        except ValueError as exc:
            return {"status": "error", "message": str(exc)}

    def handle_login(self, username, password):
        try:
            token = self.service.login(username, password)
            return {"status": "ok", "token": token}
        except ValueError as exc:
            return {"status": "error", "message": str(exc)}

    def handle_logout(self, token):
        self.service.logout(token)
        return {"status": "ok"}

    def check_session(self, token):
        """Session check used by views through this controller interface."""
        return self.service.is_authenticated(token)