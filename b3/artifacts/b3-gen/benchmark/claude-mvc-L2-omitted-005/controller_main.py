"""Composition root: wires model, view and controller together (factories only)."""

from model_user import UserRepository, UserRegistrationService
from view_user import UserView
from controller_user import UserController


def create_controller():
    """Factory that constructs and wires a fully functional UserController."""
    repository = UserRepository()
    service = UserRegistrationService(repository)
    view = UserView()
    return UserController(service, view)


def main():
    """Demonstrate the wired MVC stack with a few sample requests."""
    controller = create_controller()

    print(controller.register({
        "username": "alice",
        "email": "alice@example.com",
        "password": "secret123",
    }))

    print(controller.register({
        "username": "al",
        "email": "bad-email",
        "password": "123",
    }))

    print(controller.register({
        "username": "alice",
        "email": "alice2@example.com",
        "password": "anotherpass",
    }))

    print(controller.get_user("alice"))
    print(controller.get_user("bob"))
    print(controller.list_users())


if __name__ == "__main__":
    main()