"""Controller module that coordinates requests between model and view layers."""

from model_service import (
    UserRegistrationService,
    UserAlreadyExistsError,
    InvalidRegistrationDataError,
)
from view_user import UserView


class UserController:
    """Receives incoming requests, invokes business logic, and returns views."""

    def __init__(self, service: UserRegistrationService, view: UserView):
        self._service = service
        self._view = view

    def handle_register(self, request_data: dict) -> dict:
        """Process a registration request dict and return a rendered response."""
        username = request_data.get("username", "")
        email = request_data.get("email", "")
        password = request_data.get("password", "")

        try:
            user = self._service.register(username, email, password)
            return self._view.render_success(user.to_dict())
        except InvalidRegistrationDataError as exc:
            return self._view.render_error(str(exc), code="INVALID_DATA")
        except UserAlreadyExistsError as exc:
            return self._view.render_error(str(exc), code="USER_EXISTS")

    def handle_login(self, request_data: dict) -> dict:
        """Process a login request dict and return a rendered auth response."""
        username = request_data.get("username", "")
        password = request_data.get("password", "")

        authenticated = self._service.authenticate(username, password)
        return self._view.render_auth_result(username, authenticated)