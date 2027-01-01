"""Composition root: wires model, view, and controller together."""

from model_user import UserRepository
from controller_user import UserController


def create_controller():
    """Factory function that builds a fully wired UserController."""
    repository = UserRepository()
    return UserController(repository)


def run_demo():
    """Demonstrate the registration flow end to end."""
    controller = create_controller()

    requests = [
        {"username": "alice", "email": "alice@example.com", "password": "secret123"},
        {"username": "al", "email": "alice@example.com", "password": "secret123"},
        {"username": "alice", "email": "alice@example.com", "password": "secret123"},
        {"username": "bob", "email": "not-an-email", "password": "secret123"},
    ]

    for req in requests:
        response = controller.handle_register(req)
        print(response)

    lookup = controller.handle_get_user("alice")
    print(lookup)

    missing_lookup = controller.handle_get_user("nobody")
    print(missing_lookup)


if __name__ == "__main__":
    run_demo()