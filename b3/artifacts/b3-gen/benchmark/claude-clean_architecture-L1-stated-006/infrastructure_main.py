"""Composition root: wires domain, application, infrastructure and
presentation layers together and runs a small demonstration.

Placed in the infrastructure role because it is the only layer allowed
(by the dependency constraints) to know about concrete implementations
of every other layer.
"""

from infrastructure_store import InMemoryUserRepository
from application_service import RegistrationService, PasswordHasher
from presentation_api import RegistrationController


class ApplicationBootstrapper:
    """Builds and exposes a fully wired RegistrationController instance."""

    def build_controller(self) -> RegistrationController:
        """Create repository, service, and controller, wiring them together."""
        repository = InMemoryUserRepository()
        hasher = PasswordHasher()
        service = RegistrationService(repository=repository, hasher=hasher)
        controller = RegistrationController(service=service)
        return controller


def run_demo():
    """Exercise the wired system with a few sample registration requests."""
    bootstrapper = ApplicationBootstrapper()
    controller = bootstrapper.build_controller()

    requests = [
        {"username": "alice01", "email": "alice@example.com", "password": "secret123"},
        {"username": "alice01", "email": "other@example.com", "password": "secret123"},
        {"username": "bo", "email": "bad-email", "password": "secret123"},
        {"username": "bobby", "email": "bobby@example.com", "password": "123"},
        {"username": "bobby", "email": "bobby@example.com", "password": "secret123"},
    ]

    for payload in requests:
        result = controller.handle_register_request(payload)
        print(f"Request: {payload} -> Response: {result}")


if __name__ == "__main__":
    run_demo()