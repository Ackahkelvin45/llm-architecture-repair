"""Composition root: wires model, view, and controller components together
and demonstrates the user registration feature end to end."""

from model_user import UserRepository
from controller_user import UserRegistrationService, UserController


def create_user_controller() -> UserController:
    """Factory function assembling the repository, service, and controller."""
    repository = UserRepository()
    service = UserRegistrationService(repository)
    controller = UserController(service)
    return controller


def run_demo() -> None:
    """Exercise the registration flow with a couple of sample requests."""
    controller = create_user_controller()

    print(controller.handle_register({
        "username": "alice",
        "email": "alice@example.com",
        "password": "s3cret!",
    }))

    print(controller.handle_register({
        "username": "al",
        "email": "bad-email",
        "password": "123",
    }))

    print(controller.handle_register({
        "username": "alice",
        "email": "someone_else@example.com",
        "password": "another-pass",
    }))

    print(controller.handle_list_users())


if __name__ == "__main__":
    run_demo()