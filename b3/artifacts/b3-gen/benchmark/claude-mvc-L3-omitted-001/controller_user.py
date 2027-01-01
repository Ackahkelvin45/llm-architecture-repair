"""Controller layer: receives raw requests, drives the service, and
delegates response formatting to the view layer.
"""

from typing import Dict

from model_user import (
    UserRegistrationService,
    UserValidationError,
    UserAlreadyExistsError,
)
from view_user import UserView


class UserController:
    """Coordinates incoming registration requests.

    Translates a plain request dictionary into a service call, then
    converts the outcome (success or one of several error types) into
    a view-rendered response dictionary.
    """

    def __init__(self, service: UserRegistrationService, view: UserView):
        self._service = service
        self._view = view

    def register_user(self, request: Dict) -> Dict:
        """Handle a registration request shaped like:
        {"username": str, "password": str, "email": str}
        """
        username = request.get("username", "")
        password = request.get("password", "")
        email = request.get("email", "")

        try:
            user = self._service.register(username=username, password=password, email=email)
        except UserValidationError as exc:
            return self._view.render_error(str(exc), code=400)
        except UserAlreadyExistsError as exc:
            return self._view.render_conflict(str(exc))
        else:
            return self._view.render_success(user)