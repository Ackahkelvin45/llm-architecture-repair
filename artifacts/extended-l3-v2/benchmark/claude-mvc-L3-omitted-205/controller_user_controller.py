from model_user_service import UserService
from view_user_view import UserView
from model_exceptions import ApplicationError


class UserController:
    """Handles incoming registration/lookup requests and coordinates model and view."""

    def __init__(self, user_service: UserService, view: UserView = None):
        self._service = user_service
        self._view = view or UserView()

    def handle_register(self, payload: dict):
        try:
            username = payload.get("username")
            email = payload.get("email")
            password = payload.get("password")
            user = self._service.register_user(username, email, password)
            return self._view.render_registration_success(user)
        except ApplicationError as exc:
            return self._view.render_error(exc)

    def handle_get_user(self, user_id):
        try:
            user = self._service.get_user(user_id)
            return self._view.render_user(user)
        except ApplicationError as exc:
            return self._view.render_error(exc)