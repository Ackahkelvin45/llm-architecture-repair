"""Controller layer: receives requests, orchestrates model and view."""

from model_user import UserRegistrationService, ValidationError, DuplicateUserError
from view_user import UserView


class UserController:
    """Handles incoming registration requests and produces view-ready output."""

    def __init__(self, repository):
        self._service = UserRegistrationService(repository)
        self._repository = repository
        self._view = UserView()

    def handle_register(self, request_data):
        """Process a registration request dict and return a response dict."""
        username = request_data.get("username")
        email = request_data.get("email")
        password = request_data.get("password")

        try:
            user = self._service.register(username, email, password)
            return self._view.render_success(user)
        except (ValidationError, DuplicateUserError) as exc:
            return self._view.render_error(str(exc))

    def handle_get_user(self, username):
        """Process a user lookup request and return a response dict."""
        user = self._repository.find_by_username(username)
        return self._view.render_user_lookup(user)