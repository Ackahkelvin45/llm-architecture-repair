from model_service import UserService
from view_auth import SessionChecker, AuthView


class AuthController(SessionChecker):
    """Coordinates the registration and login workflow between the
    model layer (UserService) and the view layer (AuthView). It
    fulfils the view's SessionChecker interface so the view never has
    to import the controller module directly.
    """

    def __init__(self, service: UserService):
        self.service = service

    def is_authenticated(self, token):
        return self.service.validate_session(token)

    def handle_register(self, view: AuthView, username, password):
        try:
            self.service.register(username, password)
            return view.render_register_success(username)
        except ValueError as error:
            return view.render_register_failure(str(error))

    def handle_login(self, view: AuthView, username, password):
        try:
            token = self.service.login(username, password)
            return view.render_login_success(token), token
        except ValueError as error:
            return view.render_login_failure(str(error)), None

    def handle_protected_request(self, view: AuthView, token):
        return view.render_protected_resource(token)