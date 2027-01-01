"""Composition root: wires together model, view and controller
components and demonstrates the user-registration flow end to end.
"""

from model_user import UserRepository, UserRegistrationService
from view_user import UserView
from controller_user import UserController


def create_repository():
    """Factory for the in-memory user repository."""
    return UserRepository()


def create_service(repository):
    """Factory for the registration business-logic service."""
    return UserRegistrationService(repository)


def create_view():
    """Factory for the response view."""
    return UserView()


def create_controller():
    """Factory that wires repository, service and view into a controller."""
    repository = create_repository()
    service = create_service(repository)
    view = create_view()
    return UserController(service, view)


def main():
    """Run a small demonstration of the MVC registration flow."""
    controller = create_controller()

    requests = [
        {"username": "alice01", "email": "alice@example.com", "password": "strongpass123"},
        {"username": "al", "email": "alice@example.com", "password": "strongpass123"},
        {"username": "alice01", "email": "alice@example.com", "password": "strongpass123"},
        {"username": "bob_the_builder", "email": "not-an-email", "password": "strongpass123"},
    ]

    for req in requests:
        response = controller.register_user(req)
        print(response)


if __name__ == "__main__":
    main()