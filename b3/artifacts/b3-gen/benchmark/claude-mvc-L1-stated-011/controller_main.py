"""Composition root: wires model, view and controller together.

Holds only factory functions plus a small demo runner; no business logic.
"""

from model_user import UserRepository, UserRegistrationService
from view_presenter import RegistrationView
from controller_registration import RegistrationController


def build_controller():
    """Factory function that assembles and returns a fully wired controller."""
    repository = UserRepository()
    service = UserRegistrationService(repository)
    view = RegistrationView()
    return RegistrationController(service, view)


def run_demo():
    """Demonstrate the registration feature end-to-end."""
    controller = build_controller()

    requests = [
        {"username": "alice", "email": "alice@example.com"},
        {"username": "bo", "email": "bo@example.com"},          # too short username
        {"username": "bob", "email": "not-an-email"},            # invalid email
        {"username": "alice", "email": "alice2@example.com"},    # duplicate username
        {"username": "charlie", "email": "charlie@example.com"},
    ]

    for req in requests:
        response = controller.handle_register(req)
        print(response)

    print(controller.handle_list_users())


if __name__ == "__main__":
    run_demo()