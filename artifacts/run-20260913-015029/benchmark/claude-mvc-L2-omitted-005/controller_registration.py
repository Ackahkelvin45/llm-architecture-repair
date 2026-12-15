"""Controller layer: receives requests, coordinates model and view."""

from model_registration_service import RegistrationService, RegistrationError
from view_registration import RegistrationView


class RegistrationController:
    """Handles incoming registration-related requests and produces view output."""

    def __init__(self, service=None, view=None):
        self._service = service or RegistrationService()
        self._view = view or RegistrationView()

    def handle_register(self, request_data):
        """Process a registration request dict and return a rendered response.

        Expected request_data keys: 'username', 'email', 'password'.
        """
        username = request_data.get("username")
        email = request_data.get("email")
        password = request_data.get("password")

        try:
            user = self._service.register_user(username, email, password)
            return self._view.render_success(user)
        except RegistrationError as exc:
            return self._view.render_error(str(exc))

    def handle_get_user(self, user_id):
        """Process a request to fetch a user by id and return a rendered response."""
        user = self._service.get_user(user_id)
        return self._view.render_user(user)


def main():
    """Simple demonstration of the MVC registration flow."""
    controller = RegistrationController()

    response = controller.handle_register(
        {"username": "alice", "email": "alice@example.com", "password": "supersecret"}
    )
    print(response)

    duplicate_response = controller.handle_register(
        {"username": "alice", "email": "alice2@example.com", "password": "anotherpass"}
    )
    print(duplicate_response)

    lookup_response = controller.handle_get_user(1)
    print(lookup_response)

    missing_response = controller.handle_get_user(999)
    print(missing_response)


if __name__ == "__main__":
    main()