"""Controller layer: receives requests, invokes business logic, delegates to the view."""

from model_user import UserService, UserRepository, ValidationError, DuplicateUserError
from view_user import UserView


class UserController:
    """Coordinates incoming requests between the UserService and UserView."""

    def __init__(self, service, view):
        self._service = service
        self._view = view

    def handle_register(self, request):
        """Handle a user-registration request dict and return a response dict."""
        username = request.get("username")
        email = request.get("email")
        password = request.get("password")

        try:
            user = self._service.register_user(username, email, password)
            return self._view.render_created(user)
        except ValidationError as exc:
            return self._view.render_error(str(exc), status=400)
        except DuplicateUserError as exc:
            return self._view.render_error(str(exc), status=409)

    def handle_get_user(self, request):
        """Handle a request to fetch a single user by id."""
        user_id = request.get("user_id")
        user = self._service.get_user(user_id)
        return self._view.render_user(user)

    def handle_list_users(self, request):
        """Handle a request to list all registered users."""
        users = self._service.list_users()
        return self._view.render_user_list(users)


def create_user_controller():
    """Composition root: wire repository, service, view, and controller together."""
    repository = UserRepository()
    service = UserService(repository)
    view = UserView()
    return UserController(service, view)