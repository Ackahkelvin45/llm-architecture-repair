from controller_interface import SessionChecker
from model_service import AuthService


class AuthController(SessionChecker):
    """
    Coordinates incoming requests, delegates business rules to the
    AuthService, and implements the SessionChecker interface so views
    can verify authentication without knowing about this class.
    """
    def __init__(self, service=None):
        self._service = service or AuthService()

    def handle_register(self, username, password):
        try:
            user = self._service.register(username, password)
            return {"status": "ok", "username": user.username}
        except ValueError as exc:
            return {"status": "error", "message": str(exc)}

    def handle_login(self, username, password):
        try:
            token = self._service.login(username, password)
            return {"status": "ok", "token": token}
        except ValueError as exc:
            return {"status": "error", "message": str(exc)}

    def is_authenticated(self, token):
        return self._service.is_token_valid(token)


def build_controller():
    """Factory function assembling a ready-to-use AuthController."""
    return AuthController(AuthService())


if __name__ == "__main__":
    # Simple composition/demo wiring (controller is allowed to know
    # about the view layer; the view itself never imports controller
    # concrete classes, only the controller_interface module).
    from view_auth import AuthView

    controller = build_controller()
    view = AuthView(controller)

    reg_response = controller.handle_register("alice", "s3cret")
    print(view.render_register(reg_response))

    login_response = controller.handle_login("alice", "s3cret")
    print(view.render_login(login_response))

    token = login_response.get("token", "")
    print(view.render_protected_page(token))
    print(view.render_protected_page("bogus-token"))