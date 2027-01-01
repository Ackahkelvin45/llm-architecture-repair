"""Entry point / composition root demonstrating the MVC registration feature."""

from controller_user import create_user_controller


def run_demo():
    """Exercise the registration flow end-to-end and print resulting responses."""
    controller = create_user_controller()

    register_request = {
        "username": "alice",
        "email": "alice@example.com",
        "password": "s3cr3t!",
    }
    response = controller.handle_register(register_request)
    print("Register response:", response)

    duplicate_response = controller.handle_register(register_request)
    print("Duplicate register response:", duplicate_response)

    invalid_request = {
        "username": "al",
        "email": "not-an-email",
        "password": "123",
    }
    invalid_response = controller.handle_register(invalid_request)
    print("Invalid register response:", invalid_response)

    user_id = response["data"]["user_id"]
    get_response = controller.handle_get_user({"user_id": user_id})
    print("Get user response:", get_response)

    list_response = controller.handle_list_users({})
    print("List users response:", list_response)


if __name__ == "__main__":
    run_demo()