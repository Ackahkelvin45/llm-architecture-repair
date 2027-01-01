"""Composition root: wires domain, application, infrastructure and
presentation layers together via plain factory functions.

No business logic lives here, only object construction and a small demo.
"""

from infrastructure_store import InMemoryUserRepository
from application_service import UserRegistrationService, PasswordHasher
from presentation_api import RegistrationController


def create_repository() -> InMemoryUserRepository:
    """Factory: build the infrastructure-layer repository implementation."""
    return InMemoryUserRepository()


def create_service(repository=None) -> UserRegistrationService:
    """Factory: build the application service with its dependencies."""
    repository = repository or create_repository()
    return UserRegistrationService(repository=repository, hasher=PasswordHasher())


def create_controller(service=None) -> RegistrationController:
    """Factory: build the presentation-layer controller."""
    service = service or create_service()
    return RegistrationController(service=service)


def main():
    """Run a small end-to-end demonstration of the wired system."""
    controller = create_controller()

    response1 = controller.handle_register({
        "username": "alice",
        "email": "alice@example.com",
        "password": "s3cret!",
    })
    print("First registration:", response1)

    response2 = controller.handle_register({
        "username": "alice2",
        "email": "alice@example.com",
        "password": "another1",
    })
    print("Duplicate email attempt:", response2)

    response3 = controller.handle_register({
        "username": "al",
        "email": "bad-email",
        "password": "123",
    })
    print("Invalid input attempt:", response3)


if __name__ == "__main__":
    main()