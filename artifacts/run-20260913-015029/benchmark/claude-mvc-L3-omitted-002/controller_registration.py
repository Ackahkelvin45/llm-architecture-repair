"""Controller layer: receives requests and orchestrates model and view."""
from model_service import RegistrationService, ValidationError, DuplicateUserError
from model_repository import UserRepository
from view_console import RegistrationView


class RegistrationController:
    """Coordinates incoming registration requests between the service
    (model/business logic) layer and the view (presentation) layer.
    """

    def __init__(self, service=None, view=None):
        self.service = service or RegistrationService(UserRepository())
        self.view = view or RegistrationView()

    def handle_registration_request(self, request_data):
        """Process a raw registration request dict and return a view payload."""
        username = request_data.get("username", "")
        email = request_data.get("email", "")
        password = request_data.get("password", "")

        try:
            user = self.service.register_user(username, email, password)
            return self.view.render_success(user)
        except (ValidationError, DuplicateUserError) as exc:
            return self.view.render_error(str(exc))
        except Exception as exc:  # pragma: no cover - safety net
            return self.view.render_error(f"Unexpected error: {exc}")


if __name__ == "__main__":
    controller = RegistrationController()

    sample_requests = [
        {"username": "alice", "email": "alice@example.com", "password": "secret123"},
        {"username": "al", "email": "bademail", "password": "123"},
        {"username": "alice", "email": "alice2@example.com", "password": "secret123"},
        {"username": "bob", "email": "bob@example.com", "password": "verysecret"},
    ]

    for req in sample_requests:
        response = controller.handle_registration_request(req)
        print(response)