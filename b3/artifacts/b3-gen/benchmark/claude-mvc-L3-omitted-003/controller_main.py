"""Composition root: wires model, view, and controller components
together and demonstrates the flow end to end.

This module intentionally holds only factory functions (no business
logic classes), as permitted for a composition root.
"""

from model_repository import UserRepository
from model_service import UserRegistrationService
from view_user import UserView
from controller_user import UserController


def build_controller() -> UserController:
    """Factory function that assembles the MVC component graph."""
    repository = UserRepository()
    service = UserRegistrationService(repository)
    view = UserView()
    controller = UserController(service, view, repository)
    return controller


def run_demo() -> None:
    """Drive a small demo of the registration feature through the MVC stack."""
    controller = build_controller()

    requests = [
        {"username": "alice", "email": "alice@example.com", "password": "secret123"},
        {"username": "al", "email": "bademail", "password": "short"},
        {"username": "bob", "email": "bob@example.com", "password": "anotherpass"},
        {"username": "alice2", "email": "alice@example.com", "password": "secret123"},
    ]

    for req in requests:
        response = controller.handle_register(req)
        print(response)

    listing = controller.handle_list_users()
    print(listing)


if __name__ == "__main__":
    run_demo()