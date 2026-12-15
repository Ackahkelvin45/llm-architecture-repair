"""Controller layer wiring HTTP-like requests to the model and view.

The `UserController` receives raw request data (simulated here as
plain dicts), invokes the `RegistrationService` for business logic,
and delegates response formatting to `UserView`.
"""

from model_registration_service import RegistrationService, ValidationError
from model_user import UserAlreadyExistsError
from view_user import UserView


class UserController:
    """Handles incoming registration-related requests.

    Acts as the glue between the outside world (requests), the model
    (business logic / persistence) and the view (response
    formatting), without containing business rules itself.
    """

    def __init__(self, service=None, view=None):
        self._service = service if service is not None else RegistrationService()
        self._view = view if view is not None else UserView()

    def handle_registration_request(self, request_data):
        """Process a registration request.

        Args:
            request_data (dict): Expected keys: 'username', 'email', 'password'.

        Returns:
            dict: A view-formatted response describing the outcome.
        """
        username = request_data.get("username", "")
        email = request_data.get("email", "")
        password = request_data.get("password", "")

        try:
            user = self._service.register_user(username, email, password)
            return self._view.render_success(user)
        except (ValidationError, UserAlreadyExistsError) as exc:
            return self._view.render_error(str(exc))

    def handle_list_users_request(self):
        """Process a request to list all registered users."""
        users = self._service.list_users()
        return self._view.render_user_list(users)


def _demo():
    """Run a small demonstration of the MVC flow end to end."""
    controller = UserController()

    requests = [
        {"username": "alice", "email": "alice@example.com", "password": "supersecret"},
        {"username": "al", "email": "bad-email", "password": "short"},
        {"username": "alice", "email": "alice2@example.com", "password": "anotherpass"},
        {"username": "bob", "email": "bob@example.com", "password": "hunter2222"},
    ]

    for req in requests:
        response = controller.handle_registration_request(req)
        print(response)

    print(controller.handle_list_users_request())


if __name__ == "__main__":
    _demo()