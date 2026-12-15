"""Executable entry point wiring presentation and infrastructure together."""

from application_service import RegistrationService
from infrastructure_store import build_registration_service
from presentation_api import RegistrationController


class Application:
    """Bootstraps the registration feature and drives a demo request."""

    def __init__(self) -> None:
        """Build the service and controller dependencies."""
        service: RegistrationService = build_registration_service()
        self._controller = RegistrationController(service)

    def run(self) -> None:
        """Submit a sample registration and print the response."""
        response = self._controller.register(
            {
                "email": "Alice.Example@Example.COM",
                "password": "super-secret-123",
                "display_name": "Alice",
            }
        )
        print(response)


if __name__ == "__main__":
    Application().run()