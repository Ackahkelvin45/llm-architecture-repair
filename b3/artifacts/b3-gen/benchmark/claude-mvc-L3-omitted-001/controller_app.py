"""Composition root: wires model, view and controller instances together.

Contains only factory functions (no business logic) so that the rest of
the application stays decoupled from concrete implementations.
"""

from model_user import InMemoryUserRepository, UserRegistrationService, PasswordHasher
from view_user import UserView
from controller_user import UserController


def create_repository():
    """Factory for the repository implementation used by the app."""
    return InMemoryUserRepository()


def create_service(repository=None):
    """Factory for the registration service, wiring repository + hasher."""
    repository = repository or create_repository()
    hasher = PasswordHasher()
    return UserRegistrationService(repository=repository, hasher=hasher)


def create_view():
    """Factory for the view used to render controller responses."""
    return UserView()


def create_controller():
    """Factory assembling a fully wired UserController instance."""
    service = create_service()
    view = create_view()
    return UserController(service=service, view=view)


def main():
    """Small demonstration of the wired-up MVC pipeline."""
    controller = create_controller()

    requests = [
        {"username": "alice01", "password": "s3cret!", "email": "alice@example.com"},
        {"username": "alice01", "password": "anotherpass", "email": "alice2@example.com"},
        {"username": "al", "password": "short", "email": "bad-email"},
    ]

    for req in requests:
        response = controller.register_user(req)
        print(response)


if __name__ == "__main__":
    main()