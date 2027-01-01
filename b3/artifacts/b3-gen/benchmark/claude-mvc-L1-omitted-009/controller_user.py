from model_registration_service import RegistrationService, RegistrationError
from view_user import UserView


class UserController:
    """Receives incoming requests, delegates to the service layer, and returns rendered responses."""

    def __init__(self, service: RegistrationService, view: UserView):
        self._service = service
        self._view = view

    def handle_register(self, request):
        username = request.get("username")
        email = request.get("email")
        password = request.get("password")
        try:
            user = self._service.register(username, email, password)
            return self._view.render_success(user)
        except RegistrationError as error:
            return self._view.render_error(str(error))

    def handle_get_user(self, request):
        user_id = request.get("user_id")
        try:
            user = self._service.get_user(user_id)
            return self._view.render_success(user)
        except RegistrationError as error:
            return self._view.render_error(str(error))

    def handle_list_users(self):
        users = self._service.list_users()
        return self._view.render_user_list(users)