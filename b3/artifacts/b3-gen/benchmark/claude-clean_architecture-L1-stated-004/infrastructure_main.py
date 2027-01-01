"""Composition root: wires infrastructure, application and presentation layers.

This module is the only place where concrete implementations from every
layer are imported together and assembled. It exposes factory functions
(no business logic of its own) and a small demo when executed directly.
"""

from infrastructure_store import InMemoryUserRepository
from application_service import RegistrationService, PasswordHasher
from presentation_api import RegistrationAPI


def create_registration_api() -> RegistrationAPI:
    """Factory that builds a fully wired RegistrationAPI instance."""
    repository = InMemoryUserRepository()
    hasher = PasswordHasher()
    service = RegistrationService(repository=repository, hasher=hasher)
    return RegistrationAPI(registration_service=service)


def _demo():
    api = create_registration_api()

    print(api.handle_register({
        "username": "alice",
        "email": "alice@example.com",
        "password": "supersecret",
    }))

    print(api.handle_register({
        "username": "alice",
        "email": "alice2@example.com",
        "password": "anotherpass",
    }))

    print(api.handle_register({
        "username": "bob",
        "email": "not-an-email",
        "password": "supersecret",
    }))

    print(api.handle_register({
        "username": "carol",
        "email": "carol@example.com",
        "password": "short",
    }))


if __name__ == "__main__":
    _demo()