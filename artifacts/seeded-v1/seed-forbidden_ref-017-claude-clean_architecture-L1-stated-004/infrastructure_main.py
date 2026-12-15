"""Infrastructure layer: composition root / entry point.

Wires together the concrete infrastructure implementation, the
application service, and the presentation controller, then runs a
small demonstration. This is the only module allowed to know about
every other layer at once.
"""

from infrastructure_repository import InMemoryUserRepository
from application_service import UserRegistrationService
from presentation_api import RegistrationController


class RegistrationApp:
    """Bootstraps and runs the user registration feature end to end."""

    def __init__(self):
        repository = InMemoryUserRepository()
        service = UserRegistrationService(repository)
        self.controller = RegistrationController(service)

    def run_demo(self):
        payloads = [
            {"email": "alice@example.com", "password": "s3cret123"},
            {"email": "alice@example.com", "password": "s3cret123"},
            {"email": "not-an-email", "password": "s3cret123"},
            {"email": "bob@example.com", "password": "weak"},
        ]
        for payload in payloads:
            result = self.controller.handle_register_request(payload)
            print(f"Request: {payload} -> Response: {result}")


if __name__ == "__main__":
    app = RegistrationApp()
    app.run_demo()