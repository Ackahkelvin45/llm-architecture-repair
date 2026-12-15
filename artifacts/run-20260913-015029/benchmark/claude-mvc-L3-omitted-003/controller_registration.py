"""Controller module wiring model and view together.

`RegistrationController` receives raw input (e.g. from an HTTP layer
or CLI), invokes the business logic in `UserRegistrationService`, and
delegates formatting of the outcome to `RegistrationView`.
"""

from model_user import (
    UserRepository,
    UserValidationError,
    UserAlreadyExistsError,
)
from model_service import UserRegistrationService
from view_console import RegistrationView


class RegistrationController:
    """Coordinates the user registration workflow.

    This class contains no business rules itself; it only orchestrates
    calls between the service (model) and the view.
    """

    def __init__(
        self,
        service: UserRegistrationService = None,
        view: RegistrationView = None,
    ):
        self._repository = UserRepository()
        self._service = service or UserRegistrationService(self._repository)
        self._view = view or RegistrationView()

    def handle_registration(self, request_data: dict) -> dict:
        """Process a registration request and return a response payload.

        Args:
            request_data: dict expected to contain 'username', 'email',
                and 'password' keys.

        Returns:
            A dict response produced by the view layer.
        """
        username = request_data.get("username", "")
        email = request_data.get("email", "")
        password = request_data.get("password", "")

        try:
            user = self._service.register_user(username, email, password)
            response = self._view.render_success(user)
        except (UserValidationError, UserAlreadyExistsError) as exc:
            response = self._view.render_error(str(exc))
        return response

    def registered_count(self) -> int:
        """Return the number of successfully registered users so far."""
        return self._repository.count()


def _demo() -> None:
    """Simple demonstration of the full MVC flow."""
    controller = RegistrationController()
    view = RegistrationView()

    requests = [
        {"username": "alice", "email": "alice@example.com", "password": "secret123"},
        {"username": "al", "email": "bad-email", "password": "123"},
        {"username": "alice", "email": "alice2@example.com", "password": "anotherpass"},
    ]

    for req in requests:
        response = controller.handle_registration(req)
        view.print_response(response)

    print(f"Total registered users: {controller.registered_count()}")


if __name__ == "__main__":
    _demo()