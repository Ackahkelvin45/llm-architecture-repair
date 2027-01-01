"""Composition root / entry point.

Wires together concrete infrastructure adapters, the application use case,
and the presentation controller. Contains only factory functions and a
small demonstration script -- no business logic lives here.
"""

from infrastructure_store import InMemoryUserRepository, Sha256PasswordHasher
from application_service import RegistrationService
from presentation_api import RegistrationController


def build_registration_controller() -> RegistrationController:
    """Factory that assembles all layers into a ready-to-use controller."""
    repository = InMemoryUserRepository()
    hasher = Sha256PasswordHasher()
    service = RegistrationService(repository=repository, hasher=hasher)
    controller = RegistrationController(service=service)
    return controller


def main():
    """Run a small demonstration of the user registration feature."""
    controller = build_registration_controller()

    requests = [
        {"username": "alice", "email": "alice@example.com", "password": "secret1"},
        {"username": "alice", "email": "alice2@example.com", "password": "secret2"},
        {"username": "bob", "email": "not-an-email", "password": "secret3"},
        {"username": "carol", "email": "carol@example.com", "password": "sc"},
        {"username": "dave", "email": "ALICE@example.com", "password": "secret4"},
    ]

    for req in requests:
        response = controller.handle_register_request(req)
        print(f"Request: {req}")
        print(f"Response: {response}")
        print("-" * 60)


if __name__ == "__main__":
    main()