"""Controller layer wiring the model and view together.

The controller is allowed to import both model and view modules.
"""

from model_repository import UserRepository
from model_service import UserRegistrationService, RegistrationError
from view_console import RegistrationView


class RegistrationController:
    """Coordinates input data, invokes business logic, and drives the view.

    Acts as the glue between the presentation layer (view) and the
    business/domain layer (model), without embedding business rules itself.
    """

    def __init__(self, service: UserRegistrationService, view: RegistrationView):
        self._service = service
        self._view = view

    def handle_registration(self, raw_input: dict) -> None:
        """Process a raw registration request dict and render the outcome."""
        username = raw_input.get("username", "")
        email = raw_input.get("email", "")
        password = raw_input.get("password", "")

        try:
            user = self._service.register_user(username, email, password)
        except RegistrationError as exc:
            self._view.display_error(str(exc))
            return

        self._view.display_success(user.to_dict())

    def handle_list_users(self) -> None:
        """Fetch registered usernames from the service and render them."""
        usernames = self._service.list_registered_usernames()
        self._view.display_user_list(usernames)


def build_default_controller() -> RegistrationController:
    """Factory that wires up a default controller with in-memory dependencies."""
    repository = UserRepository()
    service = UserRegistrationService(repository)
    view = RegistrationView()
    return RegistrationController(service, view)


if __name__ == "__main__":
    controller = build_default_controller()

    controller.handle_registration(
        {"username": "alice", "email": "alice@example.com", "password": "secret123"}
    )
    controller.handle_registration(
        {"username": "alice", "email": "alice2@example.com", "password": "secret123"}
    )
    controller.handle_registration(
        {"username": "bob", "email": "bob@example.com", "password": "short"}
    )
    controller.handle_registration(
        {"username": "bob", "email": "bob@example.com", "password": "longenough"}
    )

    controller.handle_list_users()