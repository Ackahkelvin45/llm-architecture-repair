"""Controller layer: receives requests, invokes business logic, returns views."""

from model_user import UserService, UserValidationError
from view_user import UserView


class UserController:
    """Coordinates request handling between UserService and UserView."""

    def __init__(self, service: UserService, view: UserView):
        self._service = service
        self._view = view

    def register(self, request):
        try:
            username = request.get("username")
            email = request.get("email")
            user = self._service.register_user(username, email)
            return self._view.render_user(user)
        except UserValidationError as exc:
            return self._view.render_error(str(exc))

    def get_user(self, request):
        try:
            user_id = request.get("user_id")
            user = self._service.get_user(user_id)
            return self._view.render_user(user)
        except UserValidationError as exc:
            return self._view.render_error(str(exc))

    def list_users(self):
        users = self._service.list_users()
        return self._view.render_user_list(users)