"""Controller layer: receives incoming requests, coordinates the model
(service + repository) and the view, and returns a response payload.
"""

from model_user import ValidationError, DuplicateUserError
from view_user import UserView


class UserController:
    """Handles user-registration requests, delegating business logic to
    a UserRegistrationService and formatting output via a UserView.
    """

    def __init__(self, registration_service, view=None):
        self._service = registration_service
        self._view = view or UserView()

    def register_user(self, request_data):
        """Process a registration request dict with keys 'username',
        'email' and 'password'. Returns a formatted response dict.
        """
        username = request_data.get("username", "")
        email = request_data.get("email", "")
        password = request_data.get("password", "")

        try:
            user = self._service.register(username, email, password)
        except ValidationError as exc:
            return self._view.render_error(str(exc), status_code=422)
        except DuplicateUserError as exc:
            return self._view.render_error(str(exc), status_code=409)
        except Exception as exc:  # pragma: no cover - safety net
            return self._view.render_error(f"Unexpected error: {exc}", status_code=500)

        return self._view.render_success(user)