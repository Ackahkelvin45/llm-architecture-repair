"""Application entry point wiring together model, view, and controller layers."""

from model_user import UserRepository
from view_user import UserView
from controller_user import UserRegistrationService, UserController


class RegistrationApp:
    """Bootstraps dependencies and exposes a simple run() demo entry point."""

    def __init__(self):
        repository = UserRepository()
        service = UserRegistrationService(repository)
        view = UserView()
        self.controller = UserController(service, view)

    def run(self) -> None:
        """Run a small demonstration of the registration flow."""
        print(self.controller.handle_registration("alice", "alice@example.com", "supersecret"))
        print(self.controller.handle_registration("alice", "alice2@example.com", "anotherpass"))
        print(self.controller.handle_login("alice", "supersecret"))
        print(self.controller.handle_login("alice", "wrongpass"))
        print(self.controller.handle_lookup("bob"))


if __name__ == "__main__":
    app = RegistrationApp()
    app.run()