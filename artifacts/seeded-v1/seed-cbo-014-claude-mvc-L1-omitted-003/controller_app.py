"""Application entry-point module.

Assembles model, controller and view components into a runnable demo
of the user registration feature. Still tagged as a *Controller*
module since it drives request handling at the top level.
"""

from model_user import UserRepository
from model_validation import UserValidator
from controller_user import UserRegistrationService, UserController


class RegistrationApp:
    """Bootstraps dependencies and exposes a simple run() demo method."""

    def __init__(self):
        repository = UserRepository()
        validator = UserValidator()
        service = UserRegistrationService(repository, validator)
        self.controller = UserController(service)

    def run(self):
        """Simulate a couple of incoming registration requests."""
        requests = [
            {"username": "alice", "email": "alice@example.com", "password": "secret123"},
            {"username": "alice", "email": "alice2@example.com", "password": "secret123"},
            {"username": "bob", "email": "not-an-email", "password": "123"},
        ]

        for req in requests:
            result = self.controller.handle_register(req)
            print(result)


if __name__ == "__main__":
    RegistrationApp().run()