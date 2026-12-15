"""Controller layer: coordinates between the view and the model/service."""

from model_user import UserValidationError
from model_repository import UserRepository
from controller_service import UserRegistrationService
from view_console import ConsoleView


class RegistrationController:
    """Orchestrates the user-registration use case.

    The controller receives raw request data (e.g. from a view or an
    HTTP layer), delegates validation and persistence to the service,
    and instructs the view on how to present the outcome.
    """

    def __init__(self, service=None, view=None):
        self._service = service or UserRegistrationService(UserRepository())
        self._view = view or ConsoleView()

    def handle_registration_request(self, request_data):
        """Process a registration request dict with username/email/password.

        Returns a response dict describing success or failure, and also
        instructs the view to render the appropriate output.
        """
        try:
            user = self._service.register_user(
                username=request_data.get("username", ""),
                email=request_data.get("email", ""),
                password=request_data.get("password", ""),
            )
        except UserValidationError as exc:
            self._view.display_error(str(exc))
            return {"status": "error", "message": str(exc)}

        user_dict = user.to_dict()
        self._view.display_success(user_dict)
        return {"status": "ok", "user": user_dict}

    def handle_list_users(self):
        """Fetch all users from the repository and render them via the view."""
        users = self._service.get_repository().all_users()
        self._view.display_user_list(users)
        return [u.to_dict() for u in users]


def run_demo():
    """Simple runnable demonstration of the MVC registration flow."""
    controller = RegistrationController()

    sample_requests = [
        {"username": "alice", "email": "alice@example.com", "password": "secret123"},
        {"username": "al", "email": "bad-email", "password": "123"},
        {"username": "alice", "email": "alice2@example.com", "password": "another1"},
    ]

    for req in sample_requests:
        controller.handle_registration_request(req)
        print("-" * 40)

    controller.handle_list_users()


if __name__ == "__main__":
    run_demo()