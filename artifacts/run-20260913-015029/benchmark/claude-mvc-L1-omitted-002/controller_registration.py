"""Controller layer: receives requests, delegates business logic to
the model (UserService), and passes results to the view for
rendering. Ties the MVC components together."""

from model_service import UserService, UserRegistrationError
from view_console import RegistrationView


class RegistrationController:
    """Handles incoming registration requests and coordinates
    the model (UserService) and view (RegistrationView).
    """

    def __init__(self, service=None, view=None):
        self.service = service or UserService()
        self.view = view or RegistrationView()

    def handle_register(self, username, email, password):
        """Process a registration request and return a rendered message."""
        try:
            user = self.service.register_user(username, email, password)
            return self.view.render_success(user)
        except UserRegistrationError as exc:
            return self.view.render_error(str(exc))

    def handle_list_users(self):
        """Process a request to list all users and return rendered output."""
        users = self.service.list_users()
        return self.view.render_user_list(users)


if __name__ == "__main__":
    controller = RegistrationController()
    print(controller.handle_register("alice", "alice@example.com", "secret123"))
    print(controller.handle_register("alice", "alice2@example.com", "secret123"))
    print(controller.handle_register("bob", "bob@example.com", "pass123"))
    print(controller.handle_list_users())