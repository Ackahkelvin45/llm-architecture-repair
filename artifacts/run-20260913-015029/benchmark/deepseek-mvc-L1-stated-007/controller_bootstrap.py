"""Composition root wiring the MVC layers together.

This module is the only place that knows about all concrete classes. It
contains factory functions (no business logic) so the application can be
assembled and exercised from a single entry point.
"""

from controller_registration import RegistrationController
from model_repository import InMemoryUserRepository
from model_services import RegistrationService
from view_presenter import RegistrationPresenter, ValidationErrorView


def build_application():
    """Create a fully wired :class:`RegistrationController`."""
    repository = InMemoryUserRepository()
    service = RegistrationService(repository)
    presenter = RegistrationPresenter()
    error_view = ValidationErrorView()
    return RegistrationController(service, presenter, error_view)


def main():
    """Run a tiny scripted demonstration of the feature."""
    app = build_application()

    requests = [
        {"username": "Alice", "email": "alice@example.com", "password": "secret1"},
        {"username": "alice", "email": "other@example.com", "password": "secret1"},
        {"username": "bob", "email": "alice@example.com", "password": "secret2"},
        {"username": "carol", "email": "carol@example.com", "password": "short"},
        {"username": "dave"},
    ]

    for request in requests:
        print(app.post_register(request))


if __name__ == "__main__":
    main()