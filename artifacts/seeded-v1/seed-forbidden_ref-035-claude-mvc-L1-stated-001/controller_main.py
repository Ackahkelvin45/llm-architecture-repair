"""Application entry-point module wiring together model, view, and
controller components to demonstrate the registration feature.
"""

from model_repository import UserRepository
from model_validation import RegistrationValidator
from view_console import RegistrationView
from controller_registration import RegistrationController, RegistrationService


class RegistrationApp:
    """Top-level application object that assembles dependencies and
    exposes a simple run() method to drive a demo registration flow.
    """

    def __init__(self):
        repository = UserRepository()
        validator = RegistrationValidator()
        service = RegistrationService(repository, validator)
        view = RegistrationView()
        self.controller = RegistrationController(service, view)

    def run(self):
        """Execute a small demonstration sequence of registration attempts."""
        self.controller.handle_register_request("alice01", "securepass", "alice@example.com")
        self.controller.handle_register_request("bob", "123", "bob@example.com")  # invalid password
        self.controller.handle_register_request("alice01", "anotherpass1", "alice2@example.com")  # duplicate
        self.controller.handle_register_request("carol99", "goodpass1", "carol@example.com")
        self.controller.handle_list_users_request()


if __name__ == "__main__":
    app = RegistrationApp()
    app.run()