"""Composition root: wires model, view and controller together and runs a demo."""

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
    """Factory for the response view formatter."""
    return UserView()


def create_controller():
    """Factory that assembles a fully wired UserController."""
    repository = create_repository()
    service = create_service(repository)
    view = create_view()
    return UserController(service, view)


def run_demo():
    """Exercise the MVC stack with a few sample requests."""
    controller = create_controller()

    requests = [
        {"username": "alice01", "password": "securepass1", "email": "alice@example.com"},
        {"username": "alice01", "password": "anotherpass", "email": "alice2@example.com"},
        {"username": "bo", "password": "short", "email": "bad-email"},
        {"username": "bob_the_builder", "password": "buildit123", "email": "bob@example.com"},
    ]

    for req in requests:
        response = controller.handle_register(req)
        print("Register response:", response)

    lookup_response = controller.handle_lookup("bob_the_builder")
    print("Lookup response:", lookup_response)

    missing_response = controller.handle_lookup("nobody")
    print("Lookup response:", missing_response)


if __name__ == "__main__":
    run_demo()