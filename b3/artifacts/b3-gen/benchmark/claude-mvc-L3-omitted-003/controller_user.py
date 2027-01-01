"""Controller module: mediates between incoming requests, the model,
and the view."""

from model_service import UserRegistrationService, RegistrationError
from model_repository import UserRepository
from view_user import UserView


class UserController:
    """Handles registration-related requests.

    The controller receives raw request data (e.g. from an HTTP
    framework), delegates business processing to the
    UserRegistrationService, and hands the result to the UserView for
    formatting. It contains no business rules of its own.
    """

    def __init__(
        self,
        service: UserRegistrationService,
        view: UserView,
        repository: UserRepository,
    ):
        self._service = service
        self._view = view
        self._repository = repository

    def handle_register(self, request: dict) -> dict:
        """Process a registration request dictionary and return a response."""
        username = request.get("username", "")
        email = request.get("email", "")
        password = request.get("password", "")

        try:
            user_data = self._service.register(username, email, password)
        except RegistrationError as exc:
            return self._view.render_error(str(exc))

        return self._view.render_success(user_data)

    def handle_list_users(self) -> dict:
        """Return all registered users via the view."""
        users = [u.to_dict() for u in self._repository.all_users()]
        return self._view.render_user_list(users)