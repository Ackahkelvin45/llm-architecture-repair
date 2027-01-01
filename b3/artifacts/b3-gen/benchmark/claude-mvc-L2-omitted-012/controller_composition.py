"""Composition root: wires model, view, and controller instances together.

Holds only factory functions (no business-logic classes), as permitted for
wiring modules, and demonstrates the assembled MVC stack end to end.
"""

from model_user import UserRepository
from model_service import UserRegistrationService
from view_user import UserView
from controller_user import UserController


def create_controller():
    """Factory that assembles a fully wired UserController instance."""
    repository = UserRepository()
    service = UserRegistrationService(repository)
    view = UserView()
    return UserController(service, view)


def main():
    """Run a small demonstration of the registration feature."""
    controller = create_controller()

    register_request = {
        "username": "alice",
        "email": "alice@example.com",
        "password": "s3cret1",
    }
    result = controller.handle_register(register_request)
    print("Register result:", result)

    duplicate_result = controller.handle_register(register_request)
    print("Duplicate register result:", duplicate_result)

    invalid_request = {"username": "al", "email": "bad-email", "password": "123"}
    invalid_result = controller.handle_register(invalid_request)
    print("Invalid register result:", invalid_result)

    get_result = controller.handle_get_user({"user_id": 1})
    print("Get user result:", get_result)

    list_result = controller.handle_list_users({})
    print("List users result:", list_result)


if __name__ == "__main__":
    main()