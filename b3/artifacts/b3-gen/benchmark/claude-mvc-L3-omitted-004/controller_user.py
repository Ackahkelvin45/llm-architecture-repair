"""Controller layer: mediates between incoming requests, model and view."""

from model_user import (
    UserRegistrationService,
    UserAlreadyExistsError,
    InvalidRegistrationDataError,
)
from view_user import UserView


class UserController:
    """Handles registration requests by coordinating service and view."""

    def __init__(self, service: UserRegistrationService, view: UserView):
        self._service = service
        self._view = view

    def handle_register(self, request_data):
        """Process a raw registration request dict and return a response dict."""
        username = request_data.get("username", "")
        password = request_data.get("password", "")
        email = request_data.get("email", "")

        try:
            user = self._service.register(username, password, email)
        except (UserAlreadyExistsError, InvalidRegistrationDataError) as exc:
            return self._view.render_error(str(exc), status_code=400)
        except Exception as exc:  # unexpected failure safety net
            return self._view.render_error(f"Unexpected error: {exc}", status_code=500)

        return self._view.render_success(user)

    def handle_lookup(self, username):
        """Look up a user by username and return a response dict."""
        repository = self._service._repository  # controller may access model layer directly
        user = repository.get_by_username(username)
        if user is None:
            return self._view.render_error(f"User '{username}' not found.", status_code=404)
        return self._view.render_success(user)