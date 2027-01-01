"""Composition root: wires domain, application, infrastructure and
presentation layers together.

This module is the only place allowed to know about every layer at once;
it contains only factory functions plus a small demonstration routine.
"""

from infrastructure_repository import InMemoryUserRepository
from application_service import UserRegistrationService, PasswordHasher
from presentation_api import RegistrationController


def build_repository():
    """Factory for the concrete user repository implementation."""
    return InMemoryUserRepository()


def build_service(repository=None):
    """Factory for the user registration application service."""
    repository = repository or build_repository()
    return UserRegistrationService(repository=repository, hasher=PasswordHasher())


def build_controller(service=None):
    """Factory for the presentation-layer registration controller."""
    service = service or build_service()
    return RegistrationController(service)


def run_demo():
    """Demonstrate the wired registration feature end to end."""
    controller = build_controller()

    first = controller.register_user({
        "username": "jdoe",
        "email": "jdoe@example.com",
        "password": "s3cret1",
    })
    print("First registration:", first)

    duplicate = controller.register_user({
        "username": "jdoe",
        "email": "other@example.com",
        "password": "s3cret1",
    })
    print("Duplicate registration:", duplicate)

    invalid_email = controller.register_user({
        "username": "asmith",
        "email": "not-an-email",
        "password": "s3cret1",
    })
    print("Invalid email registration:", invalid_email)


if __name__ == "__main__":
    run_demo()