"""Composition root / entry point.

Wires together infrastructure, application and presentation layers, and
demonstrates the user registration feature end-to-end. Contains only
factory functions, no business logic classes.
"""

from infrastructure_repository import InMemoryUserRepository
from application_service import UserRegistrationService, PasswordHasher
from presentation_api import UserRegistrationController


def create_controller() -> UserRegistrationController:
    """Factory: assemble the full dependency graph for the feature."""
    repository = InMemoryUserRepository()
    hasher = PasswordHasher()
    service = UserRegistrationService(user_repository=repository, hasher=hasher)
    controller = UserRegistrationController(registration_service=service)
    return controller


def run_demo() -> None:
    """Run a small demonstration of the registration flow."""
    controller = create_controller()

    requests = [
        {"username": "alice", "email": "alice@example.com", "password": "secret123"},
        {"username": "alice", "email": "alice2@example.com", "password": "anotherpass"},
        {"username": "bo", "email": "bad-email", "password": "secret123"},
    ]

    for req in requests:
        response = controller.handle_register(req)
        print(f"Request: {req}")
        print(f"Response: {response}\n")


if __name__ == "__main__":
    run_demo()