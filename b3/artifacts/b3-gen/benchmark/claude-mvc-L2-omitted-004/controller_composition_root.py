"""Composition root: wires model, view, and controller together via factory functions.

This module holds only factory functions (no business logic classes) and is
responsible for constructing a ready-to-use UserController instance.
"""

from model_user import InMemoryUserRepository, UserRegistrationService
from view_user import UserView
from controller_user import UserController


def create_user_controller():
    """Factory that assembles the MVC stack and returns a UserController."""
    repository = InMemoryUserRepository()
    service = UserRegistrationService(repository)
    view = UserView()
    return UserController(service, view)


def main():
    """Demonstrate a simple registration flow using the wired controller."""
    controller = create_user_controller()

    requests = [
        {"username": "alice01", "email": "alice@example.com", "password": "strongpass1"},
        {"username": "alice01", "email": "alice2@example.com", "password": "strongpass2"},
        {"username": "a", "email": "bad-email", "password": "short"},
    ]

    for req in requests:
        response = controller.register_user(req)
        print(response)


if __name__ == "__main__":
    main()