"""Entry point wiring model, controller, and view components together."""

from model_repository import UserRepository
from controller_registration import RegistrationService, RegistrationController
from view_console import RegistrationView


class RegistrationApp:
    """Top-level application object that assembles dependencies and runs a demo flow."""

    def __init__(self):
        repository = UserRepository()
        service = RegistrationService(repository)
        view = RegistrationView()
        self.controller = RegistrationController(service, view)

    def run_demo(self) -> None:
        """Execute a small scripted demonstration of the registration feature."""
        requests = [
            {"username": "alice", "email": "alice@example.com", "password": "secret1"},
            {"username": "bo", "email": "bad-email", "password": "secret2"},
            {"username": "alice", "email": "alice2@example.com", "password": "secret3"},
            {"username": "carol", "email": "carol@example.com", "password": "secret4"},
        ]

        for req in requests:
            print(self.controller.handle_register(req))

        print(self.controller.handle_list())


if __name__ == "__main__":
    app = RegistrationApp()
    app.run_demo()