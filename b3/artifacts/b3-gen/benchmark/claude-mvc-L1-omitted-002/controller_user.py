"""Controller layer: receives requests, coordinates model and view."""

from model_user import (
    UserRegistrationService,
    UserRepository,
    UserAlreadyExistsError,
    InvalidUserDataError,
)
from view_user import UserView


class UserController:
    """Handles incoming registration requests and produces responses."""

    def __init__(self, repository: UserRepository, service: UserRegistrationService, view: UserView):
        self._repository = repository
        self._service = service
        self._view = view

    def handle_register(self, request):
        """Process a registration request dict and return a response dict.

        Expected request keys: 'username', 'email', 'password'.
        """
        username = request.get("username")
        email = request.get("email")
        password = request.get("password")

        try:
            user = self._service.register(username, email, password)
        except InvalidUserDataError as exc:
            return {"status_code": 400, "body": self._view.render_error(str(exc))}
        except UserAlreadyExistsError as exc:
            return {"status_code": 409, "body": self._view.render_error(str(exc))}

        return {"status_code": 201, "body": self._view.render_success(user)}

    def handle_list_users(self, _request=None):
        """Process a request to list all registered users."""
        users = self._repository.all_users()
        return {"status_code": 200, "body": self._view.render_user_list(users)}