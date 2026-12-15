"""Controller layer that wires requests to the service and view."""

from model_service import UserRegistrationService
from model_user import UserValidationError
from view_user import UserView


class UserController:
    """Coordinates incoming requests, business logic, and presentation.

    The controller has no business rules of its own: it simply calls
    the UserRegistrationService for logic and the UserView for
    formatting the result to return to a caller (e.g. an HTTP layer).
    """

    def __init__(self, service=None, view=None):
        self._service = service or UserRegistrationService()
        self._view = view or UserView()

    def handle_registration_request(self, request_data):
        """Process a registration request dict and return a response dict.

        request_data is expected to have 'username', 'email', 'password'.
        """
        username = request_data.get("username", "")
        email = request_data.get("email", "")
        password = request_data.get("password", "")

        try:
            user = self._service.register_user(username, email, password)
        except UserValidationError as exc:
            return self._view.render_error(str(exc))

        return self._view.render_success(user)

    def handle_get_user_request(self, user_id):
        """Process a user lookup request and return a response dict."""
        user = self._service.get_user(user_id)
        return self._view.render_user_lookup(user)


if __name__ == "__main__":
    controller = UserController()

    response1 = controller.handle_registration_request({
        "username": "alice",
        "email": "alice@example.com",
        "password": "supersecret",
    })
    print(response1)

    response2 = controller.handle_registration_request({
        "username": "al",
        "email": "bad-email",
        "password": "123",
    })
    print(response2)

    response3 = controller.handle_get_user_request(1)
    print(response3)