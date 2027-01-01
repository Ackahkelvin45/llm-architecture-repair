"""Composition root: wires model, view, and controller together."""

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
    """Factory for the response view renderer."""
    return UserView()


def create_controller():
    """Factory that assembles a fully-wired UserController."""
    repository = create_repository()
    service = create_service(repository)
    view = create_view()
    return UserController(repository, service, view)


def main():
    """Demonstrate the wired MVC stack with a few sample requests."""
    controller = create_controller()

    requests = [
        {"username": "alice", "email": "alice@example.com", "password": "secretpass"},
        {"username": "al", "email": "bad-email", "password": "short"},
        {"username": "alice", "email": "alice2@example.com", "password": "secretpass"},
    ]

    for req in requests:
        response = controller.handle_register(req)
        print(response)

    print(controller.handle_list_users())


if __name__ == "__main__":
    main()