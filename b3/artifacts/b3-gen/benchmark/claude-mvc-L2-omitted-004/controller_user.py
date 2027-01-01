"""Controller layer: receives requests, invokes business logic, delegates rendering."""

from model_user import (
    UserRegistrationService,
    UserAlreadyExistsError,
    InvalidUserDataError,
)
from view_user import UserView


class UserController:
    """Coordinates incoming registration requests between the service and the view."""

    def __init__(self, registration_service, user_view=None):
        self._service = registration_service
        self._view = user_view if user_view is not None else UserView()

    def register_user(self, request_data):
        """
        Handle a registration request dict with keys 'username', 'email',
        'password'. Returns a rendered response dict via the view.
        """
        username = request_data.get("username")
        email = request_data.get("email")
        password = request_data.get("password")

        try:
            user = self._service.register(username, email, password)
            return self._view.render_success(user)
        except InvalidUserDataError as exc:
            return self._view.render_error(str(exc), code="INVALID_DATA")
        except UserAlreadyExistsError as exc:
            return self._view.render_error(str(exc), code="USER_EXISTS")


# Ensure UserRegistrationService stays importable/used for type clarity in controller.
__all__ = ["UserController", "UserRegistrationService"]