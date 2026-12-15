"""Composition root: wires layers together and demonstrates the feature.

This module is the only place that knows about every layer; everything
else depends strictly inward. It lives alongside presentation for the
purpose of a runnable demo.
"""
from application_service import RegistrationService
from infrastructure_store import InMemoryUserRepository, Sha256PasswordHasher
from presentation_api import RegistrationAPI


def build_api() -> RegistrationAPI:
    """Construct the object graph and return a ready-to-use API."""
    repository = InMemoryUserRepository()
    hasher = Sha256PasswordHasher()
    service = RegistrationService(repository=repository, hasher=hasher)
    return RegistrationAPI(service)


def main() -> None:
    """Run a small end-to-end demonstration of user registration."""
    api = build_api()

    print(api.post_register({
        "email": "Alice@Example.com",
        "full_name": "Alice Liddell",
        "password": "wonderland1",
    }))

    print(api.post_register({
        "email": "alice@example.com",
        "full_name": "Alice Again",
        "password": "wonderland1",
    }))

    print(api.post_register({
        "email": "bobexample.com",
        "full_name": "Bob",
        "password": "short",
    }))


if __name__ == "__main__":
    main()