"""Composition root / wiring module.

Assembles concrete infrastructure adapters, application services and
presentation controllers. Infrastructure has no import restrictions in
this architecture, so it is the natural home for wiring; it only contains
factory functions plus a small demo entry point (no business logic).
"""

from infrastructure_store import InMemoryUserRepository
from application_service import RegistrationService, PasswordHasher
from presentation_api import RegistrationController


def create_registration_controller() -> RegistrationController:
    """Build and wire a RegistrationController with all dependencies."""
    repository = InMemoryUserRepository()
    hasher = PasswordHasher()
    service = RegistrationService(repository=repository, hasher=hasher)
    return RegistrationController(registration_service=service)


def main():
    """Demonstrate the registration feature end-to-end."""
    controller = create_registration_controller()

    response1 = controller.handle_register(
        {"username": "alice", "email": "alice@example.com", "password": "s3cret"}
    )
    print("First registration:", response1)

    response2 = controller.handle_register(
        {"username": "alice", "email": "alice2@example.com", "password": "s3cret"}
    )
    print("Duplicate registration:", response2)

    response3 = controller.handle_register(
        {"username": "bob", "email": "bob-at-example.com", "password": "s3cret"}
    )
    print("Invalid email registration:", response3)


if __name__ == "__main__":
    main()