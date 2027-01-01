from model_repository import UserRepository
from model_registration_service import RegistrationService
from view_user import UserView
from controller_user import UserController


def create_user_controller():
    """Factory wiring together the model, view, and controller for user registration."""
    repository = UserRepository()
    service = RegistrationService(repository)
    view = UserView()
    return UserController(service, view)


def main():
    controller = create_user_controller()

    response = controller.handle_register({
        "username": "alice",
        "email": "alice@example.com",
        "password": "secret123",
    })
    print("Register alice:", response)

    response = controller.handle_register({
        "username": "alice",
        "email": "other@example.com",
        "password": "secret123",
    })
    print("Register alice again:", response)

    response = controller.handle_get_user({"user_id": 1})
    print("Get user 1:", response)

    response = controller.handle_get_user({"user_id": 99})
    print("Get user 99:", response)

    response = controller.handle_list_users()
    print("List users:", response)


if __name__ == "__main__":
    main()