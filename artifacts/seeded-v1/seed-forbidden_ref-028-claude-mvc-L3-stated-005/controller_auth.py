from model_service import UserService
from view_auth import AuthView, SessionProviderInterface


class AuthController(SessionProviderInterface):
    """
    Coordinates requests between the presentation layer (AuthView) and
    the model's business logic (UserService). Implements the
    SessionProviderInterface required by the view so the view never has
    to import this controller module directly.
    """
    def __init__(self):
        self.user_service = UserService()
        self.view = AuthView(self)

    def is_authenticated(self, session_id):
        return self.user_service.is_session_valid(session_id)

    def handle_register(self, username, password, email):
        user = self.user_service.register_user(username, password, email)
        return self.view.render_registration_result(user)

    def handle_login(self, username, password):
        session = self.user_service.authenticate(username, password)
        return self.view.render_login_result(session), session

    def handle_dashboard(self, session_id):
        return self.view.render_dashboard(session_id)


if __name__ == "__main__":
    controller = AuthController()
    print(controller.handle_register("alice", "secret123", "alice@example.com"))
    message, session = controller.handle_login("alice", "secret123")
    print(message)
    if session:
        print(controller.handle_dashboard(session.session_id))
    print(controller.handle_dashboard("bogus-session-id"))