"""Composition root / entry point.

Wires together infrastructure, application and presentation layers using
plain factory functions, then demonstrates the registration feature end
to end. This module is the only place aware of every concrete layer at
once; all other modules depend only on abstractions or lower layers.
"""

from infrastructure_repository import InMemoryUserRepository
from application_service import RegistrationService
from presentation_api import RegistrationAPI


def create_registration_api() -> RegistrationAPI:
    """Factory that assembles the full registration feature stack."""
    repository = InMemoryUserRepository()
    service = RegistrationService(user_repository=repository)
    api = RegistrationAPI(registration_service=service)
    return api


def main():
    """Run a small demonstration of the user registration feature."""
    api = create_registration_api()

    first_attempt = api.handle_register(
        {"username": "alice", "email": "alice@example.com", "password": "secretpw"}
    )
    print("First registration attempt:", first_attempt)

    duplicate_attempt = api.handle_register(
        {"username": "alice2", "email": "alice@example.com", "password": "anotherpw"}
    )
    print("Duplicate email attempt:", duplicate_attempt)

    invalid_attempt = api.handle_register(
        {"username": "bob", "email": "bob@example.com", "password": "123"}
    )
    print("Invalid password attempt:", invalid_attempt)


if __name__ == "__main__":
    main()