"""Controller layer: receives requests, coordinates model service and view."""

from model_user import UserValidationError, UserAlreadyExistsError


class UserController:
    """Handles incoming registration/query requests and returns view output."""

    def __init__(self, registration_service, user_view):
        self._service = registration_service
        self._view = user_view

    def register(self, request_data):
        """Process a registration request dict and return a rendered response."""
        username = request_data.get("username", "")
        email = request_data.get("email", "")
        password = request_data.get("password", "")

        try:
            user = self._service.register_user(username, email, password)
            return self._view.render_success(user)
        except UserValidationError as exc:
            return self._view.render_error(str(exc), code="validation_error")
        except UserAlreadyExistsError as exc:
            return self._view.render_error(str(exc), code="conflict")

    def get_user(self, username):
        """Process a lookup request for a single user by username."""
        user = self._service.get_user(username)
        if user is None:
            return self._view.render_not_found(username)
        return self._view.render_success(user)

    def list_users(self):
        """Process a request to list all registered users."""
        users = self._service.list_users()
        return self._view.render_user_list(users)