"""Entry point wiring Model, View and Controller together and simulating
a small sequence of incoming registration requests."""

from model_user import UserService, UserRepository
from view_response import ConsoleView
from controller_registration import RegistrationController


class RegistrationApp:
    """Top-level application object that drives the registration flow.

    Wires together the shared repository/service, controller and console
    view, then simulates a handful of client requests, illustrating the
    MVC collaboration end to end.
    """

    def __init__(self):
        repository = UserRepository()
        service = UserService(repository=repository)
        self.controller = RegistrationController(service=service)
        self.console_view = ConsoleView()

    def run_demo(self) -> None:
        requests = [
            {"username": "alice", "email": "alice@example.com", "password": "secret123"},
            {"username": "al", "email": "bad-email", "password": "123"},
            {"username": "alice2", "email": "alice@example.com", "password": "another123"},
            {"username": "bob", "email": "bob@example.com", "password": "hunter22"},
        ]

        for req in requests:
            response = self.controller.handle_register_request(req)
            self.console_view.render(response)

        lookup_response = self.controller.handle_get_user_request({"user_id": 1})
        self.console_view.render(lookup_response)

        missing_response = self.controller.handle_get_user_request({"user_id": 999})
        self.console_view.render(missing_response)


if __name__ == "__main__":
    app = RegistrationApp()
    app.run_demo()