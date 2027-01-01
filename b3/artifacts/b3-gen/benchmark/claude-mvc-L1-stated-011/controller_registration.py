"""Controller layer: orchestrates requests between model and view.

The controller is the only layer allowed to import both model and view.
"""

from model_user import (
    UserRegistrationService,
    UserAlreadyExistsError,
    InvalidUserDataError,
)
from view_presenter import RegistrationView


class RegistrationController:
    """Handles incoming registration requests, coordinating service and view."""

    def __init__(self, service: UserRegistrationService, view: RegistrationView):
        self._service = service
        self._view = view

    def handle_register(self, request_data):
        """Process a registration request dict with 'username' and 'email'.

        Returns a response dict produced by the view layer.
        """
        username = request_data.get("username", "")
        email = request_data.get("email", "")

        try:
            user = self._service.register(username, email)
        except (InvalidUserDataError, UserAlreadyExistsError) as exc:
            return self._view.render_error(str(exc))

        return self._view.render_success(user.user_id, user.username, user.email)

    def handle_list_users(self):
        """Process a request to list all registered users."""
        users = self._service.get_all_users()
        users_data = [
            {"user_id": u.user_id, "username": u.username, "email": u.email}
            for u in users
        ]
        return self._view.render_user_list(users_data)