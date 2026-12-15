"""Controller handling registration requests and responses."""

from model_registration_service import RegistrationService
from view_registration import RegistrationView


class RegistrationController:
    """Translates incoming requests into service calls and view output."""

    def __init__(self, service, view):
        """Store the service and view dependencies."""
        self._service = service
        self._view = view

    def handle_register(self, payload):
        """Handle a registration request payload."""
        try:
            username = payload.get("username", "")
            email = payload.get("email", "")
            password = payload.get("password", "")
            user = self._service.register_user(username, email, password)
            return self._view.render_user(user)
        except ValueError as exc:
            return self._view.render_error(str(exc))

    def handle_list_users(self):
        """Handle a request to list all registered users."""
        users = self._service.list_users()
        return self._view.render_users(users)