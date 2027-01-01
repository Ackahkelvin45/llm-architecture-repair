"""Composition root: wires infrastructure, application and presentation layers together."""

from infrastructure_store import InMemoryUserRepository
from application_service import RegistrationService, PasswordHasher
from presentation_api import RegistrationController


def build_registration_controller() -> RegistrationController:
    """Assemble a fully wired RegistrationController backed by in-memory storage."""
    repository = InMemoryUserRepository()
    hasher = PasswordHasher()
    service = RegistrationService(repository=repository, hasher=hasher)
    return RegistrationController(service=service)


def main():
    """Demonstrate the wired registration flow end to end."""
    controller = build_registration_controller()

    first = controller.register(
        {"username": "alice", "email": "alice@example.com", "password": "supersecret"}
    )
    print("First registration:", first)

    duplicate = controller.register(
        {"username": "alice2", "email": "alice@example.com", "password": "supersecret"}
    )
    print("Duplicate registration:", duplicate)

    invalid = controller.register(
        {"username": "bob", "email": "not-an-email", "password": "supersecret"}
    )
    print("Invalid email registration:", invalid)


if __name__ == "__main__":
    main()